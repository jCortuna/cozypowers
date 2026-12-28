---
name: micro-interactions
description: Build one of 52 polished UI micro-interactions and transitions - number roll, text swap, success check, error shake, confetti, like button, toggle, segmented control, tab indicator, dropdown morph, bottom sheet, shared element, page transition, pull to refresh, swipe deck, 3D tilt, skeleton reveal, shimmer text, streaming text and more - on the web (CSS, Web Animations API, Motion), Android (Jetpack Compose) or iOS (SwiftUI), with exact values, reduced-motion fallbacks and haptics. Use when asked to add a specific micro-interaction, make a control or state change feel crafted, port a web animation to Android or iOS, or pick the native component for an effect.
---

# Micro-interactions

Fifty-two recipes for the small transitions that make an interface feel made by hand, each written for three platforms. This skill builds; for deciding whether something should move at all on the web, its rules match the `animate` skill, and for reviewing motion that already exists use `motion-review` ([../motion-review/SKILL.md](../motion-review/SKILL.md)). To reproduce an effect seen on a site or in a video, use `match-motion` ([../match-motion/SKILL.md](../match-motion/SKILL.md)).

## Hard rules

1. Run the steps below in order. Steps 1 to 3 can end the job with no animation, and that is a success.
2. Values come from the recipe and from [tokens.md](tokens.md), never from memory. Extend the project's existing motion tokens rather than adding a parallel set.
3. Reduced motion, and on phones haptics, ship in the same change as the animation.
4. Native first: when the platform already ships the effect, use that component and stop.
5. Animate transform, opacity, clip-path and filter (blur under 20px). Height only for accordions. Never `transition: all`, never ease-in on UI, never enter from scale 0.
6. Android and iOS snippets are reference code. Check them against the SDK version the project targets before you call the work done.

## Step 1: find the platform

Look before asking:

| Evidence in the project | Platform | Recipe section to use |
| --- | --- | --- |
| `package.json`, `.html`, `.css`, `.tsx`, `.vue`, `.svelte` | Web | **Web** |
| `build.gradle(.kts)` with `androidx.compose`, `@Composable` | Android | **Compose** |
| `Package.swift`, `.xcodeproj`, `import SwiftUI` | iOS, iPadOS, macOS | **SwiftUI** |
| React Native or Flutter | Not covered | Use the web recipe's values and that framework's animation API; say so |

If more than one fits (a monorepo), use the folder you are editing. If none fits, ask once which platform.

On the web, use what is installed: Motion (`motion` or `framer-motion`) if present, otherwise CSS transitions and the Web Animations API. Never add a library for one effect.

## Step 2: gate on frequency

| How often the user sees it | Decision |
| --- | --- |
| 100+ times a day, or started from the keyboard | No animation. Offer an instant state change |
| Tens of times a day (hover, list rows, tabs in a work tool) | Barely there: 100 to 150ms, opacity or colour |
| Occasional (menus, sheets, toasts, saves) | The recipe as written |
| Rare (first success, milestone, onboarding) | Delight is allowed: confetti, goo, organic shimmer, burst |

Confetti, gooey plus and organic shimmer are rare-tier only. Name the purpose in one word (feedback, state, spatial, continuity, delight); if you cannot, do not build it.

## Step 3: native first

These ship in the platform toolkit. Use them before any recipe:

| # | Effect | iOS (SwiftUI) | Android (Compose) |
| --- | --- | --- | --- |
| 2 | Number roll | `.contentTransition(.numericText())` | custom |
| 6 | Icon swap | `.contentTransition(.symbolEffect(.replace))` | custom |
| 16 | Dropdown morph | `Menu` (iOS 26) | custom |
| 17 | Toast | custom | `Snackbar` |
| 20 | Checkbox | custom | M3 `Checkbox` |
| 24 | Ripple | not an iOS idiom | `clickable` ripple |
| 25 | Toggle | `Toggle` | M3 `Switch` |
| 26 | Segmented control | `.pickerStyle(.segmented)` | `SingleChoiceSegmentedButtonRow` |
| 30 | Tab indicator | custom | `PrimaryTabRow` |
| 32 | Expandable search | `.searchable()` | M3 `SearchBar` |
| 33 | Accordion | `DisclosureGroup` | `Modifier.animateContentSize()` |
| 35 | Bottom sheet | `.sheet` + `.presentationDetents` | `ModalBottomSheet` |
| 36 | Shared element | `.navigationTransition(.zoom)` (iOS 18) | `SharedTransitionLayout` |
| 37 | Page transition | `NavigationStack` | `NavHost` transitions, predictive back |
| 39 | Reorder list | `List` with stable ids | `Modifier.animateItem()` |
| 41 | Pull to refresh | `.refreshable` | `PullToRefreshBox` |
| 46 | Marquee | custom | `Modifier.basicMarquee()` |
| 47 | Tooltips | `.help()` (pointer only) | `TooltipBox` |
| 48 | Badge | `.badge()` | `BadgedBox` |

