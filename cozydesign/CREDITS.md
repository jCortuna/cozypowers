# Credits

cozydesign is a clean-room, markdown-only recreation of design skills featured in the AI LABS video *"Insane Claude Design Skills You Need To Actually Build Beautiful Sites"*. Every skill here was rewritten in new words and condensed; executable scripts, JavaScript/CSS starter assets, and promotional text from the originals were deliberately left out, and script-driven steps were replaced with procedures the agent follows by hand.

The ideas, structure, and many specific values (easing curves, spacing tokens, contrast thresholds, style recipes) come from the authors below. All original works are MIT licensed. If you like a skill, go read and star the original.

| cozydesign skill | Based on | Author | Source |
| --- | --- | --- | --- |
| `design-engineering` | `emil-design-eng` | Emil Kowalski | https://github.com/emilkowalski/skills |
| `animate` | `animate` | Emil Kowalski | https://github.com/emilkowalski/skills |
| `web-design-engineer` | `web-design-engineer` (incl. critique guide, failure patterns, style recipes) | ConardLi | https://github.com/ConardLi/garden-skills |
| `landing-page-design` | `landing-page-design` | Elaya | https://github.com/elayadesign/ai-design-skills |
| `video-to-superprompt` | `video-to-superprompt` | Meng To | https://github.com/MengTo/Skills |
| `awwwards-quality-sites` | `build-awwwards-quality-sites` | Meng To | https://github.com/MengTo/Skills |
| `better-accessibility`, `better-colors`, `better-layout`, `better-typography`, `better-ui`, `better-writing`, `better-interface`, `interface-review` | The `better-*` skills and `interface-review` | Jakub Krehel | https://github.com/jakubkrehel/skills |
| `tastemaker` | `tastemaker` (incl. the vendored `ideagram` illustration workflow) | codeswithroh | https://github.com/codeswithroh/tastemaker |

`micro-interactions` and `motion-review` are original to cozydesign and are not part of the recreated set. `motion-review` judges against the rules in `design-engineering`, `animate`, `micro-interactions` and `better-accessibility`, and reuses `match-motion`'s recording steps. It builds on the easing and timing values in `animate` and on public platform documentation (MDN and web.dev, Android Developers, Apple Developer).

Not included: the `designer-skills` chapter of the same video (Owl-Listener), which fell outside the requested set.

## Adapted from Reanimate and HyperFrames

These two skills came from outside the video above. Both were studied directly and rewritten in new words, with none of the original scripts, tools, blocks or assets.

| cozydesign skill | Based on | Author | License | Source |
| --- | --- | --- | --- | --- |
| `match-motion` | `reanimate` skill: the record, spec, build, compare loop, fidelity levels, pass marks, pattern and fix tables | Niaz Morshed | MIT | https://github.com/NiazMorshed2007/reanimate |
| `html-film` | `hyperframes` skill and references: the seekable timeline contract, motion values, transitions, shot spec, story beats and review pass | HeyGen | Apache 2.0 | https://github.com/heygen-com/hyperframes |

**What changed.** `match-motion`: the TypeScript capture, comparison and WebGL tools are gone. A short sample recorder, an easing table and `ffmpeg` commands, all written for cozydesign, replace them; a frequency gate and reduced-motion check were added. `html-film`: the HyperFrames command line, `data-*` composition format, Studio, catalog, media services and usage reporting are gone. A plain `film.seek(t)` page contract, written for cozydesign, replaces them; the guidance was condensed, and accessibility rules were added.

Neither project endorses cozydesign. HyperFrames and HeyGen are names of their owner, used here only to give credit.

## Upstream license notices

Except for HyperFrames, covered below, the original projects are distributed under the MIT License with these copyright notices:

- Copyright (c) 2026 Emil Kowalski
- Copyright (c) 2026 ConardLi (garden-skills)
- Copyright (c) 2026 Elaya
- Copyright (c) 2026 Meng To
- Copyright (c) 2026 Jakub Krehel
- Copyright (c) 2026 codeswithroh
- Copyright (c) 2026 Niaz Morshed (reanimate)

> Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

HyperFrames is licensed under the Apache License, Version 2.0. The full text is in [LICENSE-APACHE-2.0.md](LICENSE-APACHE-2.0.md). The parts of `html-film` adapted from it remain under that license, and the files were modified as described above.

Brand and studio names used in the style recipes (Linear, Aesop, Pentagram, and others) identify publicly visible design styles for reference only; no affiliation or endorsement is implied, and no brand assets are included.
