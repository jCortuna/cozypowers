# Motion for film

A viewer sees a film once, at full speed, with no control over it. So its motion is slower, larger and fuller than interface motion, and the under-300 ms rule in `animate` does not apply here. A reference or brand rule the developer gave wins over any value below.

## Easing by role

| Role | Curve | Duration |
| --- | --- | --- |
| Arriving | `cubic-bezier(0.16, 1, 0.3, 1)`, a long soft landing | 0.5-0.9 s |
| Moving across, camera, colour change | `cubic-bezier(0.65, 0, 0.35, 1)` | 0.4-1.2 s |
| Leaving, or zooming through something | `cubic-bezier(0.32, 0, 0.67, 0)`, gathering speed | 0.15-0.4 s |
| Rotation, progress, steady travel | `linear` | As needed |

Ease-in is right here, unlike in interfaces, because the cut arrives at its fastest moment. One curve and one duration on everything is what makes a film feel machine-made.

**Springs:** a damping ratio of 1 does not bounce, 0.7-0.85 feels refined, 0.4-0.6 playful. Position and size may bounce; opacity and colour never do. As a formula of `t`, starting at rest with frequency `w` and damping ratio `z` below 1:

```js
const spring = (t, w = 14, z = 0.8) => {
  if (t <= 0) return 0;
  const d = w * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w * t) * (Math.cos(d * t) + (z * w / d) * Math.sin(d * t));
};
```

## Rhythm

- **Overlap:** start the next element when the last is 30-50% done. Strictly one after another looks mechanical; all at once looks cheap.
- **Stagger:** words 60-120 ms apart, list items 40-80 ms, letters one frame.
- **Exits** take about half as long as entrances, as one smooth move.
- **One main move per shot.** Supporting moves travel 50-70% as far and start 100-200 ms later. Everything else is still.
- **Contrast speeds.** Quick cuts beside a long hold. Pause 0.3-0.75 s before the payoff, then play the payoff at normal speed.
- **Something new every 2-4 seconds.** Shots average 2-3 s; a product demo may hold one view for 7-10 s while the interface works.
- **On music:** frames per beat = `fps x 60 / bpm`. Work out each beat from its number, then round. Adding a rounded beat repeatedly drifts.

## Text

- **Time to read:** 0.5 s plus 0.3 s per word, counted from when it is fully visible. The last line holds at least 2 s.
- **Size:** titles 4-9% of the frame height; hero words fill 60-90% of the width; nothing meant to be read is under 28px at 1080p.
- **Amount:** one line at a time, up to about 6 words, 10 for an explainer. Too many words? Cut words, never the size.
- **Once landed, a title does not move** until it leaves. No drifting, breathing or slow scaling.
- **Vary the entrance:** a blur clearing word by word; ink darkening from grey; a line uncovered by an edge; one word rolling through options. Not a fade-and-rise every time.
- **Joined scripts** such as Arabic, Persian and Urdu are animated by word or line, never by letter.
- **Safe area:** key text inside the middle 80% of the frame. On vertical video keep the bottom 20% and right edge clear for app controls.

## Transitions with a cause

Something on screen should cause each change. Use 3 to 5 kinds in one film, and cut at the fastest frame of a move, with direction and speed matching on both sides.

| Transition | How it is built |
| --- | --- |
| Zoom through | Move toward a button for 0.6 s, then scale it past the frame in 0.35 s with a strong ease-in; its colour becomes the next background |
| Object becomes the world | A card grows past the frame in 0.65 s, ease-in-out, corners flattening; new content appears while it still grows |
| Morph | One container widens into the next in 0.2-0.4 s with its contents crossfading |
| Carry across | The result shrinks to about 60% and lands inside the next scene as that scene builds around it |
| Colour flood | The main object stays while the background changes in 0.4 s |
| Whip | A fast smear of 0.13-0.3 s; the new element lands blurred and sharpens in 0.13 s |
| Circle from the click | `clip-path: circle()` opens from the clicked point in 0.15-0.3 s |
| Dip cut | The old frame darkens about 40% for 3 frames, then a hard cut |
| Blur swap | Old text blurs out in 0.13-0.2 s and new text clears in 0.13 s on an unchanged background |

Hard cuts suit changes inside one scene. Avoid crossfading between two unrelated scenes.

**Blur on fast moves:** 6-12px on text-sized elements and 15-20px on full-frame moves, peaking at the fastest frame and gone at rest. CSS `blur()` spreads in every direction; for a sideways smear use an SVG `feGaussianBlur` with `stdDeviation="16 0"`.

**Flashing:** never more than three flashes in any second. It can trigger seizures.

## Habits that look generated

- Everything fades in and slides up.
- Titles that keep sliding or growing after they land; floating or pulsing loops standing in for motion.
- Bounce on interface elements; a ring on every click.
- Every scene entering the same way.
- A dark empty background with small glowing things in the middle.
- Purple-blue gradients, glass cards, drifting particles.
- Three cards in a row, or bullet points read out one by one.
- A small logo parked in a corner throughout.

Each is allowed when the brand itself uses it, and then only as the brand does.

## When the developer says

| They say | Change |
| --- | --- |
| "Too fast" | Slow the moves to about 0.7x and lengthen the holds; leave the rest |
| "Too slow" | Shorten holds first, then overlaps, then moves. Check reading time |
| "It feels like slides" | Enter the next scene through an object already on screen |
| "Too busy" | Remove a third of the motion; keep what leads the eye |
| "It looks AI-made" | Name the habits above that are visible and replace each from the subject itself |

## Sound

Only when requested or supplied. Give each effect a visible cause, and place it on its picture or one frame after, never before. Under a voice, keep music well back. Vary repeated sounds. Use only tracks the developer has the right to use, and say in the report that levels were measured, not heard.
