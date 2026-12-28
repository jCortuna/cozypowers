# Report format

Use these sections in this order. Leave none out; write "None" where a section is empty.

## 1. Scope and coverage

- **Target:** what was reviewed, with paths, address or recording and time range.
- **Platform and library:** for example "Web, React with Motion (LazyMotion)".
- **Inputs:** which routes from `evidence.md` were used (source, stepped recording, DevTools, frames, device).
- **Motions reviewed:** one line each, with its trigger and frequency tier.
- **Project motion tokens:** where they live, or "None found".
- **Not reviewed:** anything in scope you couldn't inspect, and why.

## 2. Scorecard

| # | Criterion | Score | Evidence in one line |
| --- | --- | --- | --- |
| 1 | Purpose | 4 | Dropdown and toast only; no motion on shortcuts |
| 2 | Timing | 2 | Dropdown exit 420 ms, longer than its 220 ms entrance |
| ... | | | |
| 9 | Reduced motion | Not verified | Couldn't emulate the setting on the device |

Scores are whole numbers from 1 to 5, or **Not verified** or **Not applicable**.

## 3. Findings

Ranked HIGH, then MEDIUM, then LOW, and by reach within each. One root cause is one row, listing every location.

| Severity | Criterion | Where | Before | After | Why |
| --- | --- | --- | --- | --- | --- |
| HIGH | 9 | `src/Menu.css:41`; frames 0-18 of `menu/reduced` | `transform: translateY(-8px)` runs with reduce motion on | Inside `@media (prefers-reduced-motion: reduce)`, keep the opacity fade and drop the transform | Movement must stop when the user asks (`better-accessibility`) |
| MEDIUM | 2 | `src/Menu.css:12`; `menu/track.json` | `transition: transform 420ms` on close | `transform 160ms var(--ease-out)` | Exits faster than entrances (`design-engineering`, "How long?") |

The **After** column is the cheapest fix that works: delete, use the platform, reuse a token, correct the value, then add.

## 4. Verification

The commands, interactions and settings used, each with its result: for example "Playwright 1.x, Chromium, 1280x800, stepped at 60 fps; clicked `#menu-button`; 24 frames". Anything you couldn't run is listed as **Not verified**, never as a finding.

## 5. Verdict

One of **Ship**, **Polish first** or **Rework**, with the rule from `SKILL.md` that decided it, in one sentence. For example: "Rework: one HIGH finding (reduced motion ignored in the menu)."