## Step 4: pick the recipe

| File | Recipes |
| --- | --- |
| [feedback.md](feedback.md) | 4 Confetti burst, 7 Success check, 10 Error shake, 17 Toast, 18 Like button, 20 Checkbox, 22 Hold to confirm, 23 Button loading morph, 24 Ripple press, 48 Notification badge, 49 Progress stepper |
| [text-and-numbers.md](text-and-numbers.md) | 2 Number roll, 3 Text state swap, 13 Text reveal, 14 Shimmer text, 15 Organic shimmer, 50 Count-up stat, 51 SVG line drawing, 52 Streaming text |
| [controls.md](controls.md) | 6 Icon swap, 21 Magnetic button, 25 Toggle switch, 26 Segmented control, 27 Star rating, 28 Range slider bubble, 29 Glowing border button, 30 Sliding tab indicator, 31 Nav hover underline, 32 Expandable search |
| [surfaces.md](surfaces.md) | 5 Gooey plus reveal, 11 Input clear dissolve, 12 Skeleton reveal, 16 Dropdown morph, 33 Accordion, 34 Modal from trigger, 35 Bottom sheet, 47 Grouped tooltips |
| [navigation-and-lists.md](navigation-and-lists.md) | 36 Shared element expand, 37 Page transition, 38 Theme switch reveal, 39 Reorder list, 41 Pull to refresh, 45 Carousel parallax, 46 Marquee |
| [hover-and-cards.md](hover-and-cards.md) | 1 3D tilt, 8 Avatar group, 9 Card stack, 19 Learn more hover, 40 Swipe card deck, 42 3D flip card, 43 Spotlight border, 44 Image reveal |

Read only the file you need. Every recipe has the same parts: **Purpose and tier**, **Values**, **Web**, **Compose**, **SwiftUI**, **Reduced motion**, **Never**.

## Step 5: build it

- Start from the recipe's snippet and adapt names to the codebase. Do not paste it whole if the project already has a primitive for part of it.
- Curves, springs, durations, haptics and touch rules live in [tokens.md](tokens.md).
- Anything a finger drives settles with a spring that receives the release velocity.
- Rapidly repeatable effects (toggles, tabs, counters) use transitions or springs that retarget, never fixed keyframes that restart.
- Hover-only effects (1, 8, 9, 19, 21, 43, 44) need a press or focus equivalent, and are gated to fine pointers on the web: `@media (hover: hover) and (pointer: fine)`.
- State that the animation shows must also be available to assistive technology: `aria-live`, `aria-pressed`, `semantics { liveRegion }`, `AccessibilityNotification.Announcement`.

## Step 6: reduced motion and haptics

Ship both with the animation (detection per platform is in [tokens.md](tokens.md)). Reduced motion keeps opacity and colour feedback and drops movement, springs, shakes, particles, parallax and loops. Progress fills (hold to confirm) keep their fill because it carries meaning.

## Step 7: verify

- Web: play at 25% speed in the DevTools animation panel; spam the trigger; toggle the reduced-motion emulation; test with touch.
- Android: Developer options, Animator duration scale 5x to watch the curve; Accessibility, Remove animations to test the fallback.
- iOS: Simulator, Debug, Slow Animations; Settings, Accessibility, Motion, Reduce Motion.
- Ask: does it feel faster and clearer than no animation? If not, remove it.

## Output

Write the code. Then, in a few lines:

- **Gate:** tier and purpose, or why nothing should move.
- **Native or recipe:** which component or recipe number, and the platform.
- **Values:** curve or spring, duration, reduced-motion behaviour, haptic.
- **Check:** what to test by eye that code alone cannot prove, and, for Compose or SwiftUI, the SDK version the snippet assumes.
