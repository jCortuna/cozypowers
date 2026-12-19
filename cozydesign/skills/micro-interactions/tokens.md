# Shared motion tokens

One motion language, translated per platform. Every recipe refers to these names.

## Curves

| Token | Use | Web | SwiftUI | Compose |
| --- | --- | --- | --- | --- |
| `ease-out` | Enter, exit, most UI | `cubic-bezier(0.23, 1, 0.32, 1)` | `.timingCurve(0.23, 1, 0.32, 1, duration: d)` | `CubicBezierEasing(0.23f, 1f, 0.32f, 1f)` |
| `ease-in-out` | Moving or morphing on screen | `cubic-bezier(0.77, 0, 0.175, 1)` | `.timingCurve(0.77, 0, 0.175, 1, duration: d)` | `CubicBezierEasing(0.77f, 0f, 0.175f, 1f)` |
| `drawer` | Sheets, panels, clip reveals | `cubic-bezier(0.32, 0.72, 0, 1)` | `.timingCurve(0.32, 0.72, 0, 1, duration: d)` | `CubicBezierEasing(0.32f, 0.72f, 0f, 1f)` |
| `linear` | Progress, loops, marquees | `linear` | `.linear(duration: d)` | `LinearEasing` |

Plain `ease` (CSS) is fine for colour and for toasts. Never ease-in on UI.

## Springs

SwiftUI and Motion share the duration plus bounce model. Compose takes damping ratio and stiffness. For mass 1: **damping ratio = 1 - bounce**, **stiffness = (2π / duration)²**.

| Token | Use | Web (Motion) | SwiftUI | Compose |
| --- | --- | --- | --- | --- |
| `spring-ui` | Icon swaps, small state changes | `{ type: "spring", duration: 0.3, bounce: 0 }` | `.spring(duration: 0.3, bounce: 0)` | `spring(dampingRatio = 1f, stiffness = 439f)` |
| `spring-morph` | Shape morphs, menus | `{ duration: 0.35, bounce: 0 }` | `.spring(duration: 0.35, bounce: 0)` | `spring(1f, 322f)` |
| `spring-stack` | Stacks, decks, fans | `{ duration: 0.4, bounce: 0.15 }` | `.spring(duration: 0.4, bounce: 0.15)` | `spring(0.85f, 247f)` |
| `spring-release` | Drag release with momentum | `{ duration: 0.5, bounce: 0.2 }` | `.spring(duration: 0.5, bounce: 0.2)` | `spring(0.8f, 158f)` |
| `spring-pop` | Like, badge, stars (rare) | `{ duration: 0.4, bounce: 0.4 }` | `.spring(duration: 0.4, bounce: 0.4)` | `spring(0.6f, 247f)` |

CSS has no spring; approximate overshoot with `cubic-bezier(0.34, 1.45, 0.64, 1)` for small pops only, or use the Web Animations API with keyframes.

## Durations

| Element | Duration |
| --- | --- |
| Press feedback | 100 to 160ms |
| Tooltip, small popover | 125 to 200ms |
| Dropdown, menu | 150 to 250ms |
| Modal, sheet | 200 to 500ms (system sheets set their own) |
| On-screen movement | 180 to 300ms |
| Exit | Shorter than the entrance, about 60 to 75% |

## Reduced motion

| | Web | SwiftUI | Compose |
| --- | --- | --- | --- |
| Detect | `@media (prefers-reduced-motion: reduce)`; `matchMedia('(prefers-reduced-motion: reduce)')` | `@Environment(\.accessibilityReduceMotion) var reduceMotion`; UIKit `UIAccessibility.isReduceMotionEnabled` | `Settings.Global.getFloat(contentResolver, Settings.Global.ANIMATOR_DURATION_SCALE)`; `0f` means off. Catch `SettingNotFoundException` as `1f` |
| Automatic | Nothing | System navigation, sheets, SF Symbol effects | Compose animation APIs (1.2+) and animators follow the scale |
| Manual | Every animation | Custom animations, `TimelineView` and `Canvas` loops | `withFrameNanos` loops, `Canvas` particles, `basicMarquee`, Lottie |
| Test | DevTools, Rendering, emulate the media query | Settings, Accessibility, Motion, Reduce Motion | Settings, Accessibility, Remove animations |

At animator scale 0 a Compose animation jumps to its end, so a loop that waits on one can spin. Check the scale before infinite or chained animations.

A small helper for Compose:

```kotlin
@Composable
fun rememberReduceMotion(): Boolean {
    val context = LocalContext.current
    return remember {
        try {
            Settings.Global.getFloat(context.contentResolver, Settings.Global.ANIMATOR_DURATION_SCALE) == 0f
        } catch (e: Settings.SettingNotFoundException) { false }
    }
}
```

## Haptics

Pair with the visible change; never replace it. Both systems respect the user's haptics setting.

| Moment | SwiftUI | Compose (`LocalHapticFeedback.current.performHapticFeedback(...)`) |
| --- | --- | --- |
| Success (check, payment, milestone) | `.sensoryFeedback(.success, trigger: done)` | `HapticFeedbackType.Confirm` |
| Error (shake) | `.sensoryFeedback(.error, trigger: attempts)` | `HapticFeedbackType.Reject` |
| Toggle, checkbox, like | `.sensoryFeedback(.selection, trigger: isOn)` | `HapticFeedbackType.ToggleOn` / `ToggleOff` |
| Hold completes | `.sensoryFeedback(.impact(weight: .medium), trigger: done)` | `HapticFeedbackType.LongPress` |
| Slider steps, rating | `.sensoryFeedback(.selection, trigger: step)` | `HapticFeedbackType.SegmentTick` |
| Gesture passes a threshold | `.sensoryFeedback(.impact(weight: .light), trigger: crossed)` | `HapticFeedbackType.GestureThresholdActivate` |

The newer Compose constants arrived in compose-ui 1.8; on older versions use `HapticFeedbackType.LongPress` or View `HapticFeedbackConstants`. On the web, leave `navigator.vibrate` off for UI feedback.

## Touch rules

- **Hover becomes press.** Anything shown on hover must also appear on tap, long-press or focus.
- **Pointer-only effects stay pointer-only.** Magnetic, spotlight and tilt run with a mouse, trackpad or iPad pointer. iPad gets a magnetic feel from `.hoverEffect(.lift)`.
- **Gestures hand velocity to a spring.** SwiftUI `predictedEndTranslation`; Compose `Animatable` with `splineBasedDecay` or `AnchoredDraggable`; web: measure px/ms over the last 100ms.
- **System back belongs to the system.** Android predictive back drives the transition as the gesture moves (`NavHost`, `PredictiveBackHandler`). iOS keeps `NavigationStack` so the edge swipe stays interactive.
- **Each platform keeps its press idiom.** Ripple on Android, highlight or 0.97 scale on iOS, 0.97 scale on the web.
- **No tooltips on iPhone.** Use visible labels; Android shows `TooltipBox` on long-press.

## Web feature support (December 2026)

| Feature | Support | Fallback |
| --- | --- | --- |
| Same-document View Transitions | Baseline since October 2025 | Instant swap |
| Scroll-driven animations (`animation-timeline`) | Chrome 115, Safari 26, Firefox 159; Baseline since October 2026 | Scroll handler with `requestAnimationFrame` |
| `interpolate-size: allow-keywords` | Chrome and Edge 129+ only | Measure height, animate with the Web Animations API |
| `@starting-style` | All current engines | Set a mounted flag after first render |

Recheck these before relying on them; support moves.
