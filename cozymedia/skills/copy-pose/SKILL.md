---
name: copy-pose
description: Copy the pose from one image onto the character in another, using Qwen-Image-Edit-2511 with the AnyPose LoRA on the user's own Google Colab GPU. Use for /copy-pose, "pose transfer", "make this character do this pose" or "re-pose my character" with two images. For new images from text alone, use create-image.
---

# /copy-pose

Takes a **character image** and a **pose image**, and draws the character in that pose. Runs
Qwen-Image-Edit-2511 with the AnyPose and 4-step Lightning LoRAs (all Apache 2.0, commercial use
allowed) on the user's Colab GPU, through the **Colaboratory MCP** connector. Images move through
your **code sandbox**, which must be allowed to reach `*.colab.dev`.

- `scripts/pose_runtime.py`: runs on the Colab runtime (setup, loading, pose copying).
- `scripts/transfer.py`: runs in your sandbox (uploads inputs, downloads results).

## Rules

- **Approval cards stop everything.** If the app asks the user to allow each Colab command, the GPU sits
  idle until they tap, and Colab may take it back. Before starting a GPU, ask the user (once) whether the
  Colab tools are on "Always allow" at claude.ai/customize/connectors, under Colaboratory MCP. A long gap
  between a call and its result usually means a card was waiting. Only the user can change this.
- **Never show the runtime token.** `get_runtime` and `create_runtime` return
  `connectionInfo.token`. Write it straight to a file and pass that file to `transfer.py`.
  Never put it in a reply.
- **Decline** sexual content, and edits that put a real person in a degrading or deceptive scene.
- **The GPU costs compute units while it runs.** Before starting one, give the user a short plan
  and get their approval. Never run more than one GPU runtime; reuse one that is running.
- Post short updates during slow steps.
- **Colab takes an idle machine back** after roughly 15 minutes, with everything on it. Never leave
  more than 10 minutes between calls during a job, and download results as soon as they are made.
- **Batch:** collect every image pair before starting the GPU, so setup is paid for once.

## Step 1: Check the two images

Ask which image is the character and which is the pose if it isn't clear. Look at both:
- One figure in each. Extra people confuse the model; offer to crop.
- Full-body images work best. Hidden body parts get invented.
- Decide the character's style, because it changes the settings in step 4: **realistic or 3D**, or
  **cartoon** (flat 2D, line art, chibi, animal mascots). Pixel art and very complex poses are
  less reliable; say so beforehand.
- Note the outfit details that must survive (boots, belt items, hats, props). Small items can
  vanish, so name them in `extra`.

## Step 2: Find or start a GPU

1. `list_runtimes`. Reuse an L4, A100 or G4. Do not use a T4: it has too little memory.
2. If there is none, and the user approved: `list_runtime_specs`, then `create_runtime` with the
   first **eligible** of GPU / L4 / standard, GPU / A100 / standard, GPU / G4 / standard. Pass a new UUID as
   `requestId`. On `DEADLINE_EXCEEDED` repeat the identical call. On `FAILED_PRECONDITION` try
   the next one. Tell the user which GPU started.

A runtime used by create-image can be reused, but its loaded model fills the GPU. Close that
session first, if the user agrees.

## Step 3: Prepare the model

Use one session, for example `runtimes/<id>/sessions/copy-pose`, with a new UUID as
`executionId` for each call.

1. `print(globals().get("POSE_READY", False))`. If `True`, go to step 4.
2. Run `import os; os.makedirs("/content/copy-pose/in", exist_ok=True)`.
3. Get the URL and token from `get_runtime`, write the token to `/tmp/colab_token`, then:
   `python scripts/transfer.py --url <url> --token-file /tmp/colab_token upload scripts/pose_runtime.py=pose_runtime.py`
4. Run each as its own `execute_code`:
   - `exec(open("/content/copy-pose/in/pose_runtime.py").read())`
   - `start_setup()`: installs pinned libraries and downloads about 36 GB at the same time, in the
     background.
   - `wait_setup(45)`: repeat until `"setup": "done"`. On `"failed"`, show `log_tail` and stop.
   - `load()`: about 1 minute. Library warnings are harmless if it prints `"loaded": true`.

## Step 4: Copy the pose

1. Upload the images:
   `python scripts/transfer.py --url <url> --token-file /tmp/colab_token upload <character>=char.png <pose>=pose.png`
2. Run `copy_pose([<job>])`. Always describe the character in `extra`. Settings by style:
   - **Realistic or 3D:** `strength` 0.7. In `extra`, name the outfit items and props to keep.
   - **Cartoon:** `strength` 0 and `background` "plain". In `extra`, write: "The result shows only
     the character from image 1: <full description and art style>. The person from image 2 does
     not appear." At 0.7 a cartoon is stretched to human proportions, and without the description
     the result can simply be the pose person.

   Job keys:

| Key | Meaning | Default |
|---|---|---|
| `character`, `pose` | `/content/copy-pose/in/...` paths | required |
| `name` | output name | `pose` |
| `n` | number of versions | 1 |
| `seed` | repeatable result | random |
| `background` | `"keep"` the character's, or `"plain"` white | `keep` |
| `extra` | details to protect, or fixes | none |
| `strength` | AnyPose strength | 0.7 |
| `steps` | denoising steps | 4 |
| `width`, `height` | output size, multiples of 32 | the pose image's shape, about 1 MP |

An L4 takes about 80 seconds an image. A call can be cut off after 60 to 230 seconds, so ask for
**at most 2 images per call**. After a timeout the code keeps running: repeat the **identical** call,
with the same `executionId`, to reattach to it.

## Step 5: Fetch and inspect

1. `python scripts/transfer.py --url <url> --token-file /tmp/colab_token download --out <dir> <path> [...]`
2. **Look at every result** beside both inputs. Check the pose, face, hands, feet, outfit and
   props. Fix problems before showing them, with at most two retries:
   - **Missing or changed item:** describe it in `extra` ("wears brown boots on both feet").
   - **Pose not followed:** raise `strength` (cartoon 0.35, realistic 0.85), or try another seed.
   - **Pose person's face or clothes leak in:** `strength` 0.55, and describe the character in `extra`.
   - **Wrong or chequered background:** `background: "plain"`, or describe the background in `extra`.
3. Show the user the results, and name any flaw that remains.

## Step 6: Finish

Report the seed and settings, then ask whether to keep the GPU for more or shut it down. On shut
down, check that every result was downloaded, then run `safe_to_stop()`. If it says `"safe": true`,
call `delete_runtime`; if not, tell the user what else is using the machine and leave it. Deleting erases the runtime, and the next run downloads the models again.
Delete `/tmp/colab_token`.

## Troubleshooting

- **Where did the time go?** `timings()` lists the seconds spent on each stage. `"versions":
  "UNPINNED"` means the tested versions no longer install; tell the user the skill needs an update.
- **401, 403 or 404 from transfer.py:** the token expired (about an hour). Call `get_runtime` again.
- **Sandbox can't reach colab.dev:** the user adds `*.colab.dev` to the allowed websites in Settings.
- **Connector asks for sign-in:** the user reconnects the Colaboratory MCP connector.
- **Out of memory:** use a new session and load again; the download is kept while the runtime lives.
