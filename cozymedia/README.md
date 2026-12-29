# cozymedia

*Pictures and clips, but cozy.* Three skills that make images and short videos on
**your own Google Colab GPU**. A companion plugin to [cozypowers](../README.md), in
the same marketplace.

## This one contains code

The other plugins here ship zero executable code. **This one does not follow that
rule**: it carries six Python scripts, because running a model on a GPU needs them.

- **Nothing runs on its own.** No hooks. The scripts run only when you use a skill.
- **No telemetry.**
- **Where they run.** The three `*_runtime.py` scripts run on the Colab machine. The
  other three run beside Claude and only move files to and from that machine.
- **What they contact.** Colab, Hugging Face (models), PyPI (Python packages) and
  GitHub (ComfyUI and a background-removal model). `create-video` also asks
  `ipinfo.io` (or `ifconfig.co`) which country the Colab machine is in, because of its
  model's licence.

## What's inside

| Skill | What it does | Model |
|---|---|---|
| `create-image` | Images, icons, sprites, characters and backgrounds from text | Z-Image Turbo |
| `copy-pose` | Puts the character from one image into the pose from another | Qwen-Image-Edit-2511 with AnyPose |
| `create-video` | 4-15 second clips with sound, from text, a first or last frame, or reference images | MiniMax H3 |

## You need

- A Google Colab account with compute units. An L4 GPU is enough for all three.
- The **Colaboratory MCP** connector in Claude, with its tools on **Always allow**.
  Otherwise the GPU sits idle, and may be taken back, while an approval card waits.
- Network access from Claude's sandbox to `*.colab.dev`.

## Install

```
/plugin marketplace add jCortuna/cozypowers
/plugin install cozymedia@cozypowers
```

## Measured times

One run of each skill, one after another on a single new L4, December 2026:

| Skill | Setup | Load | Making it |
|---|---|---|---|
| `create-image` | 1 min 36 s | 72 s | 15-20 s per 832x1216 image |
| `copy-pose` | 1 min 42 s | 44 s | 2 min 10 s for one image |
| `create-video` | 2 min 46 s | in the render time | 5 min 9 s for a 5-second 640x928 clip |

Setup repeats on every new machine, so plan everything first and make it in one go.

## Licence limits on create-video

MiniMax H3 has its own licence. In short (read the
[full text](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/LICENSE)):

- **Not in the US, UK, EU or South Korea.** You may not use the model there, or use or
  show its videos there. The skill refuses to set up on a Colab machine in those places.
- Products and services made with it must say **"Powered by MiniMax H3"**, and
  commercial ones must show "MiniMax H3" prominently.
- Companies whose products and services make more than 20 million US dollars a year
  need written permission from MiniMax first.

This is a summary, not legal advice. For the other models, see [CREDITS.md](CREDITS.md).

## Honest limits

- `create-video` from reference images (`refs`) has not been rendered end to end yet.
  First-frame video has.
- Package versions are pinned. If Colab changes and they no longer install, setup falls
  back to the newest versions and reports `UNPINNED`.
- `copy-pose` is less reliable with pixel art and very complex poses.
