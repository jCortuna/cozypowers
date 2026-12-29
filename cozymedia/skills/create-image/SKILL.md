---
name: create-image
description: Generate images and game assets (item icons, sprites, characters, backgrounds, textures, UI art, concept art) with the open-source Z-Image Turbo model running on the user's own Google Colab GPU, through the Colaboratory MCP connector. Use when the user types /create-image, or asks to create, generate, draw or make an image, picture, icon, sprite or other game asset.
---

# /create-image

Make images with **Z-Image Turbo** (open source, Apache 2.0, commercial use allowed) on the user's
Colab GPU. The Colab work goes through the **Colaboratory MCP** connector (tools such as
`list_runtimes`, `create_runtime`, `create_session`, `execute_code`, `get_runtime`). The finished
images come back through your **code sandbox**, which must be allowed to reach `*.colab.dev`.

Two files ship with this skill:
- `scripts/zimage_runtime.py`: runs on the Colab runtime (setup, model loading, generation).
- `scripts/fetch_images.py`: runs in your sandbox (downloads finished images from the runtime).

## Rules

- **Approval cards stop everything.** If the app asks the user to allow each Colab command, the GPU sits
  idle until they tap, and Colab may take it back. Before starting a GPU, ask the user (once) whether the
  Colab tools are on "Always allow" at claude.ai/customize/connectors, under Colaboratory MCP. A long gap
  between a call and its result usually means a card was waiting. Only the user can change this.
- **Never show the runtime token.** `get_runtime` and `create_runtime` return
  `connectionInfo.token`. Write it straight to a file in the sandbox and pass that file to
  `fetch_images.py`. Never echo it, print it or put it in a reply.
- **No sexual or explicit content.** Decline those requests. Violence, horror and dark themes
  that suit a game are fine.
- **The GPU costs the user compute units for as long as it runs.** Never create more than one
  GPU runtime. Reuse what is running. Delete a runtime only when the user asks (step 6).
- Keep the user posted with short updates during the slow steps (a cold start takes about 3-5 minutes).
- **Colab takes an idle machine back** after roughly 15 minutes, with everything on it. Never leave
  more than 10 minutes between calls during a job, and fetch images as soon as they are made.
- **Calls can be cut off after about 60 seconds.** Pass a new UUID as `executionId` each time. If a
  call times out, repeat the **identical** call: it reattaches instead of running twice.

## Step 1: Plan the images

Turn the request into one or more **jobs**. Each job is a dict:
`{"prompt", "name", "n", "width", "height", "seed", "transparent", "folder"}`.
Only `prompt` is required. The defaults are 1 image, 1024x1024, a random seed and no transparency.

Write rich, specific prompts. Z-Image Turbo follows long descriptions well, needs **no negative
prompt** and renders **text in quotes** accurately (`a wooden sign that says "SHOP"`).

| Asset type | Prompt pattern | Size | transparent |
|---|---|---|---|
| Item icon | `game item icon of <thing>, <style>, centered, single object, plain white background` | 1024x1024 | yes |
| Character or sprite | `full body <character>, <pose>, <style>, centered, plain white background` | 832x1216 | yes |
| Background or scene | `<scene>, <time/light>, <style>, wide establishing shot, no characters` | 1344x768 | no |
| Tileable texture | `seamless tileable texture of <material>, top-down, even lighting, <style>` | 1024x1024 | no |
| UI element | `game UI <element>, <style>, flat front view, plain white background` | 1024x1024 | yes |
| Concept art | free-form | 1216x832 | no |

- Sizes are snapped to multiples of 16 (256-2048).
- If the user named no style, ask once, or default to the style of earlier images in the chat.
- Set `folder` by asset type (`icons`, `characters`, `backgrounds`, `textures`, `ui`, `concept`).
  Set `name` to a short slug (`fire_sword`).
- For variations, use `n` (2-4) and report each seed. To redo an image with small prompt
  changes, keep its seed.
