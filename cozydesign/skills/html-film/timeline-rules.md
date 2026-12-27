# Timeline rules

One test decides whether a page can be filmed: **does frame 90 look the same whether you arrive from frame 89, from frame 200, or first?**

## The contract

The page exposes one object:

```js
window.film = { width: 1920, height: 1080, fps: 30, duration: 20, ready, seek };
// ready: a promise that resolves when fonts, images and data are loaded
// seek(t): draws the picture for t seconds, and nothing else
```

1. **No real clock.** No `Date.now()`, `performance.now()`, timers or free-running `requestAnimationFrame` in the picture. The preview player is the only exception.
2. **No memory between frames.** Compute a value from `t`, never by adding to the last one. Turn a physics loop into a formula, or calculate its path once before `ready`.
3. **Seeded randomness.** Derive scatter from the item's index or a seeded generator, never plain `Math.random()`.
4. **Nothing loads during the film.** Fonts, images and data are local files, loaded before `ready`.
5. **One owner per property.** Two animations on one element's `transform` fight. Nest wrappers: one moves, one scales.
6. **Hide scenes with `opacity` or `visibility`, never `display: none`.** Removing an element from layout cancels its CSS animations.
7. **Every loop is finite**, or is a formula of `t`.
8. **No layout reads while seeking.** Measure once before `ready`.

## Starting page

CSS animations carry the simple moves. Delays count from the start of the film, `both` holds the first and last states, and the page pauses them all and sets their time.

```html
<!DOCTYPE html>
<meta charset="utf-8">
<style>
  body { margin: 0; }
  #stage { position: relative; width: 1920px; height: 1080px; overflow: hidden; background: #f4f1ea; }
  .scene { position: absolute; inset: 0; visibility: hidden; }
  .line { animation: arrive 700ms cubic-bezier(.16, 1, .3, 1) both; animation-delay: calc(var(--at) * 1s); }
  @keyframes arrive { from { opacity: 0; filter: blur(8px); } to { opacity: 1; filter: blur(0); } }
</style>
<main id="stage">
  <section class="scene" data-start="0" data-end="4"><h1 class="line" style="--at: 0.2">One clear line</h1></section>
  <section class="scene" data-start="4" data-end="8"><p id="count">0</p></section>
</main>
<script>
  const scenes = [...document.querySelectorAll('.scene')];
  const count = document.querySelector('#count');
  let animations = [];

  const clamp = x => Math.min(1, Math.max(0, x));
  const easeOut = x => 1 - (1 - clamp(x)) ** 4;

  function draw(t) {                       // anything CSS cannot express, as a formula of t
    count.textContent = Math.round(1200 * easeOut((t - 4.3) / 1.2));
  }

  function seek(t) {
    for (const a of animations) a.currentTime = t * 1000;
    for (const s of scenes) s.style.visibility = t >= +s.dataset.start && t < +s.dataset.end ? 'visible' : 'hidden';
    draw(t);
  }

  const ready = (async () => {
    await document.fonts.ready;
    await Promise.all([...document.images].map(i => i.decode()));
    animations = document.getAnimations();  // keep the list: finished ones drop out of later calls
    animations.forEach(a => a.pause());
    seek(0);
  })();

  window.film = { width: 1920, height: 1080, fps: 30, duration: 8, ready, seek };

  if (location.hash === '#play') ready.then(() => {   // preview only
    const from = performance.now();
    (function tick() { seek(((performance.now() - from) / 1000) % film.duration); requestAnimationFrame(tick); })();
  });
</script>
```

A scene shows from its start up to, but not including, its end, so the last scene's `data-end` equals the film's `duration`.

With GSAP already in the project: build one `gsap.timeline({ paused: true })` and call `tl.time(t)` in `seek`. With Lottie: load with `autoplay: false` and call `goToAndStop(t * 1000)`. Footage is the hard case, because browsers do not seek video exactly: export it to numbered images with `ffmpeg` and show image `n` for frame `n`.

## Rendering

Write a short temporary script outside the delivered files that does the following:

1. Open the page at `film.width` x `film.height` with device scale factor 1, and wait for `film.ready`.
2. For `i` from `0` to `duration * fps - 1`: call `film.seek(i / fps)`, then save a PNG screenshot as `frames/00000.png` and so on. Taking the screenshot waits for the paint.
3. Stop on any page error or missing file. Do not render past it.

If a page will not load its files from `file://`, serve the folder on localhost.

Join the frames:

```bash
ffmpeg -framerate 30 -i frames/%05d.png -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p \
  -vf "scale=out_color_matrix=bt709:out_range=tv" -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -movflags +faststart film.mp4
```

Add a track that fades out over the last second of a 20-second film, at a social-media loudness:

```bash
ffmpeg -i film.mp4 -i music.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 \
  -af "loudnorm=I=-15:TP=-1,afade=t=out:st=19:d=1" -t 20 film-sound.mp4
```

Width and height must be even numbers.

## Checks

**Repeatable:** photograph five frames in order, then the same five in a shuffled order. They must be identical files. If not, look for a real clock, a running total or a late font.

**The file:**

```bash
ffprobe -v error -show_entries stream=codec_type,width,height,avg_frame_rate,nb_frames,duration -of default=nw=1 film.mp4
```

**Blank or frozen stretches.** Each result is a question: a hold can be deliberate, but a "freeze" where something should move often means it is covered or hidden:

```bash
ffmpeg -v info -i film.mp4 -vf "blackdetect=d=0.2,freezedetect=n=0.001:d=3" -an -f null - 2>&1 | grep -E "black_start|freeze_"
```

## Common faults

| Symptom | Usual cause |
| --- | --- |
| Blank scene | Wrong `data-start`, scene hidden with `display: none`, or an error before `ready` |
| Element vanishes after its move | Missing `both`, or the animation list was read again mid-film |
| Something shows before its cue | `both` also holds the *first* state from second zero. Start it at `opacity: 0`, or hide it in `draw` until its time |
| Differs between renders | Real clock, unseeded random, font arriving late |
| Jump at a cut | The end of one scene and the start of the next do not agree |
| Bands in a dark gradient | Large smooth gradients compress badly; use a flat colour or add slight grain |
| Thin lines or pale tints disappear | Web values are too fine for video; use 2px and 15% or more |

## Putting the video on a page

Add `muted`, `playsinline` and a `poster`. Give it controls or a pause button if it runs longer than 5 seconds. Under `prefers-reduced-motion` show the poster instead of playing automatically. If it carries information, provide captions or the same content as text.
