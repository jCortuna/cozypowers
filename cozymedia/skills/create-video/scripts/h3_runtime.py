# Runs INSIDE the Colab runtime. Upload it or send it with execute_code once per new
# session; it only defines functions. Then call, each in its own execute_code:
#   start_setup(["frames"])  -> installs ComfyUI + downloads models in the background
#   wait_setup(45)           -> repeat until it reports "done"
#   start_server()           -> starts ComfyUI (seconds)
#   queue([...jobs...])      -> queues any number of clips and returns at once
#   status(45)               -> waits up to 45 s for the next clip; prints finished ones
#   resume()                 -> requeues unfinished jobs after a ComfyUI crash
#   timings() / safe_to_stop() -> stage times / is anything else using this runtime
# Model: MiniMaxAI/MiniMax-H3 (own community licence, see SKILL.md), Comfy-Org build.

import os, json, time, subprocess, urllib.request, urllib.error

COMFY = "/content/ComfyUI"
COMFY_COMMIT = "b893c8950700d42762c6ce08dbd7acf659a384be"
ROOT = "/content/create-video"
IN_ROOT, OUT_ROOT = ROOT + "/in", ROOT + "/out"
JOBS = ROOT + "/jobs.json"
SETUP_LOG, COMFY_LOG = ROOT + "/setup.log", ROOT + "/comfy.log"
SETUP_FAILED = ROOT + "/setup_failed"
INSTALLED = ROOT + "/installed"
TIMES = ROOT + "/timings.jsonl"
PORT = 8199
HF = "https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/main/"
SHARED = ["text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors",
          "vae/minimax_h3_video_vae_int8_convrot.safetensors",
          "vae/minimax_h3_audio_vae_fp32.safetensors"]
MODELS = {  # mode: (diffusion model, turbo LoRA, LoRA strength)
    "frames": ("minimax_h3_fl2va_pruned_int8_convrot.safetensors",
               "minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors", 1.0),
    "refs": ("minimax_h3_ref2va_pruned_int8_convrot.safetensors",
             "minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16.safetensors", 0.8),
}
EU = "AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE".split()
EXCLUDED = EU + ["GB", "KR", "US"]  # the MiniMax H3 licence does not cover these places
for _d in (IN_ROOT, OUT_ROOT):
    os.makedirs(_d, exist_ok=True)


# --- shared helpers (same text in create-image, copy-pose and create-video) ---
def _mark(stage, seconds, **extra):
    """Record how long a stage took, for timings()."""
    with open(TIMES, "a") as f:
        f.write(json.dumps({"stage": stage, "seconds": round(seconds, 1), **extra}) + "\n")


def timings():
    """Print the recorded time of every stage on this runtime."""
    rows = [json.loads(x) for x in open(TIMES)] if os.path.exists(TIMES) else []
    print(json.dumps({"timings": rows}))


def _install_sh(pins, extra=""):
    """Shell function: install pinned packages with uv; newest versions if the pins fail."""
    loose = " ".join('"' + p.split("==")[0] + '"' for p in pins)
    exact = " ".join('"' + p + '"' for p in pins)
    return f"""
command -v uv >/dev/null || pip install -q uv
do_install() {{
  local t=$(date +%s) mode=pinned
  uv pip install --system -q {exact} {extra} || {{ mode=UNPINNED; uv pip install --system -q -U {loose} {extra}; }} || return 1
  echo "{{\\"stage\\": \\"install\\", \\"seconds\\": $(($(date +%s)-t)), \\"versions\\": \\"$mode\\"}}" >> {TIMES}
}}
"""


