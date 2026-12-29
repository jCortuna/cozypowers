# Runs INSIDE the Colab runtime. Send this whole file with execute_code once per
# new session; it only defines functions (fast). Then call, each in its own
# execute_code (each call must finish within Colab's 600 s limit):
#   start_setup()          -> installs libraries + downloads the model in the background
#   wait_setup(45)         -> blocks up to 45 s; repeat until it reports "done"
#   load()                 -> loads Z-Image Turbo onto the GPU (about 1-3 min)
#   generate([...jobs...]) -> makes images, prints JSON with file paths
#   timings() / safe_to_stop() -> stage times / is anything else using this runtime
# Model: Tongyi-MAI/Z-Image-Turbo (Apache 2.0).

import os, json, time, subprocess

MODEL = "Tongyi-MAI/Z-Image-Turbo"
OUT_ROOT = "/content/create-image"
SETUP_LOG = "/content/zimage_setup.log"
SETUP_DONE = "/content/.zimage_setup_done"
SETUP_FAILED = "/content/.zimage_setup_failed"
TIMES = "/content/zimage_timings.jsonl"
# Versions known to work together on Colab (Python 3.13, torch 2.14, December 2026).
PINS = ["diffusers==0.43.0", "transformers==5.27.1", "accelerate==1.16.0", "safetensors==0.8.0",
        "bitsandbytes==0.51.0", "rembg[gpu]==2.0.98", "pillow==13.0.0", "huggingface_hub==2.8.0"]

ZIMAGE_READY = False  # becomes True after load(); used to find a ready session
pipe = None
_rembg_session = None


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


def start_setup():
    """Install libraries and download the model, at the same time, in the background."""
    if os.path.exists(SETUP_DONE):
        return print(json.dumps({"setup": "done"}))
    if subprocess.run(["pgrep", "-f", "^bash /content/zimage_setup.sh"], capture_output=True).returncode == 0:
        return print(json.dumps({"setup": "already running"}))
    if os.path.exists(SETUP_FAILED):
        os.remove(SETUP_FAILED)
    with open("/content/zimage_download.py", "w") as f:
        f.write(f"from huggingface_hub import snapshot_download\nsnapshot_download({MODEL!r})\n")
    script = _install_sh(PINS) + f"""
do_download() {{
  local t=$(date +%s)
  uv run --isolated --no-project --with huggingface_hub==2.8.0 python /content/zimage_download.py || return 1
  echo "{{\\"stage\\": \\"download\\", \\"seconds\\": $(($(date +%s)-t))}}" >> {TIMES}
}}
do_install & I=$!
do_download & D=$!
ok=1; wait $I || ok=0; wait $D || ok=0
[ $ok = 1 ] && touch {SETUP_DONE} || touch {SETUP_FAILED}
"""
    with open("/content/zimage_setup.sh", "w") as f:
        f.write(script)
    subprocess.Popen(["bash", "/content/zimage_setup.sh"], stdout=open(SETUP_LOG, "w"),
                     stderr=subprocess.STDOUT, start_new_session=True)
    print(json.dumps({"setup": "started"}))


def _cache_gb():
    root = os.path.expanduser("~/.cache/huggingface")
    total = 0
    for d, _, files in os.walk(root):
        for f in files:
            p = os.path.join(d, f)
            if os.path.isfile(p) and not os.path.islink(p):  # links would be counted twice
                total += os.path.getsize(p)
    return round(total / 1e9, 1)


def wait_setup(max_seconds=45):
    """Block until setup finishes or max_seconds pass. Prints a JSON status."""
    t0 = time.time()
    while time.time() - t0 < max_seconds:
        if os.path.exists(SETUP_DONE):
            return print(json.dumps({"setup": "done", "model_gb": _cache_gb()}))
        if os.path.exists(SETUP_FAILED):
            tail = open(SETUP_LOG).read()[-2000:] if os.path.exists(SETUP_LOG) else ""
            return print(json.dumps({"setup": "failed", "log_tail": tail}))
        time.sleep(3)
    print(json.dumps({"setup": "running", "model_gb_so_far": _cache_gb(),
                      "hint": "call wait_setup() again"}))


