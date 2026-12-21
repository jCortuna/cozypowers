# Feedback recipes

Telling people that something happened. Tokens (`ease-out`, `spring-pop` and so on) are defined in [tokens.md](tokens.md).

---

## 4. Confetti burst

**Purpose and tier:** delight, rare only (first completion, milestone). Never on a routine save.

**Values:** 40 to 80 particles emitted from the trigger's bounds, upward cone of about 110°, speed 6 to 14 px per frame, gravity 0.32, drag 0.985 per frame, random spin, 2 or 3 brand colours, life 1.3 to 2s with fade over the last 30%.

**Web:**
```js
const r = button.getBoundingClientRect();
for (let i = 0; i < 70; i++) {
  const a = -Math.PI / 2 + (Math.random() - 0.5) * 1.9, s = 6 + Math.random() * 8;
  parts.push({ x: r.left + r.width / 2, y: r.top + r.height / 2, vx: Math.cos(a) * s, vy: Math.sin(a) * s,
               r: Math.random() * 6, vr: (Math.random() - 0.5) * 0.3, life: 0, max: 80 + Math.random() * 40 });
}
// each frame: p.vx *= 0.985; p.vy = p.vy * 0.985 + 0.32; p.x += p.vx; p.y += p.vy; p.r += p.vr;
// draw on a fixed, pointer-events:none canvas sized with devicePixelRatio; stop the loop when empty
```

**Compose:** a full-size `Canvas` driven by `withFrameNanos` in a `LaunchedEffect`; take the emitter point from `Modifier.onGloballyPositioned` on the button. Pair with `HapticFeedbackType.Confirm`. The Konfetti library is an option if the project already uses it.

**SwiftUI:**
```swift
TimelineView(.animation) { ctx in
    Canvas { g, size in
        for p in model.step(to: ctx.date) { g.fill(Path(p.rect), with: .color(p.color)) }
    }
}
.allowsHitTesting(false)
.sensoryFeedback(.success, trigger: celebrated)
```
`CAEmitterLayer` through `UIViewRepresentable` is the UIKit alternative.

**Reduced motion:** no particles on any platform; show the success message or state.

**Never:** confetti from the screen centre when a button triggered it; a loop that keeps running after the last particle.

---

## 7. Success check

**Purpose and tier:** feedback, occasional (payment, upload, submit).

**Values:** circle scale 0.6 to 1 with `spring-pop` feel over about 420ms; tick drawn 160ms later over 360ms `ease-out`; round caps and joins.

**Web:**
```html
<svg viewBox="0 0 80 80"><circle cx="40" cy="40" r="36"/><path pathLength="1" d="M25 41l10 10 20-22"/></svg>
```
```js
circle.animate([{ transform: 'scale(.6)', opacity: 0 }, { transform: 'scale(1)', opacity: 1 }],
  { duration: 420, easing: 'cubic-bezier(.34,1.45,.64,1)', fill: 'both' });
path.animate([{ strokeDashoffset: 1 }, { strokeDashoffset: 0 }],
  { duration: 360, delay: 160, easing: 'cubic-bezier(.23,1,.32,1)', fill: 'both' });
// CSS: path { stroke-dasharray: 1; stroke-dashoffset: 1 } circle { transform-box: fill-box; transform-origin: center }
```

**Compose:**
```kotlin
val p = remember { Animatable(0f) }
LaunchedEffect(done) { if (done) { delay(160); p.animateTo(1f, tween(360, easing = CubicBezierEasing(0.23f, 1f, 0.32f, 1f))) } }
Canvas(Modifier.size(80.dp)) {
    val full = checkPath(size) // your tick: moveTo/lineTo scaled to size
    val pm = PathMeasure().apply { setPath(full, false) }
    val seg = Path(); pm.getSegment(0f, pm.length * p.value, seg)
    drawPath(seg, Color.White, style = Stroke(5.dp.toPx(), cap = StrokeCap.Round, join = StrokeJoin.Round))
}
```
Haptic `HapticFeedbackType.Confirm`.

**SwiftUI:**
```swift
CheckShape().trim(from: 0, to: drawn ? 1 : 0)
    .stroke(.white, style: StrokeStyle(lineWidth: 5, lineCap: .round, lineJoin: .round))
    .animation(.easeOut(duration: 0.36).delay(0.16), value: drawn)
    .sensoryFeedback(.success, trigger: drawn)
```
On iOS 26, `Image(systemName: "checkmark.circle.fill").symbolEffect(.drawOn, isActive: !drawn)` draws the symbol natively.

**Reduced motion:** show the finished tick with a 200 to 250ms fade.

**Never:** the tick without the text or announcement that says what succeeded.

---

