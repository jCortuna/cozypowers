---
name: create-video
description: Generate short video clips with sound from text, a first/last frame or reference images, with the MiniMax H3 model in ComfyUI on the user's own Google Colab GPU, through the Colaboratory MCP connector. Use when the user types /create-video, or asks to make, animate or generate a video, clip, reel or animated shot.
---

# /create-video

Makes 4-15 second clips, with speech, sound and music, using **MiniMax H3** in ComfyUI on the user's
Colab GPU, through the **Colaboratory MCP** connector. Longer videos are several clips edited together.

- `scripts/h3_runtime.py`: runs on the Colab runtime (setup, queue, status).
- `scripts/transfer.py`: runs in your sandbox (uploads images, downloads clips).

## Rules

- **Approval cards stop everything.** If the app asks the user to allow each Colab command, the GPU sits
  idle until they tap, and Colab may take it back. Before starting a GPU, ask the user (once) whether the
  Colab tools are on "Always allow" at claude.ai/customize/connectors, under Colaboratory MCP. A long gap
  between a call and its result usually means a card was waiting. Only the user can change this.
- **Plan everything before starting the GPU.** Rendering is the main cost: about 5 minutes for a
  5-second clip on an L4 at 640x1120. Agree the shot list, prompts, input images and shutdown choice first.
- **Give one plan and get one approval**: the clips, the estimated time (setup about 5 minutes, plus
  rendering) and whether to shut the GPU down at the end.
- **Never run more than one GPU runtime.** Reuse one that is running, unless it is busy.
- **Never show the runtime token.** Write `connectionInfo.token` straight to a file.
- **Licence:** MiniMax H3 may not be used in, and its videos may not be shown in, the **US, UK, EU or
  South Korea**. `start_setup` refuses a runtime there. Do not work around it. Tell the user, and
  remind them to limit a post's audience. Published work must say **"Powered by MiniMax H3"**.
- **Decline** sexual content, and deceptive or degrading videos of real people. Do not use a real
  person's voice or face without their consent.

## Step 1: Check the network first

Do this before any GPU starts. Your sandbox must reach `*.colab.dev`, and every new runtime has a new
address, so a single saved address is not enough. If it is not allowed, ask the user to add
`*.colab.dev` to the allowed domains once: on claude.ai under **Settings → Capabilities**; in Claude
Code on the web in the environment's **Network access** settings. An approval left waiting while a
GPU runs can cost the whole machine.

## Step 2: Plan the clips

Each clip is a job for `queue()`:

| Key | Meaning | Default |
|---|---|---|
| `prompt` | what is seen, said and how the camera moves | required |
| `name` | output name | `clip` |
| `seconds` | 3.75-15, rounded up to the model's steps | 5 |
| `width`, `height` | multiples of 32 | 640 x 1120 |
| `first_frame`, `last_frame` | uploaded image names | none |
| `refs` | up to 9 uploaded images, called `<Picture 1>`, `<Picture 2>`... in the prompt | none |
| `sound`, `music` | sound effects, background music | none |
| `seed` | repeatable result | random |

- **Which mode?** `first_frame` when the clip must start from an exact picture. `refs` to keep a
  character or place the same across clips. Neither for text only. A job cannot use both.
- Describe the shot, the setting, the characters, one or two actions in order, then the camera. The
  model has no negative prompt, so say what should be seen ("her mouth stays closed").
- Speech: `(S1) says <d>[Tagalog] Naiwan ko pala sa mesa.</d>`, with the tone in plain words.
- Repeat the same style and character description in every clip of one video.
- Do not ask the model for on-screen text. Add lettering when editing.
- Save the job list in a file in your sandbox, so it survives if the machine is lost.

## Step 3: Get a GPU

1. `list_runtimes`. Reuse an L4, A100 or G4. A T4 is too small. If another session is using it, ask
   the user before you close anything.
2. Otherwise `list_runtime_specs`, then `create_runtime` with the first **eligible** of GPU / L4 /
   standard, GPU / A100 / standard, GPU / G4 / standard, with a new UUID as `requestId`. On
   `DEADLINE_EXCEEDED` repeat the identical call. On `FAILED_PRECONDITION` try the next.

## Step 4: Set up (about 5 minutes on a new machine)

Use one session, `runtimes/<id>/sessions/create-video`, and a new UUID as `executionId` for each call.
Calls can be cut off after about 60 seconds, so keep waits at 45. If a call times out, repeat the
**identical** call: it reattaches instead of running twice.

1. Run `import os; os.makedirs("/content/create-video/in", exist_ok=True)`.
2. Get the URL and token from `get_runtime`, write the token to `/tmp/colab_token`, then upload the
   script and every input image:
   `python scripts/transfer.py --url <url> --token-file /tmp/colab_token upload scripts/h3_runtime.py=h3_runtime.py hero.png=hero.png`
3. `exec(open("/content/create-video/in/h3_runtime.py").read())`
4. `start_setup(["frames"])`, `start_setup(["refs"])` or both: only the modes the jobs need. It
   downloads about 44 GB for one mode and 61 GB for both.
   - `"wrong region"`: delete the runtime **you just created** and create another. After two tries,
     stop and tell the user.
   - Do not set up another skill (create-image, copy-pose) at the same time: they slow each other
     down badly.
5. `wait_setup(45)`: repeat until `"done"`. On `"failed"`, show `log_tail` and stop.
6. `start_server()`.

## Step 5: Queue everything, then collect

1. `queue([<all jobs>])`. It checks every job first and queues nothing if one is wrong.
2. For a new character or style, queue one clip first and show it before queueing the rest.
3. `status(45)`: repeat until `"left": 0`. **Never leave more than 10 minutes between calls.** Colab
   takes an idle machine back after roughly 15 minutes, with everything on it, even while it renders.
4. **Download each clip and its `sheet` as soon as it finishes**, not at the end:
   `python scripts/transfer.py --url <url> --token-file /tmp/colab_token download --out <dir> <path> <sheet>`
5. Look at the contact sheet: faces, hands, outfit, actions, stray text. Queue a retake with a new
   seed or a clearer prompt while other clips render.
6. If `status` says ComfyUI stopped: `start_server()`, then `resume()`. If the whole runtime is gone,
   start again from step 3 and queue only the clips you have not downloaded.

## Step 6: Finish

1. Check that every clip is on your side and opens.
2. Run `timings()` and report setup, load and render times, with each clip's seed.
3. If the user chose to shut down: run `safe_to_stop()`. If `"safe": true`, call `delete_runtime`. If
   not, tell the user what is still using the machine and leave it. If they did not choose, ask, and
   say that it uses compute units until it stops.
4. Delete `/tmp/colab_token`.

## Troubleshooting

- **401, 403 or 404 from transfer.py:** the token expired (about an hour). Call `get_runtime` again.
- **"another program holds ... MB of the GPU":** another session has a model loaded. With the user's
  agreement, close it with `delete_session`.
- **Out of memory:** use a shorter clip or a smaller size.
- **Connector asks for sign-in, or 403 on every Colab tool:** the user reconnects the Colaboratory
  MCP connector.
