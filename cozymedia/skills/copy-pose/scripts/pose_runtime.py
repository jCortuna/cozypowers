# Runs INSIDE the Colab runtime. Send this whole file with execute_code once per
# new session; it only defines functions. Then call, each in its own execute_code
# (each call must finish within Colab's 600 s limit):
#   start_setup()          -> installs libraries + downloads the models in the background
#   wait_setup(45)         -> blocks up to 45 s; repeat until it reports "done"
#   load()                 -> loads the model and LoRAs
#   copy_pose([...jobs...]) -> makes images, prints JSON with file paths
#   timings() / safe_to_stop() -> stage times / is anything else using this runtime
# Models (all Apache 2.0): Qwen/Qwen-Image-Edit-2511, unsloth GGUF build of it,
# lilylilith/AnyPose, lightx2v/Qwen-Image-Edit-2511-Lightning.

import os, json, time, math, subprocess

BASE = "Qwen/Qwen-Image-Edit-2511"
GGUF = "unsloth/Qwen-Image-Edit-2511-GGUF"
ANYPOSE = "lilylilith/AnyPose"
LIGHTNING = "lightx2v/Qwen-Image-Edit-2511-Lightning"
LIGHTNING_FILE = "Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors"
IN_ROOT = "/content/copy-pose/in"
OUT_ROOT = "/content/copy-pose/out"
MODEL_DIR = "/content/copy-pose/models"
SETUP_LOG = "/content/pose_setup.log"
SETUP_DONE = "/content/.pose_setup_done"
SETUP_FAILED = "/content/.pose_setup_failed"
TIMES = "/content/pose_timings.jsonl"
# Versions known to work together on Colab (Python 3.13, torch 2.14, December 2026).
PINS = ["diffusers==0.43.0", "transformers==5.27.1", "accelerate==1.16.0", "safetensors==0.8.0",
        "peft==0.22.0", "gguf==0.19.0", "pillow==13.0.0", "huggingface_hub==2.8.0"]

PROMPT = (
    "Make the person in image 1 do the exact same pose as the person in image 2. "
    "Match the position of the head, torso, arms, hands, legs and feet, and the camera angle. "
    "Keep the face, hair, body proportions, outfit, colors and art style of the person in image 1. "
    "Take only the pose from image 2, never its clothing, identity or style."
)
KEEP_BG = " Remove the background of image 2, and replace it with the background of image 1."
PLAIN_BG = " Place the person on a plain white background."

POSE_READY = False  # becomes True after load(); used to find a ready session
pipe = None
os.makedirs(IN_ROOT, exist_ok=True)
os.makedirs(OUT_ROOT, exist_ok=True)


def _quant():
    mb = int(subprocess.check_output(
        ["nvidia-smi", "--query-gpu=memory.total", "--format=csv,noheader,nounits"]
    ).decode().split()[0])
    if mb < 20000:
        raise RuntimeError(f"GPU has only {mb} MB; this skill needs an L4 (24 GB) or larger")
    return "Q8_0" if mb > 30000 else "Q6_K"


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


def start_setup(quant=None):
    """Install libraries and download the models, at the same time, in the background."""
    if os.path.exists(SETUP_DONE):
        return print(json.dumps({"setup": "done"}))
    if subprocess.run(["pgrep", "-f", "^bash /content/pose_setup.sh"], capture_output=True).returncode == 0:
        return print(json.dumps({"setup": "already running"}))
    if os.path.exists(SETUP_FAILED):
        os.remove(SETUP_FAILED)
    q = quant or _quant()
    dl = f"""
from concurrent.futures import ThreadPoolExecutor
from huggingface_hub import snapshot_download as s
jobs = [
    (({BASE!r},), dict(ignore_patterns=["transformer/*.safetensors", "*.png", "*.jpg"])),
    (({GGUF!r},), dict(allow_patterns=["*{q}.gguf"], local_dir={MODEL_DIR!r} + "/gguf")),
    (({ANYPOSE!r},), dict(allow_patterns=["*.safetensors"], local_dir={MODEL_DIR!r} + "/anypose")),
    (({LIGHTNING!r},), dict(allow_patterns=[{LIGHTNING_FILE!r}], local_dir={MODEL_DIR!r} + "/lightning")),
]
with ThreadPoolExecutor(4) as ex:
    for r in [ex.submit(s, *a, **k) for a, k in jobs]:
        r.result()
"""
    with open("/content/pose_download.py", "w") as f:
        f.write(dl)
    script = _install_sh(PINS) + f"""
do_download() {{
  local t=$(date +%s)
  uv run --isolated --no-project --with huggingface_hub==2.8.0 python /content/pose_download.py || return 1
  echo "{{\\"stage\\": \\"download\\", \\"seconds\\": $(($(date +%s)-t))}}" >> {TIMES}
}}
do_install & I=$!
do_download & D=$!
ok=1; wait $I || ok=0; wait $D || ok=0
[ $ok = 1 ] && touch {SETUP_DONE} || touch {SETUP_FAILED}
"""
    with open("/content/pose_setup.sh", "w") as f:
        f.write(script)
    subprocess.Popen(["bash", "/content/pose_setup.sh"], stdout=open(SETUP_LOG, "w"),
                     stderr=subprocess.STDOUT, start_new_session=True)
    print(json.dumps({"setup": "started", "quant": q}))


def _size_gb():
    total = 0
    for root in (os.path.expanduser("~/.cache/huggingface"), MODEL_DIR):
        for d, _, files in os.walk(root):
            for f in files:
                p = os.path.join(d, f)
                if os.path.isfile(p) and not os.path.islink(p):
                    total += os.path.getsize(p)
    return round(total / 1e9, 1)