def load():
    """Load Z-Image Turbo with the best settings for this GPU."""
    global pipe, ZIMAGE_READY
    import gc, torch
    from diffusers import ZImagePipeline
    from diffusers.quantizers import PipelineQuantizationConfig

    if pipe is not None:
        return print(json.dumps({"loaded": True, "note": "already loaded"}))
    gpu = torch.cuda.get_device_name(0)
    vram = torch.cuda.get_device_properties(0).total_memory / 1e9
    t0 = time.time()

    if torch.cuda.is_bf16_supported() and "T4" not in gpu:
        # L4 / A100 / G4 / H100: image model at full bfloat16 quality.
        quant = None
        if vram < 32:  # L4 (24 GB): 8-bit text encoder so everything fits on the GPU
            quant = PipelineQuantizationConfig(
                quant_backend="bitsandbytes_8bit", quant_kwargs={"load_in_8bit": True},
                components_to_quantize=["text_encoder"])
        p = ZImagePipeline.from_pretrained(MODEL, dtype=torch.bfloat16, quantization_config=quant)
        mode = "full quality" + (" (8-bit text encoder)" if quant else "")
    else:
        # T4: 4-bit + float16, with a fix for float16 overflow (see _fp16_fix).
        quant = PipelineQuantizationConfig(
            quant_backend="bitsandbytes_4bit",
            quant_kwargs={"load_in_4bit": True, "bnb_4bit_quant_type": "nf4",
                          "bnb_4bit_compute_dtype": torch.float16},
            components_to_quantize=["transformer", "text_encoder"])
        p = ZImagePipeline.from_pretrained(MODEL, dtype=torch.float16, quantization_config=quant)
        _fp16_fix(p)
        mode = "4-bit float16 (T4)"

    p.to("cuda")
    p.vae.enable_tiling()  # decode in tiles: same image, less memory
    pipe = p
    ZIMAGE_READY = True
    gc.collect()
    _mark("load", time.time() - t0)
    print(json.dumps({"loaded": True, "gpu": gpu, "vram_gb": round(vram), "mode": mode,
                      "load_seconds": round(time.time() - t0),
                      "gpu_mem_gb": round(torch.cuda.memory_allocated() / 1e9, 1)}))


def _fp16_fix(p):
    """float16 overflows in attention.to_out.0 and feed_forward.w3. Both feed an
    RMSNorm (scale-invariant), so scaling their inputs down changes nothing else."""
    scales = {"attention.to_out.0": 256.0, "feed_forward.w3": 1024.0}

    def make_hook(s):
        def hook(mod, args):
            return (args[0] / s,) + tuple(args[1:])
        return hook

    for name, m in p.transformer.named_modules():
        for suffix, s in scales.items():
            if name.endswith(suffix):
                m._forward_pre_hooks.clear()
                m.register_forward_pre_hook(make_hook(s))


def _snap(v):
    return max(256, min(2048, int(round(v / 16) * 16)))


def generate(jobs):
    """jobs: list of dicts with keys
         prompt (required), name="asset", n=1, width=1024, height=1024,
         seed=None, steps=9, transparent=False, folder=""
       Prints JSON: {"images": [{"path", "seed", "seconds", "width", "height"}], ...}
       Keep one call under ~25 images so it finishes within 600 s."""
    global _rembg_session
    import torch
    if pipe is None:
        return print(json.dumps({"error": "model not loaded; call load() first"}))
    results, t_all = [], time.time()
    for job in jobs:
        w, h = _snap(job.get("width", 1024)), _snap(job.get("height", 1024))
        n = int(job.get("n", 1))
        base_seed = job.get("seed")
        base_seed = int(base_seed) if base_seed is not None else int(time.time() * 1000) % 2**31
        name = "".join(c if c.isalnum() or c in "-_" else "_" for c in job.get("name", "asset"))[:60]
        folder = os.path.join(OUT_ROOT, job.get("folder", "").strip("/"))
        os.makedirs(folder, exist_ok=True)
        for i in range(n):
            seed = base_seed + i
            t0 = time.time()
            img = pipe(prompt=job["prompt"], width=w, height=h,
                       num_inference_steps=int(job.get("steps", 9)), guidance_scale=0.0,
                       generator=torch.Generator("cuda").manual_seed(seed)).images[0]
            if job.get("transparent"):
                from rembg import remove, new_session
                _rembg_session = _rembg_session or new_session("isnet-general-use")
                img = remove(img, session=_rembg_session)
            path = os.path.join(folder, f"{name}_{seed}.png")
            img.save(path)
            results.append({"path": path, "seed": seed, "width": w, "height": h,
                            "transparent": bool(job.get("transparent")),
                            "seconds": round(time.time() - t0, 1)})
    _mark("generate", time.time() - t_all, images=len(results))
    print(json.dumps({"images": results, "total_seconds": round(time.time() - t_all, 1)}))


print(json.dumps({"zimage_runtime": "defined", "setup_done": os.path.exists(SETUP_DONE)}))
