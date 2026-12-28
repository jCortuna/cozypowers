# cozydesign

*Interfaces, but cozy.* Design-engineering skills for Claude Code, so generated UI stops looking generated. A companion plugin to [cozypowers](../README.md), living in the same marketplace and built to the same rules:

- **Zero executable code.** No hooks, no scripts, no starter JS. Markdown plus two small manifests (Claude Code and Antigravity).
- **Zero network calls from the plugin.** Skills may *ask* the agent to look things up or fetch assets during your session, always with your approval.
- **Auditable.** Every "run the scanner" step from the originals became a written procedure the agent follows by hand.

These are clean-room recreations of community design skills. See [CREDITS.md](CREDITS.md) for the original authors and licenses.

## What's inside

| Skill | Use it for | From |
| --- | --- | --- |
| `design-engineering` | Motion decisions, easing and timing, component feel, gestures; UI reviews as Before/After/Why tables | Emil Kowalski |
| `animate` | Building one animation correctly, gate first, with ready recipes | Emil Kowalski |
| `micro-interactions` | 52 named micro-interactions (number roll, like button, success check, shared element, swipe deck...) with web, Jetpack Compose and SwiftUI recipes, reduced motion and haptics | Original to cozydesign |
| `match-motion` | Copying an animation from a website, video or GIF, then measuring the copy until timing, easing and order match | Niaz Morshed (Reanimate) |
| `html-film` | Short videos made as an HTML page and rendered to MP4 frame by frame: launch clips, explainers, title cards | HeyGen (HyperFrames) |
| `motion-review` | Judging existing UI motion (code, a diff, a live page or a recording) on ten scored criteria, with evidence for every finding and a Ship, Polish first or Rework verdict | Original to cozydesign |
| `web-design-engineer` | Checkpointed visual builds (design read, declared system, v0, critique), 25 style recipes, redesign protocol | ConardLi (Garden) |
| `landing-page-design` | Conversion structure and copy plus a strict visual system for landing pages | Elaya |
| `video-to-superprompt` | Turning a reference video into a build-ready recreation prompt | Meng To |
| `awwwards-quality-sites` | Art-directed, motion-led marketing sites with honest assets | Meng To |
| `better-accessibility` | Semantics, focus, keyboard, forms, announcements, reduced motion, zoom | Jakub Krehel |
| `better-layout` | Grouping, alignment, ordering, spacing, breakpoints, RTL, clipping | Jakub Krehel |
| `better-writing` | Interface copy: buttons, errors, empty states, settings | Jakub Krehel |
| `better-typography` | Type scale, wrapping, numerals, truncation, fonts, bidi | Jakub Krehel |
| `better-colors` | Color systems, tokens, measured contrast, dark mode, gamut | Jakub Krehel |
| `better-ui` | Polish details with exact values: radii, shadows, icons, press, exits | Jakub Krehel |
| `better-interface` | One consolidated review across all six `better-*` domains | Jakub Krehel |
| `interface-review` | Reviewing a branch, PR, or uncommitted change (invoke it yourself: `/interface-review`) | Jakub Krehel |
| `tastemaker` | Taste-grounded builds with a per-project style lock and personal profile; `study`, `audit`, `comps` verbs | codeswithroh |

## Installation

### From the marketplace

```bash
claude plugin marketplace add jCortuna/cozypowers
```

```bash
claude plugin install cozydesign@cozypowers
```

### Skills-directory (offline)

Copy just this folder into your personal skills directory:

```bash
cp -r cozydesign ~/.claude/skills/cozydesign
```

### Antigravity

This folder is also an Antigravity plugin (`plugin.json` at the root, skills in `skills/`). Copy the `cozydesign/` folder to `.agents/plugins/cozydesign/` in a workspace, or to `~/.gemini/config/plugins/` for every workspace. To use one skill without the plugin wrapper, copy its folder, for example `skills/micro-interactions`, into the workspace's `.agents/skills/` or into `~/.gemini/config/skills/`.

## What three skills need

`match-motion` and `html-film` ship as Markdown like the rest, but the work they describe needs tools on your machine: a browser the agent can script (such as Playwright) and `ffmpeg`. `motion-review` needs the same tools only to record live pages or videos; reviewing code alone needs none. The agent writes short temporary scripts in your project while it works and asks before installing anything. The code samples in both skills are text for the agent to read and adapt; nothing in this plugin runs them.

## Notes on overlap

Several sources hold opinions that differ slightly. The skill you invoke wins:

- **Press scale:** `design-engineering` and `animate` use `scale(0.97)`; `better-ui` uses exactly `0.96`.
- **Landing-page house style:** `landing-page-design` has strict font, gradient, and hero rules. If you've chosen a `web-design-engineer` style recipe or a `tastemaker` style lock, that governs look, while the landing-page structure, copy, spacing discipline, and ship checklist still apply.
- **Film and interface motion:** `html-film` uses longer moves and ease-in exits on purpose. Those values are for video only; `animate` governs anything a person clicks.
- **Reviews:** `web-design-engineer` scores designs on five dimensions; `better-interface` runs an evidence-based, file-and-line review; `motion-review` scores motion alone, in depth; `tastemaker audit` hunts for AI-generated tells. Pick the lens you need.

## Memory files tastemaker writes

`tastemaker` keeps plain files: `.tastemaker/` in your project (style lock, decision log, build log) and `~/.tastemaker/` in your home directory (profile and cross-project history). Delete them any time to reset. Add `.tastemaker/` to `.gitignore` if you don't want it committed.
