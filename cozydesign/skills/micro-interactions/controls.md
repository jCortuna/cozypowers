# Control recipes

Feedback inside a single control. Tokens are in [tokens.md](tokens.md).

---

## 6. Icon swap

**Purpose and tier:** state change (play to pause, copy to check, like to liked), frequent.

**Values:** outgoing icon to scale 0.25, blur 4px, opacity 0; incoming from the same to rest; `spring-ui` or 300ms `cubic-bezier(0.2, 0, 0, 1)`; skip on first render.

**Web:** keep both icons mounted and stacked in one grid cell:
```css
.icon svg { grid-area: 1/1; transition: opacity 300ms cubic-bezier(.2,0,0,1), filter 300ms cubic-bezier(.2,0,0,1), scale 300ms cubic-bezier(.2,0,0,1); }
.icon .b, .icon.on .a { opacity: 0; scale: .25; filter: blur(4px); }
.icon.on .b { opacity: 1; scale: 1; filter: blur(0); }
```
With Motion: `<AnimatePresence mode="popLayout" initial={false}>` keyed on the state. Update `aria-label` or `aria-pressed`.

**Compose:** `AnimatedContent(isPlaying, transitionSpec = { (scaleIn(initialScale = 0.25f) + fadeIn()) togetherWith (scaleOut(targetScale = 0.25f) + fadeOut()) }) { Icon(if (it) Icons.Filled.Pause else Icons.Filled.PlayArrow, contentDescription = ...) }`.

**SwiftUI:** native: `Image(systemName: isPlaying ? "pause.fill" : "play.fill").contentTransition(.symbolEffect(.replace))`.

**Reduced motion:** opacity only.

**Never:** scale from 0 or 0.5; animating static navigation icons.

---

## 21. Magnetic button

**Purpose and tier:** delight on marketing calls to action, pointer only.

**Values:** within 120px of the centre the button follows the pointer at 30%, capped at 12px; the label follows a further 40% of that; release springs back over 520ms with slight overshoot.

**Web:**
```js
zone.addEventListener('pointermove', e => {
  if (e.pointerType !== 'mouse' || reduce) return;
  const r = btn.getBoundingClientRect(), dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height / 2);
  if (Math.hypot(dx, dy) > 120) return reset();
  const c = v => Math.max(-12, Math.min(12, v * .3));
  btn.style.transform = `translate(${c(dx)}px, ${c(dy)}px)`; label.style.transform = `translate(${c(dx) * .4}px, ${c(dy) * .4}px)`;
});
// .btn, .btn span { transition: transform 520ms cubic-bezier(.34,1.45,.64,1) } ; 140ms linear while tracking
```

**Compose:** phones have no hover: use a press scale. On ChromeOS or desktop, track `PointerEventType.Move` in `pointerInput` and animate an `Animatable<Offset>` with `spring-stack`.

**SwiftUI:** on iPad and Mac, `.hoverEffect(.lift)` gives the system's magnetic pointer for free. On iPhone, a 0.97 press scale.

**Reduced motion:** still button.

**Never:** moving a target away from the pointer; magnetic effects in dense UI.

---

## 25. Toggle switch

**Purpose and tier:** state, frequent.

**Values:** knob widens from 26 to 32px while pressed (stretching toward its travel), springs across 22px over about 340ms with slight overshoot; track colour 220ms.

**Web:**
```css
.knob { transition: transform 340ms cubic-bezier(.34,1.45,.64,1), width 160ms cubic-bezier(.23,1,.32,1); }
input:checked + .track .knob { transform: translateX(22px); }
.switch:active .knob { width: 32px; }
.switch:active input:checked + .track .knob { transform: translateX(16px); }
```
Use a native `<input type="checkbox" role="switch">`.

**Compose:** native: M3 `Switch` (M3 Expressive adds the squish). Custom thumb: `animateDpAsState(if (checked) 22.dp else 0.dp, spring(0.7f, 400f))`; `HapticFeedbackType.ToggleOn` / `ToggleOff`.

**SwiftUI:** native: `Toggle(isOn:)` already stretches. `.sensoryFeedback(.selection, trigger: isOn)`.

**Reduced motion:** no stretch; plain slide or instant.

**Never:** keyframes (rapid taps restart).

---

## 26. Segmented control

**Purpose and tier:** state, frequent.

**Values:** one pill moves and resizes to the selected option over 320ms `drawer`; a squish of scale(1.06, 0.9) at 40% of the travel.

