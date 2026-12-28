# The motion spec

The spec turns "I watched it" into rows that can be checked. Write it before the code. Each row becomes a check in [verify.md](verify.md).

## Template

```markdown
# <name>
Target:      <address + element | file + time range>    Viewport: 1440x900    Fps: 60
Destination: <files> (<library in use>)
Level:       moves the same | looks the same
Trigger:     load | in view at 25% | hover | click | scroll 0-600px | loops every N ms

## At rest
| element | reference selector -> copy selector | x, y, w, h | clipping, layer, transform origin |

## Timeline (0 = trigger)
| # | element | property | from -> to | start ms | duration ms | easing | stagger, repeat | source |
| 1 | title | opacity | 0 -> 1 | 200 | 700 | cubic-bezier(.16,1,.3,1) | - | declared |
| 2 | cards | translateY | 32px -> 0 | 320 | 600 | ease-out-quint | +80 ms each | track |

Last visible change: <ms>
Stays still: <elements that do not move>
Reduced motion: <what the copy does instead>
Additions: <anything not in the reference>
```

## Where each number comes from

Use the first source that has it, and name it in the row.

1. **`declared.json`**: real delays, durations, easings and keyframes. Copy them. For CSS animations the curve is on the keyframes, while the top-level `easing` usually reads `linear`; for transitions it is the top-level `easing`.
2. **`track.json`**: position, size, opacity, scale and rotation per frame, for motion driven by JavaScript.
3. **Frames**: start is the first frame that changes; duration runs from the last still frame to the first settled frame.

A visible duration is shorter than the declared one, because strong ease-outs spend their last third moving less than a pixel. When only frames exist, fit the curve below and expect the true duration to be 10 to 50% longer.

## Naming the easing

Turn the track into progress, `p = (value - start) / (end - start)`, and read it at four moments of the duration:

| Easing | 10% | 25% | 50% | 75% |
| --- | --- | --- | --- | --- |
| linear | 10 | 25 | 50 | 75 |
| `ease` | 9 | 41 | 80 | 96 |
| `ease-in` | 2 | 9 | 32 | 62 |
| `ease-out` | 16 | 38 | 68 | 91 |
| `ease-in-out` | 2 | 13 | 50 | 87 |
| `(0.4, 0, 0.2, 1)` Material standard | 3 | 24 | 78 | 96 |
| `(0.33, 1, 0.68, 1)` ease-out-cubic | 27 | 58 | 87 | 98 |
| `(0.25, 1, 0.5, 1)` ease-out-quart | 35 | 69 | 93 | 99 |
| `(0.22, 1, 0.36, 1)` ease-out-quint | 40 | 76 | 96 | 100 |
| `(0.16, 1, 0.3, 1)` ease-out-expo | 49 | 83 | 97 | 100 |
| `(0.32, 0.72, 0, 1)` drawer | 27 | 78 | 95 | 99 |
| `(0.65, 0, 0.35, 1)` ease-in-out-cubic | 1 | 7 | 50 | 93 |
| `(0.77, 0, 0.175, 1)` strong in-out | 1 | 5 | 60 | 96 |
| `(0.34, 1.56, 0.64, 1)` ease-out-back | 40 | 82 | 109 | 106 |

Because the duration is itself a guess, try each candidate curve at 1.0, 1.2 and 1.5 times the visible duration and keep the pair with the smallest average error. If two are within a point of each other, take the one the project already uses.

## Springs

Going past the target and returning means a spring or a back curve. A back curve passes once; a spring may pass again on the other side.

Measure the **overshoot** (furthest point past the target, as a share of the distance) and the **peak time** `tp` (seconds from the start to that point). Then, for mass 1:

```text
damping ratio  z  = -ln(overshoot) / sqrt(pi^2 + ln(overshoot)^2)
frequency      w  = pi / (tp x sqrt(1 - z^2))
stiffness         = w^2
damping           = 2 x z x w
```

| Overshoot | Damping ratio | Bounce (SwiftUI, Motion) |
| --- | --- | --- |
| 2% | 0.78 | 0.22 |
| 5% | 0.69 | 0.31 |
| 10% | 0.59 | 0.41 |
| 15% | 0.52 | 0.48 |
| 20% | 0.46 | 0.54 |

Bounce is `1 - z`, and the matching duration is `2 x pi / w`. These hold for a spring that starts at rest; a fling adds speed and overshoots more. In plain CSS, sample the spring into `linear()`.

## Patterns worth recognising

| Pattern | What gives it away | Usual values |
| --- | --- | --- |
| Rise and fade | Siblings rise 16-48px, each a little later | 500-800 ms, ease-out-quint or expo, 60-150 ms apart |
| Text reveal | Words or lines appear from behind an edge | 600-1000 ms, 20-50 ms per piece, clipped wrapper |
| Wipe | Uncovers along an edge without fading | 800-1200 ms, ease-in-out, `clip-path` |
| Scale in | Grows from 0.9-0.96 with a fade | 150-250 ms, ease-out, origin at the trigger |
| Hover lift | Moves up 2-8px, shadow deepens | 150-300 ms |
| Marquee | Steady slide of a repeated row | Linear; measure the period |
| Scroll-linked | Stops the moment scrolling stops | Two points: scroll position to value |
| Pointer lag | A value chases the pointer | Share of the gap closed per frame |
| Page transition | Old view leaves, new one enters, often one shared element | 300-600 ms, exit shorter |

For pointer lag, make the measured share `k` independent of frame rate: `x += (target - x) * (1 - (1 - k) ** (dt / 16.67))`.

## Easy to miss

- A backdrop fading, a shadow growing, letter spacing tightening, a blur clearing.
- `transform-origin`, and `overflow: hidden` on a parent.
- Transform order: `translate() scale()` differs from `scale() translate()`.
- The exit. Record closing as well as opening.
- An animation that starts from the middle when interrupted. Trigger it twice quickly.