- **Batch:** plan every image first and send them together, so setup is paid for once. Put at most
  about 25 images in one `generate` call, to stay within Colab's 600-second limit.

## Step 2: Find or start a GPU runtime

1. `list_runtimes`. If a runtime with `accelerator` L4, A100, G4 or H100 exists, use it.
   Use a T4 only if it is the only one, and note that it is slower.
2. If none exists: `list_runtime_specs`, then `create_runtime` with the first **eligible**
   spec in this order: **GPU / L4 / standard**, GPU / A100 / standard, GPU / G4 / standard,
   GPU / T4. Pass a new random UUID as `requestId`. On `DEADLINE_EXCEEDED`, repeat the
   *identical* call (same requestId) to keep waiting. On `FAILED_PRECONDITION` (no capacity or
   quota), try the next spec. Tell the user which GPU you started.

## Step 3: Find or prepare a session with the model loaded

1. `list_sessions` on the runtime. For each session, `execute_code`:
   `print(globals().get("ZIMAGE_READY", False))`. If one prints `True`, use that session and
   go to step 4.
2. Otherwise `create_session` and run these, **each as its own `execute_code`** in that session:
   1. The full text of `scripts/zimage_runtime.py`. It only defines functions.
   2. `start_setup()`: installs pinned libraries and downloads the model (about 31 GB) at the
      same time, in the background. If it was already done on this runtime, it says `done`.
   3. `wait_setup(45)`: repeat until it prints `"setup": "done"`. Each call reports how much
      has downloaded so far; share that with the user. On `"failed"`, show the user the
      `log_tail` and stop.
   4. `load()`: loads the model onto the GPU (about 1-3 minutes) and prints the GPU and mode.

## Step 4: Generate

`execute_code` in the ready session:
`generate(<jobs as a Python list of dicts>)`. It prints JSON with each image's `path`, `seed`,
size and seconds. Each image takes about 14 seconds on an L4 at 1024x1024.

## Step 5: Bring the images back and show them

1. `get_runtime` to get `connectionInfo.url` and `connectionInfo.token`. Fetch a fresh one each
   time, because tokens expire.
2. In your sandbox, write the token to a file without printing it, for example
   `/tmp/colab_token`, then run:
   `python scripts/fetch_images.py --url <url> --token-file /tmp/colab_token --out <outputs dir> <path> [<path> ...]`
   Use the outputs folder for files shared with the user (on claude.ai:
   `/mnt/user-data/outputs`).
3. Delete the token file. Show or share every image in the chat.
4. If a fetch fails with 401/403, call `get_runtime` again and retry once. If the sandbox can't
   reach `colab.dev` at all, tell the user to add `*.colab.dev` under **Settings → Capabilities
   → Allowed websites**.

## Step 6: Report and finish

Give a short summary: what was made, each image's seed, generation time and which GPU was used.
Then ask whether to **keep the GPU running** for more images, or **shut it down** to stop using
compute units. If they choose shut down, check that every image was fetched, then run
`safe_to_stop()`. If it says `"safe": true`, call `delete_runtime` on that runtime. If not, tell the
user what else is using it and leave it running. This deletes
everything on it; the images are already in the chat.

## Troubleshooting

- **Where did the time go?** `timings()` lists the seconds spent on install, download, load and
  generation. `"versions": "UNPINNED"` means Colab changed and the tested versions no longer install;
  tell the user the skill needs an update.
- **403 on every Colab tool:** the connector's Google sign-in lacks access. Reconnect the
  Colaboratory MCP connector.
- **CUDA out of memory:** reduce the size or `n`. If it persists, the session is in a bad state:
  create a new session and redo step 3 (setup is already cached, so it's quick).
- **Black or blank images on a T4:** `load()` applies a float16 fix automatically. If images
  are still black, use an L4 or A100 instead.
- **Execution cut off at 600 s:** split jobs into smaller `generate` calls.
