# Rubric

Ten criteria, each scored 1 to 5. The anchors describe a 1, a 3 and a 5; a 2 or a 4 sits between. Values come from the owning skill named on each criterion. When the project's own tokens differ from those values and are applied consistently, judge against the project's tokens.

Score what you saw. A criterion you couldn't inspect is **Not verified**; one that doesn't apply (no gestures, no list) is **Not applicable**. Neither counts towards the verdict.

## 1. Purpose

Should this move at all, and does the motion explain something? Owner: `design-engineering`, "Should it animate at all?" and "What is it for?".

| Score | Looks like |
| --- | --- |
| 1 | Motion on a keyboard action or something seen hundreds of times a day; decoration with no job |
| 3 | Every motion has a job, but a frequent action carries more motion than its frequency allows |
| 5 | Each motion names its job (feedback, spatial consistency, state, explanation, preventing a jump) and its size matches how often it is seen |

**Tells:** command palette or menu that animates on a shortcut; hover lift on every row of a long table; confetti on a routine save.

## 2. Timing

Durations fit the size of the move and how often it happens. Owner: `design-engineering`, "How long?"; `micro-interactions` tokens for Compose and SwiftUI.

| Score | Looks like |
| --- | --- |
| 1 | Routine UI over 400 ms, or press feedback over 250 ms; exits as slow as or slower than entrances |
| 3 | Mostly in range, with one or two slow outliers |
| 5 | Press 100-160 ms, popovers and dropdowns 125-250 ms, modals and drawers 200-500 ms; exits faster than entrances; small moves faster than large ones |

**Measure:** start and end of change from the track (more than 1% of the distance), not the declared duration alone; a delay counts as part of what the user waits through.

## 3. Easing and physics

The right curve or spring for the kind of move. Owner: `design-engineering`, "Which easing?" and "Springs"; `animate` step 5.

| Score | Looks like |
| --- | --- |
| 1 | `ease-in` on entrances or UI responses; `linear` on spatial moves; springs that bounce on routine UI |
| 3 | Correct families but the soft built-in curves throughout, or one wrong family |
| 5 | Strong `ease-out` for enter and exit, `ease-in-out` for on-screen moves, springs for gestures and interruptible motion with bounce 0.1-0.3 or none |

**Measure:** compare the tracked curve with the declared one; an element that reaches half its distance after half its duration is not ease-out, whatever the code says.

## 4. Sequence and stagger

What leads, what follows, and how a group arrives. Owner: `design-engineering`, "Stagger group entrances".

| Score | Looks like |
| --- | --- |
| 1 | A group appears all at once, or a stagger so long the last item arrives after the user has moved on; content and container fight for attention |
| 3 | Order is right but the stagger is uneven or too long for the group size |
| 5 | Container leads, content follows; 30-80 ms per item, capped so the whole group lands quickly; interaction is never blocked while it plays |

## 5. Spatial continuity

Things come from where they were and leave the way they came. Owner: `design-engineering`, "Component rules".

| Score | Looks like |
| --- | --- |
| 1 | Popovers grow from the centre instead of the trigger; an element that moved between screens appears as two objects; entrances from `scale(0)` |
| 3 | Origins mostly right; one shared element crossfades instead of moving |
| 5 | Popovers grow from their trigger (modals stay centred); shared elements stay one object across views; exits mirror entrances |

## 6. Interruption and responsiveness

The motion can be reversed mid-flight, and input never waits on it. Owner: `animate` step 6; `design-engineering`, "Transitions over keyframes".

| Score | Looks like |
| --- | --- |
| 1 | Clicks ignored until an animation finishes; a toggle pressed twice restarts from zero and jumps |
| 3 | Interruptible, but retargeting snaps or loses velocity on a gesture |
| 5 | Transitions or springs retarget from the current value; gestures keep their velocity; nothing blocks input |

**Measure:** trigger the motion, then trigger its reverse at about 40% of the way through. Record both.

## 7. Craft details

The small faults that make motion feel cheap. Owner: `design-engineering`, "Component rules" and "Debugging feel"; `better-ui`.

| Score | Looks like |
| --- | --- |
| 1 | Flicker or a flash of the end state before the start; layout jumps as an element enters; two overlapping states read as two objects |
| 3 | One visible fault, such as a short double image in a crossfade |
| 5 | Clean frames throughout: no flash, no jump, no stray overshoot; blur under 20 px and only where it hides a crossfade |

**Measure:** step through the frames; a fault that lasts one frame still counts if it is visible at normal speed.

## 8. Performance

Smooth on the devices it targets. Owner: `design-engineering`, "Performance".

| Score | Looks like |
| --- | --- |
| 1 | Width, height, top, left or margin animated every frame; visible dropped frames |
| 3 | Transform and opacity mostly, with one layout-driving property or one main-thread animation that stutters under load |
| 5 | Transform, opacity and clip-path only; CSS or WAAPI for set motion, JavaScript only where it must react; no dropped frames in a real-time check |

**Measure:** the stepped recording proves timing, not smoothness. For smoothness, run once in real time with the browser's performance panel or frame counter, and say on what machine.

## 9. Reduced motion and accessibility

Motion respects the user's setting and never harms. Owner: `better-accessibility`.

| Score | Looks like |
| --- | --- |
| 1 | Movement unchanged with reduce motion on; flashing more than three times a second (WCAG 2.3.1); meaning carried by motion alone |
| 3 | A reduced path exists but removes everything, including fades that help understanding, or misses one component |
| 5 | Reduce motion swaps movement for gentle fades or instant changes; hover motion gated to fine pointers; focus stays where the user expects |

**Measure:** run the motion again with `prefers-reduced-motion: reduce` emulated (Playwright `page.emulateMedia({ reducedMotion: 'reduce' })`), or the platform setting on Android and iOS.

## 10. Consistency

Uses the project's motion values rather than one-off numbers. Owner: the project's own tokens; `micro-interactions` tokens where the project has none.

| Score | Looks like |
| --- | --- |
| 1 | Every component has its own duration and curve; no tokens exist or none are used |
| 3 | Tokens exist and are mostly used, with a few hard-coded values |
| 5 | Every motion value comes from a token or one documented scale; the same kind of move behaves the same everywhere |