def safe_to_stop(quiet_minutes=20):
    """Say whether anything else is using this runtime. Prints JSON {"safe", "reasons"}."""
    import datetime, urllib.request
    reasons, me = [], os.path.basename(os.environ.get("JPY_SESSION_NAME", ""))
    try:
        url = f"http://{os.environ.get('COLAB_JUPYTER_IP', '172.28.0.12')}:9000/api/sessions"
        now = datetime.datetime.now(datetime.timezone.utc)
        for s in json.loads(urllib.request.urlopen(url, timeout=5).read()):
            if s["name"] == me:
                continue
            k = s["kernel"]
            last = datetime.datetime.fromisoformat(k["last_activity"].replace("Z", "+00:00"))
            idle = (now - last).total_seconds() / 60
            if k["execution_state"] == "busy" or idle < quiet_minutes:
                reasons.append(f"session '{s['name']}' was active {idle:.0f} min ago")
    except Exception as e:
        reasons.append(f"could not list sessions ({type(e).__name__})")
    for port in (8188, 8199):
        try:
            q = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/queue", timeout=3).read())
            n = len(q["queue_running"]) + len(q["queue_pending"])
            if n:
                reasons.append(f"ComfyUI on port {port} has {n} unfinished job(s)")
        except Exception:
            pass
    print(json.dumps({"safe": not reasons, "reasons": reasons}))
# --- end of shared helpers ---


def _files(modes):
    out = list(SHARED)
    for m in modes:
        out += ["diffusion_models/" + MODELS[m][0], "loras/" + MODELS[m][1]]
    return out


def _missing(modes):
    return [f for f in _files(modes) if not os.path.exists(f"{COMFY}/models/{f}")]


def _country():
    for url in ("https://ipinfo.io/country", "https://ifconfig.co/country-iso"):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "curl/8"})
            c = urllib.request.urlopen(req, timeout=10).read().decode().strip()
            if len(c) == 2:
                return c
        except Exception:
            pass
    return None


def start_setup(modes=("frames",)):
    """modes: "frames" (text, or a first/last frame) and/or "refs" (reference images)."""
    modes = [modes] if isinstance(modes, str) else list(modes)
    bad = [m for m in modes if m not in MODELS]
    if bad:
        return print(json.dumps({"error": f"unknown mode {bad}; use {list(MODELS)}"}))
    if os.path.exists(INSTALLED) and not _missing(modes):
        return print(json.dumps({"setup": "done"}))
    if subprocess.run(["pgrep", "-f", "^bash " + ROOT + "/setup.sh"], capture_output=True).returncode == 0:
        return print(json.dumps({"setup": "already running"}))
    if os.path.exists(SETUP_FAILED):
        os.remove(SETUP_FAILED)
    where = _country()
    if where is None or where in EXCLUDED:
        return print(json.dumps({"error": "wrong region", "country": where, "hint":
            "the MiniMax H3 licence excludes the US, UK, EU and South Korea; nothing was downloaded"}))
    # Files are written as .part and renamed, so a half-finished file is never used.
    fetch = "\n".join(
        f'get "{f}" & P="$P $!"' for f in _missing(modes))
    script = f"""
command -v uv >/dev/null || pip install -q uv
mkdir -p {COMFY} && cd {COMFY}
if [ ! -f main.py ]; then
  git init -q . && git fetch -q --depth 1 https://github.com/comfyanonymous/ComfyUI {COMFY_COMMIT} \
    && git checkout -q FETCH_HEAD || {{ touch {SETUP_FAILED}; exit 1; }}
fi
mkdir -p models/diffusion_models models/text_encoders models/vae models/loras
do_install() {{
  local t=$(date +%s)
  grep -vE '^torch(vision|audio|sde)?$' requirements.txt > {ROOT}/requirements.txt
  uv pip install --system -q -r {ROOT}/requirements.txt torchsde==0.2.6 || return 1
  touch {INSTALLED}
  echo "{{\\"stage\\": \\"install\\", \\"seconds\\": $(($(date +%s)-t))}}" >> {TIMES}
}}
get() {{
  # A loop, not curl --retry: --retry starts the file again from zero.
  local i
  for i in 1 2 3 4 5 6 7 8 9 10; do
    curl -sSfL -C - --connect-timeout 20 --speed-limit 100000 --speed-time 60 \\
      -o "models/$1.part" "{HF}$1" && mv "models/$1.part" "models/$1" && return 0
    sleep 3
  done
  return 1
}}
do_download() {{
  local t=$(date +%s) P="" ok=0
  {fetch or ':'}
  for p in $P; do wait $p || ok=1; done
  [ $ok = 0 ] && echo "{{\\"stage\\": \\"download\\", \\"seconds\\": $(($(date +%s)-t))}}" >> {TIMES}
  return $ok
}}
do_install & I=$!
do_download & D=$!
ok=1; wait $I || ok=0; wait $D || ok=0
[ $ok = 1 ] || touch {SETUP_FAILED}
"""
    with open(ROOT + "/setup.sh", "w") as f:
        f.write(script)
    with open(ROOT + "/modes.json", "w") as f:
        json.dump(modes, f)
    subprocess.Popen(["bash", ROOT + "/setup.sh"], stdout=open(SETUP_LOG, "w"),
                     stderr=subprocess.STDOUT, start_new_session=True)
    print(json.dumps({"setup": "started", "modes": modes, "country": where, "files": len(_missing(modes))}))


