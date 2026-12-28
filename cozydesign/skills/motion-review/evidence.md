# Gathering evidence

Keep the work in `.motion-review/<name>/` in the project, ignored by git unless the developer wants the evidence kept. Anything written there is temporary and not part of the delivered change.

```text
.motion-review/<name>/
  notes.md          scope, recon, scores in progress
  <motion>/         one folder per motion reviewed
    frames/0000.png ...  declared.json  track.json  sheet.png
    reduced/        the same, with reduced motion on
```

## Pick the route

| Input | Route | Evidence it gives |
| --- | --- | --- |
| Code or a diff only | A: read the source | `path:line` and declared values; no runtime proof |
| Live page, scriptable browser | B: stepped recording | Exact timings, frames, the real curve |
| Live page, no scriptable browser | C: by hand in DevTools | Exact for CSS, estimated for JavaScript |
| Video, GIF, screen recording | D: frames | Within one frame |
| Jetpack Compose or SwiftUI | A, then E | Declared values; frames from a device recording |

Prefer B whenever the page can run. Code alone can't prove stagger, interruption or flicker; mark those **Not verified** if A is all you have.

## A. Read the source

List every motion in scope with its trigger, properties, duration, delay, curve or spring and reduced-motion branch, each with `path:line`. Search for:

- CSS: `transition`, `animation`, `@keyframes`, `@starting-style`, `prefers-reduced-motion`, `will-change`.
- JavaScript: `.animate(`, `motion.`, `animate(`, `useSpring`, `useReducedMotion`, `LazyMotion`, `startViewTransition`, `requestAnimationFrame`.
- Compose: `animate*AsState`, `AnimatedVisibility`, `updateTransition`, `tween`, `spring`, `Animatable`.
- SwiftUI: `withAnimation`, `.animation(`, `.transition(`, `matchedGeometryEffect`, `accessibilityReduceMotion`.

Note values that don't come from a token; criterion 10 needs them.

## B. Stepped recording

Use `match-motion`'s recording exactly as written: [../match-motion/capture.md](../match-motion/capture.md), route A. It replaces the page clock, steps one frame at a time, and writes `frames/`, `declared.json` and `track.json`. Don't write a second recorder.

For a review, record each motion in scope three ways:

1. **As designed:** trigger once and record until everything settles.
2. **Interrupted:** trigger, then trigger the reverse at about 40% of the duration (criterion 6).
3. **Reduced:** emulate `prefers-reduced-motion: reduce` and record again (criterion 9).

Then make a contact sheet as `capture.md` describes, and read the tracks for criteria 2 to 5 and 7.

Smoothness is the one thing a stepped clock hides. For criterion 8, also play the motion once in real time with the browser's performance tools and record dropped frames, naming the machine.

## C. By hand in DevTools

Open the Animations panel, slow playback to 10% or 25%, and scrub. Read declared durations, delays and curves from the panel. For JavaScript motion, note that times are estimates. Screenshot the frames you cite and give each a time.

## D. Video, GIF or screen recording

Extract frames with `ffmpeg` at the source frame rate, as `capture.md` route C describes, and cite findings by frame number and timestamp. Note the frame rate: a one-frame flicker at 30 fps is 33 ms.

## E. Android and iOS

Record the screen on a device or emulator (Android: `adb shell screenrecord`; iOS: the simulator's recording or Control Center), then follow D. On Android, set Animator duration scale to 5x in developer options to slow motion for frame reading; say in the report that you did. For reduced motion, turn on Remove animations (Android) or Reduce Motion (iOS) and record again.

## What counts as evidence

- A code finding: `path:line` and the current value, quoted.
- A runtime finding: the motion folder, frame numbers or timestamps, and the measured number (for example "ends at frame 22, 367 ms at 60 fps").
- A comparison: both numbers, the measured one and the rule's, with the owning skill named.

The trigger you used (click, hover, key, scroll position) is written down too, so anyone can repeat it.