**Web:**
```js
pill.style.width = btn.offsetWidth + 'px'; pill.style.transform = `translateX(${btn.offsetLeft}px)`;
pill.firstElementChild.animate([{ transform: 'scale(1,1)' }, { transform: 'scale(1.06,.9)', offset: .4 }, { transform: 'scale(1,1)' }], { duration: 320, easing: 'ease-out' });
// .pill { transition: transform 320ms cubic-bezier(.32,.72,0,1), width 320ms cubic-bezier(.32,.72,0,1) }
```
Buttons carry `aria-pressed`, or use a radio group.

**Compose:** native: `SingleChoiceSegmentedButtonRow { SegmentedButton(...) }`. Custom pill: `Modifier.offset { IntOffset(animatedX.roundToPx(), 0) }` with `spring-morph`.

**SwiftUI:** native: `Picker("View", selection: $view) { ... }.pickerStyle(.segmented)`. Custom: a `Capsule().matchedGeometryEffect(id: "pill", in: ns)` behind the selected option.

**Reduced motion:** the pill jumps.

**Never:** a separate highlight per option fading in and out.

---

## 27. Star rating

**Purpose and tier:** feedback, occasional.

**Values:** stars up to the choice fill and pop 0.8 to 1.18 to 1 over 360ms with overshoot, 40ms apart.

**Web:**
```js
stars.forEach((s, i) => { const on = i <= k; s.classList.toggle('on', on); s.setAttribute('aria-checked', i === k);
  if (on && !reduce) s.firstElementChild.animate([{ transform: 'scale(.8)' }, { transform: 'scale(1.18)', offset: .5 }, { transform: 'scale(1)' }],
    { duration: 360, delay: i * 40, easing: 'cubic-bezier(.3,1.4,.6,1)', fill: 'backwards' }); });
```
Use `role="radiogroup"` with `role="radio"` stars.

**Compose:** each star `val s by animateFloatAsState(if (i <= rating) 1f else 0.8f, spring(0.6f, 400f))` started with a `delay(i * 40L)`; `HapticFeedbackType.SegmentTick`.

**SwiftUI:**
```swift
ForEach(0..<5) { i in
    Image(systemName: i < rating ? "star.fill" : "star")
        .symbolEffect(.bounce, value: rating)
        .animation(.default.delay(Double(i) * 0.04), value: rating)
}
.sensoryFeedback(.selection, trigger: rating)
```

**Reduced motion:** colour only.

**Never:** stars that only respond to hover.

---

## 28. Range slider bubble

**Purpose and tier:** feedback while dragging.

**Values:** a value bubble above the thumb scales from 0.8 and rises 6px to rest over 160ms when dragging starts; the thumb grows 15%; tabular numerals; visible on keyboard focus too.

**Web:**
```css
.bubble { left: calc(12px + (100% - 24px) * var(--p) / 100); translate: -50% 0; transform: scale(.8) translateY(6px); opacity: 0;
  transform-origin: 50% 120%; transition: transform 160ms cubic-bezier(.23,1,.32,1), opacity 160ms ease; }
.range.active .bubble, .range:focus-within .bubble { transform: none; opacity: 1; }
```
Set `--p` from the input's value on `input`.

**Compose:** native: M3 `Slider` (the Expressive thumb narrows on press). Label: a `Box` offset by `fraction * trackWidth`, shown with `AnimatedVisibility(isPressed, enter = scaleIn(initialScale = 0.8f) + fadeIn())` where `isPressed` comes from the slider's `interactionSource`.

**SwiftUI:** native `Slider`; overlay a bubble positioned from the value with `GeometryReader`, shown while `onEditingChanged` reports editing; `.sensoryFeedback(.selection, trigger: steppedValue)`.

**Reduced motion:** the bubble fades without moving.

**Never:** a bubble that hides under the finger on touch; place it above the thumb.

---

## 29. Glowing border button

**Purpose and tier:** emphasis for one call to action (often AI), rare per screen.

**Values:** a conic gradient rotates once every 3s `linear` around a 2px ring; 3 or 4 brand colours; one such button per view.

**Web:**
```css
@property --ang { syntax: '<angle>'; inherits: false; initial-value: 0deg; }
.glow::before { content: ""; position: absolute; inset: 0; border-radius: 12px; padding: 2px;
  background: conic-gradient(from var(--ang), #ff6f59, #ffd3a8, #0a6b5c, #e6f5c8, #ff6f59);
  mask: linear-gradient(#000 0 0) content-box exclude, linear-gradient(#000 0 0);
  -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0); -webkit-mask-composite: xor;
  animation: ang 3s linear infinite; }
@keyframes ang { to { --ang: 360deg; } }
```