def wait_setup(max_seconds=45):
    t0, modes = time.time(), json.load(open(ROOT + "/modes.json"))
    while True:
        if os.path.exists(SETUP_FAILED):
            return print(json.dumps({"setup": "failed", "log_tail": open(SETUP_LOG).read()[-2000:]}))
        if os.path.exists(INSTALLED) and not _missing(modes):
            return print(json.dumps({"setup": "done"}))
        if time.time() - t0 > max_seconds:
            break
        time.sleep(2)
    gb = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(COMFY + "/models")
             for f in fs if os.path.exists(os.path.join(d, f))) / 1e9
    print(json.dumps({"setup": "running", "model_gb_so_far": round(gb, 1),
                      "packages": os.path.exists(INSTALLED), "hint": "call wait_setup() again"}))


def _api(path, data=None, timeout=30):
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}/api{path}",
                                 data=None if data is None else json.dumps(data).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        body = urllib.request.urlopen(req, timeout=timeout).read()
        return json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        return {"http": e.code, "body": e.read().decode()[:2000]}


def _alive():
    try:
        return "system" in _api("/system_stats", timeout=3)
    except Exception:
        return False


def start_server(cpu=False):
    """Start ComfyUI, unless it is already running. cpu=True only checks graphs."""
    if _alive():
        return print(json.dumps({"server": "already running"}))
    if not cpu:
        used, total = map(int, subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.used,memory.total", "--format=csv,noheader,nounits"]
        ).decode().split("\n")[0].split(","))
        if total < 20000:
            return print(json.dumps({"error": f"GPU has {total} MB; use an L4 (24 GB) or larger"}))
        if used > 3000:
            return print(json.dumps({"error": f"another program holds {used} MB of the GPU; "
                                              "free it first (see list_sessions)"}))
    cmd = ["python", "main.py", "--listen", "127.0.0.1", "--port", str(PORT),
           "--input-directory", IN_ROOT, "--output-directory", OUT_ROOT] + (["--cpu"] if cpu else [])
    t0 = time.time()
    subprocess.Popen(cmd, cwd=COMFY, stdout=open(COMFY_LOG, "w"), stderr=subprocess.STDOUT,
                     start_new_session=True)
    while time.time() - t0 < 50:
        if _alive():
            _mark("server_start", time.time() - t0)
            return print(json.dumps({"server": "up", "seconds": round(time.time() - t0)}))
        time.sleep(1)
    print(json.dumps({"server": "not up yet", "log_tail": _log_tail(1500),
                      "hint": "call start_server() again"}))


def _log_tail(n=300):
    if not os.path.exists(COMFY_LOG):
        return ""
    return open(COMFY_LOG, errors="replace").read()[-20000:].replace("\r", "\n")[-n:]


def _progress():
    """The sampler's own progress line, such as "50%|##### | 4/8 [02:10<02:10, 32s/it]"."""
    lines = [x.strip() for x in _log_tail(6000).split("\n") if "%|" in x]
    return lines[-1][-80:] if lines else "loading models"


