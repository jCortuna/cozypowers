# Changelog

All notable changes to cozypowers are documented here.

## [Unreleased]

### Added
- `cozymedia` companion plugin (v1.0.0) in the same marketplace: `create-image`
  (Z-Image Turbo), `copy-pose` (Qwen-Image-Edit-2511 with AnyPose) and `create-video`
  (MiniMax H3 in ComfyUI), run on the user's own Google Colab GPU. **The first plugin
  here with executable code**: six Python scripts, run only when a skill is used, with
  no hooks and no telemetry. The zero-executable-code rule now names this one
  exception; cozypowers, cozydesign and cozyfounder are unchanged. MiniMax H3's licence
  excludes the US, UK, EU and South Korea.
- `motion-review` skill in `cozydesign` (v1.3.0): judges existing UI motion - code,
  a diff, a live page or a screen recording - on ten criteria scored 1 to 5 (purpose,
  timing, easing, sequence, spatial continuity, interruption, craft, performance,
  reduced motion, consistency), with evidence for every finding, cheapest-fix
  proposals and a Ship, Polish first or Rework verdict. Reuses `match-motion`'s
  stepped recording for live pages. Pointers added from `animate`,
  `design-engineering`, `micro-interactions`, `better-interface` and
  `interface-review`.
- `match-motion` skill in `cozydesign` (v1.2.0): copy an animation from a website,
  video or GIF and prove the match - record on a stepped clock, write a motion spec,
  build, record the copy the same way, compare, and repeat. Includes an easing table,
  spring formulas, pass marks and a symptom-to-fix table. Adapted from Reanimate (MIT)
  without its scripts; WebGL scenes are not covered.
- `html-film` skill in `cozydesign` (v1.2.0): short videos built as an HTML page and
  rendered to MP4 frame by frame, with a `film.seek(t)` contract, film motion values,
  transitions, a shot plan and a review pass. Adapted from HyperFrames (Apache 2.0)
  without its command line, catalog or usage reporting. Both skills need a scriptable
  browser and `ffmpeg` on the developer's machine; the plugin still ships no
  executable files. Pointers added from `animate`, `micro-interactions` and
  `video-to-superprompt`.
- `micro-interactions` skill in `cozydesign` (v1.1.0): 52 named micro-interactions
  (number roll, like button, success check, error shake, toast, shared element,
  page transition, swipe deck, pull to refresh and more), each with values plus
  web (CSS, WAAPI, View Transitions), Jetpack Compose and SwiftUI recipes,
  reduced-motion behaviour and a "never" line. Includes a frequency gate, a
  native-first table, shared tokens with a spring conversion between SwiftUI and
  Compose, and haptics per platform. Original to cozydesign; builds on `animate`.
  `cozydesign` is now also packaged as an Antigravity plugin (`plugin.json`).
  Pointers added from `animate`, `better-ui` and `better-accessibility`.
- `cozyfounder` companion plugin (v1.0.0) in the same marketplace: 11
  markdown-only skills that test a business before launch - `cozy-founder-board`,
  `-competitors`, `-consumer`, `-pricing`, `-offer`, `-cfo`, `-marketing`,
  `-brand`, `-ops`, `-launch`, `-plan`. Clean-room recreation of
  Jakeschincariol/founder-skill (MIT). Its four Python tools are replaced by
  written procedures (`formulas.md` with a worked example, `van-westendorp.md`,
  `dealing.md`, `brief-template.md`, verdict rules). Hardened: buyer and board
  sub-agents get no tools, the pitch is sanitised and fenced as data, fetched
  web pages are never treated as instructions, the panel defaults to 20 buyers.
  Also packaged as an Antigravity plugin. See `cozyfounder/CREDITS.md`.
- `ponytail` skill and `/ponytail` command — write the least code that correctly
  does the job: read the touched code, then climb a seven-rung ladder (needed? →
  codebase → stdlib → native → installed dependency → one line → minimum), never
  cutting validation, data-loss handling, security or accessibility. Lite / full /
  ultra levels; deliberate shortcuts marked with `ponytail:` comments. Clean-room,
  markdown-only rewrite of the idea behind DietrichGebert/ponytail, without its
  SessionStart hook. See `skills/ponytail/NOTICE.md`.
- `unlazy` skill and `/unlazy` command — write a `GATES.md` ledger of runnable
  checks before building, work each leaf in four passes (optionally split as a
  `tree N` depth tree), and only report done when every gate has real evidence.
  Clean-room, markdown-only rewrite of the community unlazy skill (MIT); its
  Node scripts and Stop hook are replaced by the agent's own tools and the
  `shipping` gate. See `skills/unlazy/NOTICE.md`.
- `validating-claims` skill and `/validate-claim` command — score a claim's
  correctness and completeness (0-100 each, with a verdict) against one named
  source using only that source. Judging runs in a fresh sub-agent that sees
  nothing but the claim, the source, and `procedure.md`; every label must carry
  a verbatim quote and location.
- `cozydesign` companion plugin (v1.0.0) in the same marketplace: 15 markdown-only design-engineering skills - `design-engineering`, `animate`, `web-design-engineer`, `landing-page-design`, `video-to-superprompt`, `awwwards-quality-sites`, the `better-*` review family, `interface-review`, and `tastemaker`. Clean-room recreations of community design skills; see `cozydesign/CREDITS.md`.
- Marketplace description in `marketplace.json`.
- `designing-interfaces` skill and `/design` command — UI/UX design intelligence
  backed by a local 2,374-row corpus (192 colour palettes, 192 product profiles,
  192 reasoning rules, 119 UX guidelines, 105 icons, 88 styles, 74 font pairings,
  44 React performance rules, 34 landing patterns, 32 app-interface rules, 25
  chart types, 17 motion presets, 22 technology stacks). Ported from
  [UI/UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)
  (MIT © 2024 Next Level Builder) with its Python search engine replaced by a
  documented Grep procedure, preserving the plugin's zero-executable-code rule.

### Changed
- `executing-plans` climbs the ponytail ladder before each implementation step.
- `shipping` lists every `ponytail:` shortcut comment on the branch before landing.
- `shipping` refuses to land work while a `GATES.md` ledger has an open gate.
- `writing-plans` suggests pairing large or risky plans with an unlazy ledger.
- `shipping` now runs the interface pre-delivery checklist when a change is
  player- or user-visible.
- README's audit instructions updated: the plugin now contains CSV data files, so
  the file-type check and the note about URLs in the corpus were corrected.

## [1.1.0] - 2026-08-23

### Added
- `shaping-specs` skill and `/spec` command — turn a feature idea into a reviewed spec folder (plan, shape, standards, references) before planning starts.
- `writing-plans` now checks for project-level `standards/`, `product/`, and `specs/` context before drafting a plan.

## [1.0.0]

### Added
- Initial release: `brainstorming`, `writing-plans`, `executing-plans`, `test-driven-development`, `systematic-debugging`, and `shipping` skills, with `/brainstorm`, `/plan`, `/execute`, `/debug`, and `/ship` commands.