def wait_setup(max_seconds=45):
    """Block until setup finishes or max_seconds pass. Prints a JSON status."""
    t0 = time.time()
    while time.time() - t0 < max_seconds:
        if os.path.exists(SETUP_DONE):
            return print(json.dumps({"setup": "done", "model_gb": _size_gb()}))
        if os.path.exists(SETUP_FAILED):
            tail = open(SETUP_LOG).read()[-2000:] if os.path.exists(SETUP_LOG) else ""
            return print(json.dumps({"setup": "failed", "log_tail": tail}))
        time.sleep(5)
    print(json.dumps({"setup": "running", "model_gb_so_far": _size_gb(),
                      "hint": "call wait_setup() again"}))


def load():
    """Load the model, the 4-step LoRA and both AnyPose LoRAs."""
    global pipe, POSE_READY
    import glob, torch
    from diffusers import (QwenImageEditPlusPipeline, QwenImageTransformer2DModel,
                           GGUFQuantizationConfig, FlowMatchEulerDiscreteScheduler)
    if pipe is not None:
        return print(json.dumps({"loaded": True, "note": "already loaded"}))
    t0 = time.time()
    gguf = glob.glob(MODEL_DIR + "/gguf/**/*.gguf", recursive=True)[0]
    tr = QwenImageTransformer2DModel.from_single_file(
        gguf, quantization_config=GGUFQuantizationConfig(compute_dtype=torch.bfloat16),
        torch_dtype=torch.bfloat16, config=BASE, subfolder="transformer")
    # Schedule that the Lightning LoRA was distilled with (fixed shift of 3).
    sched = FlowMatchEulerDiscreteScheduler.from_config({
        "base_image_seq_len": 256, "base_shift": math.log(3), "invert_sigmas": False,
        "max_image_seq_len": 8192, "max_shift": math.log(3), "num_train_timesteps": 1000,
        "shift": 1.0, "shift_terminal": None, "stochastic_sampling": False,
        "time_shift_type": "exponential", "use_beta_sigmas": False,
        "use_dynamic_shifting": True, "use_exponential_sigmas": False,
        "use_karras_sigmas": False})
    p = QwenImageEditPlusPipeline.from_pretrained(
        BASE, transformer=tr, scheduler=sched, torch_dtype=torch.bfloat16)
    p.load_lora_weights(MODEL_DIR + "/lightning", weight_name=LIGHTNING_FILE,
                        adapter_name="lightning")
    for f in sorted(os.listdir(MODEL_DIR + "/anypose")):
        if f.endswith(".safetensors"):
            p.load_lora_weights(MODEL_DIR + "/anypose", weight_name=f,
                                adapter_name="helper" if "helper" in f else "base")
    p.enable_model_cpu_offload()  # one part on the GPU at a time
    p.vae.enable_tiling()
    pipe = p
    POSE_READY = True
    _mark("load", time.time() - t0)
    print(json.dumps({"loaded": True, "gpu": torch.cuda.get_device_name(0),
                      "model": os.path.basename(gguf),
                      "adapters": p.get_list_adapters(),
                      "zero_cond_t": tr.config.get("zero_cond_t"),
                      "load_seconds": round(time.time() - t0)}))


def _open(path):
    """Open an image upright, with any transparency placed on white."""
    from PIL import Image, ImageOps
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGBA")
    bg = Image.new("RGBA", im.size, "white")
    bg.alpha_composite(im)
    return bg.convert("RGB")


def _size_for(im, area=1024 * 1024):
    r = max(0.4, min(2.5, im.width / im.height))
    w = math.sqrt(area * r)
    return int(round(w / 32) * 32), int(round(w / r / 32) * 32)


def copy_pose(jobs):
    """jobs: list of dicts with keys
         character (required), pose (required): file paths on this runtime
         name="pose", n=1, seed=None, strength=0.7 (AnyPose LoRAs), steps=4,
         background="keep" | "plain", extra="" (added to the prompt),
         width / height = None (default: shape of the pose image, about 1 MP)
       Prints JSON: {"images": [{"path", "seed", "seconds", "width", "height"}], ...}"""
    import torch
    if pipe is None:
        return print(json.dumps({"error": "model not loaded; call load() first"}))
    results = []
    for job in jobs:
        char, pose = _open(job["character"]), _open(job["pose"])
        w, h = _size_for(pose)
        w, h = int(job.get("width") or w), int(job.get("height") or h)
        s = float(job.get("strength", 0.7))
        pipe.set_adapters(["lightning", "base", "helper"], [1.0, s, s])
        prompt = PROMPT + (PLAIN_BG if job.get("background") == "plain" else KEEP_BG)
        if job.get("extra"):
            prompt += " " + job["extra"]
        seed0 = job.get("seed")
        seed0 = int(seed0) if seed0 is not None else int(time.time() * 1000) % 2**31
        name = "".join(c if c.isalnum() or c in "-_" else "_" for c in job.get("name", "pose"))[:60]
        for i in range(int(job.get("n", 1))):
            t0 = time.time()
            img = pipe(image=[char, pose], prompt=prompt, width=w, height=h,
                       num_inference_steps=int(job.get("steps", 4)), true_cfg_scale=1.0,
                       generator=torch.Generator("cpu").manual_seed(seed0 + i)).images[0]
            path = os.path.join(OUT_ROOT, f"{name}_{seed0 + i}.png")
            img.save(path)
            _mark("generate", time.time() - t0, images=1)
            results.append({"path": path, "seed": seed0 + i, "width": img.width,
                            "height": img.height, "seconds": round(time.time() - t0, 1)})
    print(json.dumps({"images": results,
                      "peak_gpu_gb": round(torch.cuda.max_memory_allocated() / 1e9, 1)}))


print(json.dumps({"pose_runtime": "defined", "setup_done": os.path.exists(SETUP_DONE)}))