def _graph(job):
    refs = job.get("refs") or []
    mode = "refs" if refs else "frames"
    model, lora, strength = MODELS[mode]
    frames = round(float(job.get("seconds", 5)) * 24)
    frames = 5 + 17 * max(5, min(21, -(-(frames - 5) // 17)))  # the model's 17k+5 grid, 90-362
    w, h = (max(256, round(int(job.get(k, d)) / 32) * 32) for k, d in (("width", 640), ("height", 1120)))
    text = job["prompt"]
    if job.get("sound") or job.get("music"):
        text = (f"integrated_multimodal_description: {text}\noverall_soundscape: "
                f"{job.get('sound', 'quiet room tone')}\nnon_diegetic_music: {job.get('music', 'none')}")
    g = {}

    def n(i, t, **k):
        g[i] = {"class_type": t, "inputs": k}
    n("unet", "UNETLoader", unet_name=model, weight_dtype="default")
    n("lora", "LoraLoaderModelOnly", model=["unet", 0], lora_name=lora,
      strength_model=float(job.get("turbo", strength)))
    n("clip", "CLIPLoader", clip_name=os.path.basename(SHARED[0]), type="minimax", device="default")
    n("vv", "VAELoader", vae_name=os.path.basename(SHARED[1]))
    n("av", "VAELoader", vae_name=os.path.basename(SHARED[2]))
    k = dict(clip=["clip", 0], vae=["vv", 0], prompt=text, width=w, height=h, length=frames)
    if refs:
        k.update(audio_vae=["av", 0], ref_image_size="match")
        for i, r in enumerate(refs):
            n(f"ref{i}", "LoadImage", image=os.path.basename(r))
            k[f"ref_images.ref_image_{i}"] = [f"ref{i}", 0]
        n("cond", "MiniMaxH3ReferenceToVideo", **k)
    else:
        for key in ("first_frame", "last_frame"):
            if job.get(key):
                n(key, "LoadImage", image=os.path.basename(job[key]))
                k[key] = [key, 0]
        n("cond", "MiniMaxH3ImageToVideo", **k)
    n("guide", "BasicGuider", model=["lora", 0], conditioning=["cond", 0])
    n("sched", "BasicScheduler", model=["lora", 0], scheduler="simple",
      steps=int(job.get("steps", 8)), denoise=1.0)
    n("samp", "KSamplerSelect", sampler_name="res_multistep")
    n("noise", "RandomNoise", noise_seed=int(job["seed"]))
    n("out", "SamplerCustomAdvanced", noise=["noise", 0], guider=["guide", 0], sampler=["samp", 0],
      sigmas=["sched", 0], latent_image=["cond", 1])
    n("dv", "VAEDecode", samples=["out", 0], vae=["vv", 0])
    n("da", "VAEDecodeAudio", samples=["out", 0], vae=["av", 0])
    n("vid", "CreateVideo", images=["dv", 0], audio=["da", 0], fps=24.0)
    n("save", "SaveVideo", video=["vid", 0], filename_prefix=job["name"], format="auto", codec="auto")
    return g, frames, mode


def _load_jobs():
    return json.load(open(JOBS)) if os.path.exists(JOBS) else []


def _save_jobs(jobs):
    with open(JOBS, "w") as f:
        json.dump(jobs, f)


def queue(jobs):
    """jobs: list of dicts with keys
         prompt (required), name="clip", seconds=5 (3.75-15), width=640, height=1120,
         seed=None, first_frame / last_frame = image names in in/ (optional),
         refs = up to 9 image names, called <Picture 1>, <Picture 2>... in the prompt,
         sound, music = audio descriptions, steps=8, turbo = turbo LoRA strength.
       All jobs are checked before any is queued. Jobs with refs run last, so the
       model is swapped only once."""
    if not _alive():
        return print(json.dumps({"error": "ComfyUI is not running; call start_server()"}))
    problems, ready = [], []
    for i, job in enumerate(jobs):
        job = dict(job)
        job["name"] = "".join(c if c.isalnum() or c in "-_" else "_" for c in job.get("name", "clip"))[:60]
        if job.get("seed") is None:
            job["seed"] = (int(time.time() * 1000) + i) % 2**31
        if not job.get("prompt"):
            problems.append(f"{job['name']}: no prompt")
        imgs = list(job.get("refs") or []) + [job[k] for k in ("first_frame", "last_frame") if job.get(k)]
        if job.get("refs") and len(imgs) != len(job["refs"]):
            problems.append(f"{job['name']}: use refs or first/last frame, not both")
        if len(job.get("refs") or []) > 9:
            problems.append(f"{job['name']}: at most 9 refs")
        problems += [f"{job['name']}: {x} is not in {IN_ROOT}" for x in imgs
                     if not os.path.exists(f"{IN_ROOT}/{os.path.basename(x)}")]
        problems += [f"{job['name']}: setup needed for {f}"
                     for f in _missing(["refs" if job.get("refs") else "frames"])]
        ready.append(job)
    if problems:
        return print(json.dumps({"error": "nothing queued", "problems": problems}))
    saved, out = _load_jobs(), []
    for job in sorted(ready, key=lambda j: bool(j.get("refs"))):
        g, frames, mode = _graph(job)
        r = _api("/prompt", {"prompt": g})
        rec = {"job": job, "id": r.get("prompt_id"), "state": "queued" if r.get("prompt_id") else "rejected"}
        saved.append(rec)
        out.append({"name": job["name"], "seed": job["seed"], "mode": mode,
                    "seconds": round(frames / 24, 1), "state": rec["state"],
                    **({} if rec["id"] else {"why": json.dumps(r)[:800]})})
        _save_jobs(saved)
    print(json.dumps({"queued": out}))


def _collect():
    """Update jobs.json from ComfyUI; return the clips that finished since the last call."""
    jobs, new = _load_jobs(), []
    for rec in jobs:
        if rec["state"] != "queued":
            continue
        h = _api("/history/" + rec["id"]).get(rec["id"])
        if not h:
            continue
        st = h["status"]
        stamps = [m[1]["timestamp"] for m in st["messages"] if "timestamp" in m[1]]
        secs = round((max(stamps) - min(stamps)) / 1000) if stamps else None
        item = {"name": rec["job"]["name"], "seed": rec["job"]["seed"], "render_seconds": secs}
        vids = [v for o in h.get("outputs", {}).values() for vs in o.values() if isinstance(vs, list)
                for v in vs if isinstance(v, dict) and str(v.get("filename", "")).endswith(".mp4")]
        if st["status_str"] == "success" and vids:
            path = os.path.join(OUT_ROOT, vids[0].get("subfolder", ""), vids[0]["filename"])
            sheet = path[:-4] + "_sheet.png"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf",
                            "fps=2,scale=240:-2,tile=5x2", "-frames:v", "1", sheet], timeout=60)
            rec.update(state="done", path=path, sheet=sheet)
            item.update(path=path, sheet=sheet)
            _mark("render", secs or 0, clip=item["name"])
        else:
            rec["state"] = "failed"
            last = st["messages"][-1][1] if st["messages"] else {}
            item["error"] = f"{last.get('node_type')}: {last.get('exception_message')}"[:600]
        new.append(item)
    _save_jobs(jobs)
    return new, sum(r["state"] == "queued" for r in jobs)


def status(max_seconds=45):
    """Wait up to max_seconds for a clip to finish. Prints finished clips and what is left."""
    t0 = time.time()
    while True:
        if not _alive():
            return print(json.dumps({"error": "ComfyUI stopped; call start_server() then resume()",
                                     "log_tail": _log_tail(1500)}))
        new, left = _collect()
        if new or not left or time.time() - t0 > max_seconds:
            break
        time.sleep(3)
    print(json.dumps({"finished": new, "left": left, "progress": _progress() if left else ""}))


def resume():
    """Queue again every job that has not finished, after ComfyUI was restarted."""
    jobs = _load_jobs()
    todo = [r["job"] for r in jobs if r["state"] == "queued"]
    _save_jobs([r for r in jobs if r["state"] != "queued"])
    queue(todo)


print(json.dumps({"h3_runtime": "defined", "installed": os.path.exists(INSTALLED),
                  "modes_ready": [m for m in MODELS if not _missing([m])]}))