## 10. Error shake

**Purpose and tier:** feedback on a failed submit only, never on each keystroke.

**Values:** horizontal offsets 0, -6, 6, -4, 4, -2, 2, 0 px over 360ms; always with a red border, a message and an invalid state.

**Web:**
```js
field.animate([0, -6, 6, -4, 4, -2, 2, 0].map(x => ({ transform: `translateX(${x}px)` })),
  { duration: 360, easing: 'ease-out' });
input.setAttribute('aria-invalid', 'true'); // message in an aria-live region, linked by aria-describedby
```

**Compose:**
```kotlin
val shake = remember { Animatable(0f) }
LaunchedEffect(attempts) {
    shake.animateTo(0f, keyframes { durationMillis = 360
        -6f at 45; 6f at 90; -4f at 135; 4f at 180; -2f at 225; 2f at 270 })
}
TextField(..., modifier = Modifier.offset { IntOffset(shake.value.dp.roundToPx(), 0) },
    isError = true, supportingText = { Text(error) })
```
Haptic `HapticFeedbackType.Reject`.

**SwiftUI:**
```swift
field.keyframeAnimator(initialValue: 0.0, trigger: attempts) { view, x in view.offset(x: x) } keyframes: { _ in
    KeyframeTrack {
        LinearKeyframe(-6, duration: 0.045); LinearKeyframe(6, duration: 0.045)
        LinearKeyframe(-4, duration: 0.045); LinearKeyframe(4, duration: 0.045)
        LinearKeyframe(-2, duration: 0.045); LinearKeyframe(2, duration: 0.045)
        LinearKeyframe(0, duration: 0.09)
    }
}
.sensoryFeedback(.error, trigger: attempts)
```

**Reduced motion:** no shake; colour, message and haptic stay.

**Never:** shake as the only error signal; shake while the user is still typing.

---

## 17. Toast open and close

**Purpose and tier:** feedback, occasional.

**Values:** enter from `translateY(100%)` with opacity over 400ms plain `ease`; exit along the same path; stacked toasts offset -10px and scale 1 - 0.05 per level, max 3 visible; auto-dismiss after about 4s; swipe or tap to dismiss.

**Web:**
```css
.toast { transition: opacity 400ms ease, transform 400ms ease;
  transform: translateY(calc(var(--i) * -10px)) scale(calc(1 - var(--i) * .05));
  @starting-style { opacity: 0; transform: translateY(100%); } }
.toast.out { opacity: 0; transform: translateY(100%); }
```
Use transitions, not keyframes, so rapid toasts retarget. Container `aria-live="polite"`.

**Compose:** native first: `Scaffold(snackbarHost = { SnackbarHost(state) })`. Custom: `AnimatedVisibility(enter = slideInVertically { it } + fadeIn(), exit = slideOutVertically { it } + fadeOut())` inside a `SwipeToDismissBox`.

**SwiftUI:** an overlay at the bottom with `.transition(.move(edge: .bottom).combined(with: .opacity))`, a `DragGesture` to dismiss, and `AccessibilityNotification.Announcement(message).post()`.

**Reduced motion:** fade only, no travel.

**Never:** keyframes for toasts; a toast that is the only record of an error.

---

## 18. Like button

**Purpose and tier:** feedback with a little delight; frequent in feeds, so keep it under 500ms.

**Values:** heart scale 0.8 to 1.2 to 1 over 450ms with overshoot; 6 to 8 dots burst radially 22px and fade over 520ms, on like only; the count rolls (recipe 2); unlike is quiet.

**Web:**
```js
heart.animate([{ transform: 'scale(.8)' }, { transform: 'scale(1.2)', offset: .45 }, { transform: 'scale(1)' }],
  { duration: 450, easing: 'cubic-bezier(.3,1.4,.6,1)' });
for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2;
  dot(i).animate([{ transform: 'translate(0,0) scale(.6)', opacity: 1 },
    { transform: `translate(${Math.cos(a) * 22}px,${Math.sin(a) * 22}px) scale(.2)`, opacity: 0 }], { duration: 520, easing: 'cubic-bezier(.23,1,.32,1)' }); }
button.setAttribute('aria-pressed', liked);
```

**Compose:** `val scale by animateFloatAsState(if (liked) 1f else 0.8f, spring(Spring.DampingRatioMediumBouncy, Spring.StiffnessMedium))` on `graphicsLayer`; burst drawn in a `Canvas` from an `Animatable`; `HapticFeedbackType.ToggleOn`; count in `AnimatedContent`.

