# Recording a reference

The goal is a numbered set of frames of exactly the part to copy, starting at the trigger, plus any true values the source gives up. The same steps, run later on the copy, are the verification.

```text
.match-motion/<name>/
  spec.md
  ref/       frames/0000.png ...  declared.json  track.json
  copy-1/    the same files for round 1
```

## Pick the route

| Source | Route | Quality of the numbers |
| --- | --- | --- |
| Live page, scriptable browser | A: stepped recording | Exact |
| Live page, no scriptable browser | B: by hand in DevTools | Exact for CSS, estimated for JavaScript |
| Video, GIF, screen recording | C: frames | Within one frame |
| Lottie JSON | Read the file: `fr` is the frame rate, `ip` and `op` the start and end, `ks` the keyframes | Exact |

Prefer the live page when both a page and a video of it exist.

## A. Stepped recording

Real-time recording drops frames. Instead, replace the page's clock and move it forward one frame at a time. CSS animations, CSS transitions and the Web Animations API are paused and stepped; JavaScript motion follows because it reads the replaced clock.

Install this **before the page's own scripts run** (Playwright: `page.addInitScript`):

```js
(() => {
  let now = 0, id = 0, seed = 1;
  const frames = new Map(), timers = new Map(), seen = new Set();
  performance.now = () => now;
  Date.now = () => 1.7e12 + now;
  Math.random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  window.requestAnimationFrame = f => (frames.set(++id, f), id);
  window.cancelAnimationFrame = i => frames.delete(i);
  window.setTimeout = (f, d = 0, ...a) => (timers.set(++id, { at: now + (+d || 0), run: () => f(...a) }), id);
  window.setInterval = (f, d = 0, ...a) => {
    const me = ++id, arm = () => timers.set(me, { at: now + Math.max(1, +d || 0), run: () => { arm(); f(...a); } });
    arm();
    return me;
  };
  window.clearTimeout = window.clearInterval = i => timers.delete(i);

  window.__step = dt => {
    const end = now + dt;
    for (;;) {                                   // timers due in this step, in order
      let key, next;
      for (const [k, t] of timers) if (t.at <= end && (!next || t.at < next.at)) { key = k; next = t; }
      if (!next) break;
      now = Math.max(now, next.at); timers.delete(key); next.run();
    }
    now = end;
    const due = [...frames.values()]; frames.clear(); due.forEach(f => f(now));

    const declared = [];
    for (const a of document.getAnimations()) {
      if (a.timeline !== document.timeline) continue;        // scroll-linked: driven by scroll, not time
      const timing = a.effect.getComputedTiming();
      if (!seen.has(a)) {                                    // first seen: note its real values, then hold it
        seen.add(a); a.pause(); a.currentTime = 0;
        const el = a.effect.target, g = a.effect.getTiming();
        declared.push({
          at: Math.round(now), type: a.constructor.name, name: a.animationName || a.transitionProperty || a.id,
          element: el && (el.id ? '#' + el.id : el.tagName.toLowerCase() + (el.classList[0] ? '.' + el.classList[0] : '')),
          pseudo: a.effect.pseudoElement, delay: g.delay, duration: g.duration, easing: g.easing,
          iterations: g.iterations === Infinity ? 'infinite' : g.iterations, direction: g.direction,
          keyframes: a.effect.getKeyframes()
        });
      } else if (a.playState === 'paused') {
        const t = a.currentTime + dt;
        if (t >= timing.endTime) a.finish(); else a.currentTime = t;   // finish() still fires the end events
      }
    }
    return declared;
  };

  window.__measure = selectors => Object.fromEntries(selectors.map(s => {
    const el = document.querySelector(s);
    if (!el) return [s, null];
    const r = el.getBoundingClientRect(), c = getComputedStyle(el), m = new DOMMatrix(c.transform);
    return [s, { x: r.x, y: r.y, w: r.width, h: r.height, opacity: +c.opacity,
      tx: m.e, ty: m.f, scale: Math.hypot(m.a, m.b), rotate: Math.atan2(m.b, m.a) * 180 / Math.PI,
      clip: c.clipPath, filter: c.filter }];
  }));
})();
```

Then drive it:

1. Set the viewport, load the page and wait for fonts and images.
2. Reach the state just before the trigger, then perform the trigger. For motion on load there is nothing to do.
3. For each frame: call `__step` (`0` for the first frame, then `1000 / fps`), append what it returns to `declared.json`, append `{ t, ...__measure(selectors) }` to `track.json`, and take a screenshot cropped to the target.
4. Continue about 300 ms past the last visible change. For a loop, record two full periods.

`declared.json` covers the whole page, so keep only the rows inside the target. `at` counts from page load: subtract the moment of the trigger.

Use 60 fps for motion under 300 ms and 30 fps for the rest. Run it twice: matching frames prove the recording is repeatable. If they differ, something still runs on real time (video, a worker, a network response), so treat that difference as the noise floor. Faint differences along a moving clipped edge in a few frames are normal.

| Motion starts on | Trigger | Watch for |
| --- | --- | --- |
| Load | None | Step from the first moment, not after a pause |
| Scroll into view | Scroll in fixed steps, one per frame | Same step size on both sides; note the element's `y` when it starts |
| Scroll position | The same, over the whole range | Compare by scroll position, not by time |
| Hover, leave | Move the pointer to a fixed point | Record the leave too; it often has its own timing |
| Pointer following | Move along fixed points, one per frame | Reuse the same points |
| Click, drag | Press at a fixed point | A drag released while moving carries speed |

`IntersectionObserver` and layout still run on real frames, so let the browser paint once (await one screenshot) after each scroll step.

**When a page breaks under the replaced clock** (blank, stuck loader), load it normally first, or record in real time and mark the numbers as within one frame.

## B. By hand in DevTools

1. Open the Animations panel, trigger the motion and read delay, duration and easing for each element. The panel also replays at 10%.
2. For values in one go, trigger the motion and immediately run in the console:

```js
document.getAnimations().map(a => ({ el: a.effect.target, ...a.effect.getTiming(), frames: a.effect.getKeyframes() }))
```

3. For JavaScript motion, use a screen recording and route C.

## C. Video, GIF and screen recordings

```bash
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,avg_frame_rate,duration -of default=nw=1 ref.mp4
ffmpeg -ss 12 -t 3.5 -i ref.mp4 -vf "crop=1280:720:320:180,fps=30" -start_number 0 ref/frames/%04d.png
```

- Extract at 2 fps first to find the time range and crop, then the real range at the source's own frame rate. A higher rate only repeats frames.
- Crop out browser chrome, the cursor and recorder overlays.
- Convert distances: `css px = video px x (page width / crop width)`.
- GIF delays are coarse and often slowed on export. Treat GIF timing as within one frame at best.
- If a link cannot be downloaded, ask the developer for the file. Do not work around a site's restrictions.

## Contact sheets

```bash
ffmpeg -framerate 30 -i ref/frames/%04d.png -vf "scale=320:-1,tile=5x6:padding=4" ref/sheet-%02d.png
```

Frames read left to right, top to bottom. Frame `n` is at `n / fps` seconds. Open every sheet, and open single frames at full size around each start and stop.

## Recording the copy

Reuse the reference recording with only the address and output folder changed. If the reference was a video, size the viewport so that the cropped element has the same pixel size as in the reference frames.
