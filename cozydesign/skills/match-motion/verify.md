# Comparing the copy with the reference

One round: record the copy exactly as the reference was recorded, compare the tracks, compare the frames, look at the sheet, fix one cause. Keep every round's folder so progress is visible.

## 1. Compare the tracks

For each spec row, take the same property from `ref/track.json` and `copy-N/track.json` and compute:

- **start error** and **end error**: difference between the first and last moments of change, where change means more than 1% of the distance;
- **distance error**: difference in total travel, relative to the element's size;
- **average error**: mean gap between the two curves at each frame, as a share of the distance;
- **overshoot** on both sides.

Compare `declared.json` too. When both sides declare the same delay, duration and curve, the row passes without further work.

## 2. Compare the frames

Side by side, reference on the left, every sixth frame:

```bash
ffmpeg -framerate 30 -i ref/frames/%04d.png -framerate 30 -i copy-1/frames/%04d.png \
  -lavfi "hstack,select='not(mod(n,6))',tile=1x8:padding=6" -fps_mode vfr copy-1/pair-%02d.png
```

Share of pixels that differ, per frame (both sets must be the same size). Divide each printed value by 255; `25.5` is 10%:

```bash
ffmpeg -v error -framerate 30 -i ref/frames/%04d.png -framerate 30 -i copy-1/frames/%04d.png \
  -lavfi "[0]format=gbrp[a];[1]format=gbrp[b];[a][b]blend=all_mode=difference,format=gray,lut=y='if(gt(val,25),255,0)',signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-" -f null -
```

This is weighted toward brightness, so a small shift in hue can slip past. Check colours from computed styles.

When the reference is a video and there is no track, compare the **amount of change per frame** instead. Two runs with the same shape have the same timing, even with different colours:

```bash
ffmpeg -v error -framerate 30 -i ref/frames/%04d.png \
  -vf "format=gray,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-" -f null -
```

Then open the sheets. The numbers say that something is off; the pictures say what.

## Pass marks

**Moves the same**, for every row:

| Check | Pass |
| --- | --- |
| Start, end and duration | Within 80 ms; within 40 ms when the whole motion is under 300 ms |
| Stagger | Same order, gaps within 40 ms |
| Easing | Same family, average error up to 5% of the distance |
| Distance | Within 10% relative to element size, same direction |
| Stillness | Nothing moves that is still in the reference, and the reverse |

**Looks the same** adds: up to 2% of pixels differ on average, no frame above 5%, and up to 0.5% at rest, with the same font, sizes and colours. A different font fails this at once, so settle the font question before judging pixels.

If the reference differs from itself between two recordings, that difference is the floor. Report it beside the result.

## From symptom to fix

| Symptom | Usual cause | Fix |
| --- | --- | --- |
| Same shape, shifted | Missing delay or late trigger | Adjust the delay |
| Ends early, moves mostly at the start | Curve too strong, or visible duration used as the real one | Refit the curve with a longer duration |
| Starts late, ends on time | Delay too long and duration too short | Change both together |
| Change spread evenly, spiky in the reference | Linear or in-out instead of ease-out | Change the easing family |
| Reference passes the target, copy does not | Spring copied as a plain curve | Use the spring formulas in [motion-spec.md](motion-spec.md) |
| Stagger drifts along the list | Wrong step or starting index | `delay = base + index x step` |
| Copy moves where the reference is still | Pointer left on an element, stray transition | Move the pointer away; remove `transition: all` |
| Only the last frames differ | End state not held | `animation-fill-mode: both`, or set the final state in CSS |
| Flash at the first frame | Start state applied late | Put the start state in CSS |
| Scroll motion starts early or late | Different threshold | Match the element's `y` where it begins |
| Different at rest | Crop, font or layout | Fix the recording first, then the layout |

## Before finishing

- Trigger it several times quickly. It should retarget, not restart or jump.
- Turn on reduced motion and record once more. Content must be reachable without the movement.
- Check that only `transform`, `opacity`, `clip-path` or `filter` animate, unless the spec explains why.
- Remove temporary pages and helper code from the change.

## When to stop

Stop when every row passes and the sheets agree. Also stop after five rounds, or when the rest is out of reach: a font that may not be used, a shader, an embedded widget, random content. Report the row, its last number and the reason.

## Report format

```markdown
Round 3 of 3. Level: moves the same
| element, property | start / end error | easing (reference -> copy) | average error | result |
| cards translateY | 0 / +17 ms | ease-out-quint 600 -> same | 0.8% | pass |
| badge scale | 0 / +50 ms | spring 10% -> spring 9% | 2.1% | pass |
Evidence: .match-motion/<name>/copy-3/pair-01.png
Remaining: none
```