**SwiftUI:**
```swift
Image(systemName: liked ? "heart.fill" : "heart")
    .contentTransition(.symbolEffect(.replace))
    .symbolEffect(.bounce, value: liked)
    .foregroundStyle(liked ? .red : .primary)
Text(count, format: .number).contentTransition(.numericText(value: Double(count)))
    .sensoryFeedback(.impact(weight: .light), trigger: liked)
```

**Reduced motion:** colour fill and count change only.

**Never:** a burst on unlike; animation that delays the optimistic state change.

---

## 20. Checkbox check

**Purpose and tier:** state, frequent: keep it 200ms.

**Values:** box scales to 0.9 while pressed; fill 150ms; tick draws 200ms `ease-out` after 40ms; unchecking is faster (110ms).

**Web:**
```css
.cb input { position: absolute; opacity: 0; width: 1px; height: 1px; } /* native input stays focusable */
.cb:active .box { transform: scale(.9); }
.cb path { stroke-dasharray: 1; stroke-dashoffset: 1; transition: stroke-dashoffset 110ms ease-out; }
.cb input:checked + .box { background: var(--accent); }
.cb input:checked + .box path { stroke-dashoffset: 0; transition: stroke-dashoffset 200ms cubic-bezier(.23,1,.32,1) 40ms; }
.cb input:focus-visible + .box { outline: 2px solid var(--focus); outline-offset: 2px; }
```

**Compose:** native first: M3 `Checkbox` already animates its tick. Custom: draw with `PathMeasure` as in recipe 7; `HapticFeedbackType.ToggleOn` / `ToggleOff`.

**SwiftUI:** a custom `ToggleStyle`; on iOS 26 `Image(systemName: "checkmark").symbolEffect(.drawOn, isActive: !configuration.isOn)`, otherwise `trim`; `.sensoryFeedback(.selection, trigger: isOn)`.

**Reduced motion:** instant fill and tick.

**Never:** keyframes (rapid toggles restart); a div that replaces the native input.

---

## 22. Hold to confirm

**Purpose and tier:** safety for destructive actions, rare.

**Values:** fill runs 1.6s `linear` while pressed (it is a progress bar, so it must not ease); release snaps back in 220ms `ease-out`; button scale 0.97 while held; done state stays about 2s.

**Web:**
```css
.hold .fill { clip-path: inset(0 100% 0 0); transition: clip-path 220ms cubic-bezier(.23,1,.32,1); }
.hold.on { transform: scale(.97); }
.hold.on .fill { clip-path: inset(0 0 0 0); transition: clip-path 1.6s linear; }
```
Add `.on` on `pointerdown` (with pointer capture) and on Space or Enter keydown; remove on up, cancel and keyup; complete on the fill's `transitionend`.

**Compose:**
```kotlin
val fill = remember { Animatable(0f) }
Modifier.pointerInput(Unit) { detectTapGestures(onPress = {
    val job = scope.launch { fill.animateTo(1f, tween(1600, easing = LinearEasing)); onConfirm(); haptics.performHapticFeedback(HapticFeedbackType.LongPress) }
    tryAwaitRelease(); job.cancel(); fill.animateTo(0f, tween(220))
}) }
```

**SwiftUI:**
```swift
.onLongPressGesture(minimumDuration: 1.6) { confirm() } onPressingChanged: { pressing in
    withAnimation(pressing ? .linear(duration: 1.6) : .easeOut(duration: 0.22)) { progress = pressing ? 1 : 0 }
}
.sensoryFeedback(.impact(weight: .medium), trigger: confirmed)
```

**Reduced motion:** keep the fill; it carries meaning. Drop the press scale.

**Never:** easing on the fill; no keyboard path.

---

## 23. Button loading morph

**Purpose and tier:** feedback for an action that takes 0.5 to 5s.

**Values:** label fades and blurs out in 150ms; width and radius collapse to a 44px circle over 300ms `ease-out`; spinner; then a tick draws over 320ms; hold about 1.3s; expand back and fade the label in.

**Web:**
```js
const w = btn.offsetWidth;
label.animate([{ opacity: 1 }, { opacity: 0, filter: 'blur(4px)' }], { duration: 150, fill: 'forwards' });
btn.animate([{ width: w + 'px', borderRadius: '10px' }, { width: '44px', borderRadius: '22px' }],
  { duration: 300, easing: 'cubic-bezier(.23,1,.32,1)', fill: 'forwards' });
// await the request, then draw the tick (recipe 7), then reverse; announce status in aria-live
```

**Compose:** a `Button` holding `AnimatedContent(state)` (label, `CircularProgressIndicator`, tick) with `Modifier.animateContentSize()`; `HapticFeedbackType.Confirm` on success.

