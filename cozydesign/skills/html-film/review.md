# Shot plan and review

## The shot plan

Write `film-plan.md` beside the page before building. Put a number wherever an adjective would go.

```markdown
Goal:    what the viewer should feel or do at the end, in one sentence
Output:  1920x1080, 30 fps, 20 s = 600 frames, silent
Look:    background, ink and one accent (hex, and where the accent may appear);
         display and body faces with weight and size; the material (paper, product screens, photographs)
Motion:  curves for arriving, moving and leaving; stagger; main transition kinds
Shots:
| # | time | main move | what the viewer reads, and for how long | leads into the next by |
| 1 | 0-3.2 s | the search box types itself | "Find any order" 1.4 s | zoom through the button |
Avoid:   what this film must not become, plus any habit from film-motion.md that is tempting here
```

### Turning words into numbers

| Word | Becomes, for example |
| --- | --- |
| Premium | One material with real detail, a single soft shadow, damping ratio 0.85, long landings |
| Modern | A strict grid, a display face at 9% of the height with -2% tracking, one long camera push |
| Clean | 12 columns, 96px margins, the accent on one word per shot |
| Dynamic | Cuts on the beat, a new layout every bar, one large move per shot |
| Playful | Damping ratio 0.5 on position and scale, stretched poses |

### Story shape for 20 to 40 seconds

| Beat | Share | Job |
| --- | --- | --- |
| Hook | 8% | The need, or the thing already working. The first frame is the thumbnail: never blank, never only a logo |
| Tension | 12% | The old way failing, shown rather than told |
| Reveal | 8% | Name it |
| Proof | 40% | One real task in the real product, a verb per shot |
| Payoff | 20% | The result arrives: the biggest moment, once |
| Close | 12% | The one thing to remember, the name, the next step. Hold 2-3 s |

Follow one person doing one real task, and carry one real piece of data from hook to payoff. An explainer follows one worked example instead. Avoid "Introducing" as the first line, and words such as "seamless", "unlock" and "supercharge".

## The review

You know what is supposed to happen; the viewer does not. Look as a stranger would.

### 1. Take the pictures

- One frame just after each scene starts, one at its middle, and its last frame.
- A strip across every cut: five frames from 0.2 s before to 0.2 s after.
- The middle frames scaled to 360px wide, as on a phone.

From the rendered frames, at 30 fps for a cut at 4.0 s (frame 120):

```bash
ffmpeg -start_number 114 -framerate 30 -i frames/%05d.png -vf "select='not(mod(n,3))',scale=480:-1,tile=5x1:padding=6" -frames:v 1 -fps_mode vfr cut-120.png
```

### 2. Ask one question at a time

| Question | It catches |
| --- | --- |
| What is each object? Describe the frame in one sentence | Shapes that need explaining, screens that look fake |
| Where does the eye go? | Two focal points, subject too close to the background in tone |
| Can it be read in time? | Lines shorter than 0.5 s plus 0.3 s per word, small text on the phone sheet |
| Does each shot cause the next? | A list of features instead of a story |
| Does the cut hold? | Jumps, a blank gap, an element that pops in with no move |
| Do the pictures work with the words covered? | Text doing all the work |
| Which generated-looking habits are visible? | Anything from the list in [film-motion.md](film-motion.md) |
| Is every claim and figure real? | Invented numbers, unlabelled placeholders |

### 3. Write notes, then fix

One line each: `4.2 s, title: leaves before it can be read -> hold to 5.6 s`.

- **First:** breaks understanding. Unreadable, wrong, blank, or a claim that is not true.
- **Second:** weakens it. A dead stretch, a soft payoff, a jumping cut.
- **Third:** polish.

Fix all of the first kind and the second that are worth the time, then photograph only what changed. Do not give the film a score out of ten; a score names nothing to fix.

### 4. Check the finished file

- Size, frame rate, frame count and length match the plan.
- First, middle and last frames of the MP4 look right, and the first works as a thumbnail.
- Sound is present if expected, and starts and ends cleanly.
- No more than three flashes in any second.
