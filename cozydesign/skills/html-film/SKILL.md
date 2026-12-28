---
name: html-film
description: Make a short video (launch clip, explainer, title card, animated chart, UI demo) as an HTML page rendered to MP4 frame by frame. Use when asked to turn a page, idea, or feature into a video.
---

# HTML film

Build a video as a web page whose whole picture depends only on the time you ask for. Step through that time one frame at a time, photograph each frame, and join the pictures into an MP4. Every render of the same page gives the same film, and every word and colour stays editable.

This skill makes a video file. For motion inside a product use `animate` or `micro-interactions`; for a scrolling marketing page use `awwwards-quality-sites`; to copy an existing movement measure it first with `match-motion`.

## Hard rules

1. **Time in, picture out.** Everything visible is set by `film.seek(t)`. The full contract is in [timeline-rules.md](timeline-rules.md).
2. **Numbers before scenes.** Write the shot plan first. An adjective without a number becomes the default look.
3. **Real things only.** Real product screens, real figures, the developer's own words. Label placeholders and example numbers as such. Never invent a claim, a quote or a customer.
4. **Look at the frames before handing over.** A page that runs without errors can still render a blank film.
5. **Ask before installing** a browser, `ffmpeg` or a library, and before downloading music or footage.
6. **Build what was asked.** No voiceover, captions or extra formats unless requested.

## Workflow

### 1. Settle the brief

Find out, from the request or the project first: what it is about in one sentence, who watches it and where, length, shape and sound. Ask once, only for what is missing and matters. Otherwise state your assumptions in one line:

| Setting | Default |
| --- | --- |
| Size | 1920x1080; 1080x1920 for phone feeds; 1080x1080 for square |
| Frame rate | 30 fps; 60 for fast interface demos |
| Length | Title card 3-6 s, feature clip 15-30 s, explainer 30-60 s |
| Sound | Silent, unless a track is supplied or requested |

### 2. Check the tools

Rendering needs a browser the agent can script and `ffmpeg`. If one is missing, say so now, not at the end. Without them you can still deliver the page with its preview player.

### 3. Choose the story

For anything over about 15 seconds, offer **three short storylines** in words: the first two seconds, the beats in one line, the look in one line. Make them different films, not three titles for one film. Recommend one and let the developer pick. For a shorter piece, or when they asked for no stops, choose and say why.

### 4. Write the shot plan

Fill the template in [review.md](review.md): look, motion and shots as numbers, plus a list of what this film must not become. Take the look from the project's design system, the brand or a reference. If there is none, use `web-design-engineer` or `better-colors` and `better-typography`.

### 5. Build

Lay the page out by the contract in [timeline-rules.md](timeline-rules.md): one stage, one wrapper per scene, one timeline. Take easing, holds, cuts and transitions from [film-motion.md](film-motion.md). Build the still composition of each shot first, check it, then add movement.

### 6. Review

Photograph the key frames and do the review pass in [review.md](review.md). Fix what breaks understanding first, then timing, then detail.

### 7. Render and check the file

Render with the steps in [timeline-rules.md](timeline-rules.md). Confirm size, frame rate, length and sound on the finished file, and look at its first, middle and last frames.

## Output

- **The video** and the page it came from, with paths.
- **Facts:** size, frame rate, length, sound or silent.
- **Choices made:** the story, the look, and what you assumed.
- **Checked and not checked.** Sound can be measured but not heard, so say so.
- **Weakest shot**, and what more time would improve.

## Not covered

Editing long footage, cloning a voice or a person, and generated video. For large productions, ready-made blocks or a visual editor, [HyperFrames](https://github.com/heygen-com/hyperframes) is a full tool built for this. It installs and runs code and sends a usage note unless declined, so it is the developer's decision.

Method adapted from HyperFrames by HeyGen (Apache 2.0). See [CREDITS.md](../../CREDITS.md).