**SwiftUI:**
```swift
Button(action: pay) {
    Group { switch state { case .idle: Text("Pay") case .loading: ProgressView() case .done: Image(systemName: "checkmark").transition(.blurReplace) } }
        .frame(width: state == .idle ? nil : 44, height: 44)
}
.animation(.spring(duration: 0.35, bounce: 0), value: state)
.sensoryFeedback(.success, trigger: state == .done)
```

**Reduced motion:** change the label text only ("Paying", "Paid").

**Never:** a morph for work that finishes in under 300ms; disabling the button without saying why.

---

## 24. Ripple press

**Purpose and tier:** press feedback, frequent. An Android idiom.

**Values:** tint at 28% opacity grows from the exact press point to cover the surface over 550 to 650ms `ease-out` while fading to 0.

**Web:**
```js
el.addEventListener('pointerdown', e => {
  const r = el.getBoundingClientRect(), d = Math.hypot(r.width, r.height) * 2;
  const s = Object.assign(document.createElement('span'), { className: 'rp' });
  Object.assign(s.style, { width: d + 'px', height: d + 'px', left: e.clientX - r.left - d / 2 + 'px', top: e.clientY - r.top - d / 2 + 'px' });
  el.append(s);
  s.animate([{ transform: 'scale(.05)', opacity: .28 }, { transform: 'scale(1)', opacity: 0 }], { duration: 650, easing: 'cubic-bezier(.23,1,.32,1)' }).onfinish = () => s.remove();
});
```

**Compose:** native: `Modifier.clickable(...)` draws the Material ripple by default. Do not rebuild it.

**SwiftUI:** not an iOS idiom. Use a `ButtonStyle` that scales to 0.97 or dims while `configuration.isPressed`.

**Reduced motion:** no ripple; a pressed background colour instead.

**Never:** ripples on iOS; a ripple that starts from the centre when the press was elsewhere.

---

## 48. Notification badge

**Purpose and tier:** state change, occasional.

**Values:** first appearance pops from scale 0.4 to 1.15 to 1 over 380ms; the count rolls (recipe 2); the bell wiggles once: rotate 0, 14, -10, 6, -3, 0 degrees over 520ms around its top; clearing scales to 0.5 and fades over 150ms.

**Web:**
```js
badge.animate([{ transform: 'scale(.4)', opacity: 0 }, { transform: 'scale(1.15)', opacity: 1, offset: .6 }, { transform: 'scale(1)' }], { duration: 380, easing: 'ease-out' });
bell.animate([0, 14, -10, 6, -3, 0].map(d => ({ transform: `rotate(${d}deg)` })), { duration: 520, easing: 'ease-out' }); // transform-origin: 50% 8%
button.setAttribute('aria-label', `Notifications, ${n} unread`);
```

**Compose:** native: `BadgedBox(badge = { AnimatedVisibility(n > 0, enter = scaleIn(spring(0.6f, 247f))) { Badge { AnimatedContent(n) { Text("$it") } } } })`.

**SwiftUI:** `.badge(n)` on tab items natively. Custom: a `Text(n, format: .number).contentTransition(.numericText(value: Double(n)))` capsule and `Image(systemName: "bell").symbolEffect(.wiggle, value: n)` (iOS 18).

**Reduced motion:** the count changes; no pop or wiggle.

**Never:** a badge that pulses forever.

---

## 49. Progress stepper

**Purpose and tier:** state, occasional (checkout, onboarding).

**Values:** connector fills with `scaleX` over 420ms `ease-in-out`; the completed step fills over 200ms and its tick draws 150ms later over 250ms; the current step gets a ring.

**Web:**
```css
.line i { transform-origin: 0 50%; transform: scaleX(var(--progress)); transition: transform 420ms cubic-bezier(.77,0,.175,1); }
.step.done { background: var(--accent); }
.step path { stroke-dasharray: 1; stroke-dashoffset: 1; transition: stroke-dashoffset 250ms cubic-bezier(.23,1,.32,1) 150ms; }
.step.done path { stroke-dashoffset: 0; }
```
Mark the current step with `aria-current="step"`.

**Compose:** step circles with `animateColorAsState`; connector `LinearProgressIndicator(progress = { animatedProgress })` where `animatedProgress` comes from `animateFloatAsState(step / last, tween(420, easing = CubicBezierEasing(0.77f, 0f, 0.175f, 1f)))`.

**SwiftUI:** `ProgressView(value: Double(step), total: Double(last))` with `.animation(.timingCurve(0.77, 0, 0.175, 1, duration: 0.42), value: step)`; ticks with `.symbolEffect(.drawOn)` on iOS 26 or `trim`.

**Reduced motion:** instant fill; ticks appear.

**Never:** a stepper that animates backwards on Back with the same delays as forwards; keep Back quick.