**Compose:**
```kotlin
val a by rememberInfiniteTransition().animateFloat(0f, 360f, infiniteRepeatable(tween(3000, easing = LinearEasing)))
Modifier.drawWithCache {
    val shader = SweepGradientShader(center, colors)
    val m = android.graphics.Matrix()
    onDrawWithContent {
        drawContent()
        m.setRotate(a, center.x, center.y); shader.setLocalMatrix(m) // rotate the gradient, not the shape
        drawRoundRect(ShaderBrush(shader), cornerRadius = CornerRadius(12.dp.toPx()), style = Stroke(2.dp.toPx()))
    }
}
```

**SwiftUI:**
```swift
RoundedRectangle(cornerRadius: 12)
    .strokeBorder(AngularGradient(colors: colors, center: .center, angle: .degrees(angle)), lineWidth: 2)
    .onAppear { withAnimation(.linear(duration: 3).repeatForever(autoreverses: false)) { angle = 360 } }
```

**Reduced motion:** a static gradient ring.

**Never:** a blurred, animated glow (filtered animation stalls phones); more than one per screen.

---

## 30. Sliding tab indicator

**Purpose and tier:** spatial continuity between tabs, frequent.

**Values:** 300ms `ease-in-out`; text colour and fill change in exact sync.

**Web:** duplicate the tab row as an "active" copy, absolutely on top, and clip it to the selected tab:
```css
.tabs .active-copy { position: absolute; inset: 3px; pointer-events: none; background: var(--accent);
  clip-path: inset(0 var(--r) 0 var(--l) round 999px); transition: clip-path 300ms cubic-bezier(.77,0,.175,1); }
```
Set `--l` and `--r` from the selected tab's `offsetLeft` and width. The copy is `aria-hidden`; the real tabs keep `role="tab"` and `aria-selected`.

**Compose:** native: `PrimaryTabRow(selectedTabIndex)` animates its indicator; text colour via `animateColorAsState`.

**SwiftUI:** custom: `Capsule().matchedGeometryEffect(id: "tab", in: ns)` behind the selected label, under `withAnimation(.spring(duration: 0.3, bounce: 0))`. The system `TabView` handles its own.

**Reduced motion:** instant.

**Never:** a fill that arrives before or after the text colour changes.

---

## 31. Nav hover underline

**Purpose and tier:** spatial cue on desktop navigation, pointer only.

**Values:** one underline element moves with `translateX` and `scaleX` (width 1px, origin left) to the hovered link over 260ms `ease-out`, and back to the current page when the pointer leaves the nav.

**Web:**
```js
const to = a => { ul.style.transform = `translateX(${a.offsetLeft + 10}px) scaleX(${a.offsetWidth - 20})`; };
links.forEach(a => { a.addEventListener('pointerenter', e => e.pointerType === 'mouse' && to(a)); a.addEventListener('focus', () => to(a)); });
nav.addEventListener('pointerleave', () => to(current));
// .ul { width: 1px; transform-origin: 0 50%; transition: transform 260ms cubic-bezier(.23,1,.32,1) }
```

**Compose:** phones have no hover: the indicator follows selection, as in recipe 30.

**SwiftUI:** follow selection; on iPad use `.hoverEffect(.highlight)` on each link.

**Reduced motion:** the underline jumps.

**Never:** animating `left` and `width`.

---

## 32. Expandable search

**Purpose and tier:** spatial, occasional.

**Values:** the field is always mounted at full width and clipped to a circle; opening unclips it over 380ms `drawer`; the input fades in 120ms later and takes focus; Escape clears and closes; blur with no text closes.

**Web:**
```css
.search .surface { clip-path: inset(-2px 184px -2px -2px round 25px); transition: clip-path 380ms cubic-bezier(.32,.72,0,1); }
.search.open .surface { clip-path: inset(-2px -2px -2px -2px round 25px); }
.search input { opacity: 0; transition: opacity 150ms ease; }
.search.open input { opacity: 1; transition-delay: 120ms; }
```
(184px = full width 230px minus the 46px circle.) The toggle has `aria-expanded`.

**Compose:** native: M3 `SearchBar` / `DockedSearchBar` expands itself. Custom: `AnimatedContent(expanded)` with `Modifier.animateContentSize()` and `FocusRequester`.

**SwiftUI:** native: `.searchable(text:)` (iOS 26 can collapse search into the toolbar). Custom: `Capsule().matchedGeometryEffect` from icon to field, `@FocusState` to focus.

**Reduced motion:** opens instantly.

**Never:** animating `width` on every frame of typing.
