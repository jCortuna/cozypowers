# Surface recipes

Layers that open, morph, load and clear. Tokens are in [tokens.md](tokens.md).

---

## 5. Gooey plus reveal

**Purpose and tier:** delight on a create button with 2 to 4 actions, rare.

**Values:** blobs merge through a blur of about 9 to 10 plus an alpha threshold; options spring out to an arc 60 to 86px away, 50ms apart, with overshoot over 520ms; the plus rotates 135° into a close icon; icons sit outside the filtered layer so they stay sharp.

**Web:**
```html
<svg width="0" height="0"><filter id="goo"><feGaussianBlur in="SourceGraphic" stdDeviation="9" result="b"/>
  <feColorMatrix in="b" values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 20 -8" result="g"/><feBlend in="SourceGraphic" in2="g"/></filter></svg>
```
```css
.blobs { filter: url(#goo); }
.blob, .icon { transition: transform 520ms cubic-bezier(.34,1.45,.64,1); }
.open .o1 { transform: translate(-62px, -58px); } .open .o2 { transform: translate(0, -86px); transition-delay: 50ms; }
.open .o3 { transform: translate(62px, -58px); transition-delay: 100ms; }
```
Option buttons get `tabindex="-1"` while closed; the trigger has `aria-expanded`.

**Compose:** API 33+: `Modifier.graphicsLayer { renderEffect = RenderEffect.createChainEffect(alphaThreshold, RenderEffect.createBlurEffect(30f, 30f, Shader.TileMode.DECAL)).asComposeRenderEffect() }` on the blob layer, where `alphaThreshold` is a `RenderEffect.createRuntimeShaderEffect` with a small AGSL shader that keeps alpha above 0.5. Below API 33, a plain spring fan-out.

**SwiftUI:**
```swift
Canvas { ctx, size in
    ctx.addFilter(.alphaThreshold(min: 0.5, color: .accentColor))
    ctx.addFilter(.blur(radius: 10))
    ctx.drawLayer { layer in for id in blobIDs { if let s = ctx.resolveSymbol(id: id) { layer.draw(s, at: center) } } }
} symbols: { ForEach(blobIDs, id: \.self) { Circle().frame(width: 52, height: 52).offset(offsets[$0]).tag($0) } }
```
Draw the icons in a normal overlay, not inside the `Canvas`.

**Reduced motion:** options appear with a fade; no goo, no travel.

**Never:** text inside the filter; a large filtered area.

---

## 11. Input clear with dissolve

**Purpose and tier:** feedback on clearing a search or field, occasional.

**Values:** clear the real value at once; over it, each character of the old value fades, blurs 4px and drifts up to 12px with a 12ms stagger over 280ms; the clear button scales to 0.6 and fades; focus stays in the field.

**Web:**
```js
const text = input.value; input.value = ''; input.focus();
overlay.replaceChildren(...[...text].map(ch => Object.assign(document.createElement('span'), { textContent: ch })));
[...overlay.children].forEach((s, i) => s.animate([{ opacity: 1 },
  { opacity: 0, filter: 'blur(4px)', transform: `translate(${Math.random() * 8 - 4}px, ${-4 - Math.random() * 8}px)` }],
  { duration: 280, delay: i * 12, easing: 'cubic-bezier(.23,1,.32,1)', fill: 'forwards' }));
// overlay: same font, padding and white-space: pre as the input, pointer-events: none, aria-hidden
```

**Compose:** clear the `TextFieldState` immediately and draw the old text as a `Row` of characters overlaid on the field, each animating alpha, `Modifier.blur` (API 31+) and offset with staggered `delay(i * 12L)`.

**SwiftUI:** clear the binding and overlay an `HStack(spacing: 0)` of the old characters, each removed with `.transition(.blurReplace)` and `.animation(.easeOut(duration: 0.28).delay(Double(i) * 0.012))`; iOS 18 `TextRenderer` can do it inside one `Text`.

**Reduced motion:** instant clear.

**Never:** delaying the actual clear until the animation ends.

---

## 12. Skeleton loader and reveal

**Purpose and tier:** state while loading 300ms to 10s.

**Values:** skeleton mirrors the real layout exactly; shimmer is a gradient sweep 1.4s `linear`, paused offscreen; show the skeleton only after about 200ms and keep it at least about 500ms once shown; reveal by crossfading content in over 260ms `ease-out` with 45ms stagger and 4px blur to sharp.

**Web:**
```css
.skel { background: linear-gradient(100deg, var(--sk) 40%, var(--sk-hi) 50%, var(--sk) 60%) 0 0 / 300% 100%; animation: shim 1.4s linear infinite; }
@keyframes shim { from { background-position: 100% 0 } to { background-position: 0 0 } }
.real > * { opacity: 0; transform: translateY(6px); filter: blur(4px);
  transition: opacity 260ms, transform 260ms, filter 260ms; transition-timing-function: cubic-bezier(.23,1,.32,1); transition-delay: calc(var(--i) * 45ms); }
.loaded .real > * { opacity: 1; transform: none; filter: none; }
.loaded .skeleton { opacity: 0; transition: opacity 200ms ease; }
```
Stack skeleton and content in one grid cell so nothing shifts. Set `aria-busy="true"` on the region while loading.

**Compose:** shimmer as `Brush.linearGradient` whose start offset comes from `rememberInfiniteTransition().animateFloat(..., infiniteRepeatable(tween(1400, easing = LinearEasing)))`; reveal with `Crossfade(loaded)` or `AnimatedContent`.

**SwiftUI:**
```swift
content.redacted(reason: loading ? .placeholder : [])
    .overlay { if loading { ShimmerMask() } }
    .animation(.smooth(duration: 0.26), value: loading)
```

**Reduced motion:** static skeleton colour; plain fade in.

**Never:** a skeleton whose shape differs from the content; a skeleton that flashes for a 100ms load.

---

## 16. Dropdown menu morph

**Purpose and tier:** spatial continuity from trigger to menu, occasional.

**Values:** the trigger's own surface grows into the panel over 380ms `drawer` (or `spring-morph`); corner radius goes from 22 to 14px; items fade and settle from -4px, 70ms after the shape starts, 30ms apart.

**Web:** the panel is always the full menu, clipped to the button's size while closed:
```css
.menu { clip-path: inset(0 var(--cr) var(--cb) 0 round 22px); transition: clip-path 380ms cubic-bezier(.32,.72,0,1); }
.menu.open { clip-path: inset(0 0 0 0 round 14px); }
.menu li button { opacity: 0; transform: translateY(-4px); transition: opacity 160ms ease, transform 200ms cubic-bezier(.23,1,.32,1); }
.menu.open li button { opacity: 1; transform: none; transition-delay: calc(70ms + var(--i) * 30ms); }
```
Measure `--cr` and `--cb` (panel minus trigger size) with a `ResizeObserver`. Keep menu semantics, focus the first item on open, Escape and outside click close. Prefer an accessible menu primitive if the project has one.

**Compose:**
```kotlin
SharedTransitionLayout { AnimatedContent(expanded) { open ->
    if (!open) TriggerButton(Modifier.sharedBounds(rememberSharedContentState("menu"), this))
    else MenuPanel(Modifier.sharedBounds(rememberSharedContentState("menu"), this))
} }
```

**SwiftUI:** native on iOS 26: `Menu` morphs out of its button. Custom: `matchedGeometryEffect(id: "menu", in: ns)` on the button background and the panel background, under `.spring(duration: 0.35, bounce: 0)`.

**Reduced motion:** opens instantly.

**Never:** a centred scale on a trigger-anchored menu.

---

## 33. Accordion

**Purpose and tier:** spatial, occasional.

**Values:** height from 0 to the measured content height with opacity over 250ms `ease-out`; closing 200ms; the chevron turns 180°.

**Web:** in Chromium, CSS alone: `:root { interpolate-size: allow-keywords }` then transition `height` to `auto` (with `::details-content` for `<details>`). Everywhere else, measure:
```js
panel.hidden = false; const h = panel.scrollHeight;
panel.animate([{ height: '0px', opacity: 0 }, { height: h + 'px', opacity: 1 }], { duration: 250, easing: 'cubic-bezier(.23,1,.32,1)' });
// closing: animate h to 0 over 200ms, then hidden = true. Header button has aria-expanded and aria-controls.
```

**Compose:** native: `Column(Modifier.animateContentSize()) { ... }`, or `AnimatedVisibility(expanded, enter = expandVertically() + fadeIn(), exit = shrinkVertically() + fadeOut())`.

**SwiftUI:** native: `DisclosureGroup`. Custom: `if expanded { body.transition(.opacity.combined(with: .move(edge: .top))) }` under `withAnimation(.snappy)`.

**Reduced motion:** instant.

**Never:** animating the height of large lists; height for anything but accordions.

---

## 34. Modal from trigger

**Purpose and tier:** spatial, occasional. Suits small dialogs opened from a visible button; large modals stay centred.

**Values:** scale from 0.9 with the transform origin at the trigger's centre, opacity 0 to 1, 260ms `ease-out`; backdrop fades in step; exit to 0.94 over 160ms; focus returns to the trigger.

**Web:**
```js
dialog.showModal();
const b = trigger.getBoundingClientRect(), r = dialog.getBoundingClientRect();
dialog.style.transformOrigin = `${b.left + b.width / 2 - r.left}px ${b.top + b.height / 2 - r.top}px`;
dialog.animate([{ transform: 'scale(.9)', opacity: 0 }, { transform: 'scale(1)', opacity: 1 }], { duration: 260, easing: 'cubic-bezier(.23,1,.32,1)' });
dialog.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 260, pseudoElement: '::backdrop' });
// on 'cancel': preventDefault, play the exit, then close() and trigger.focus()
```

**Compose:** `AnimatedVisibility(enter = scaleIn(initialScale = 0.9f, transformOrigin = TransformOrigin(px, py)) + fadeIn())` inside a `Dialog` with its own window animation turned off, or `sharedBounds` from the trigger.

**SwiftUI:** iOS 18: `.sheet(isPresented:) { Detail().navigationTransition(.zoom(sourceID: "share", in: ns)) }` and `.matchedTransitionSource(id: "share", in: ns)` on the trigger.

**Reduced motion:** fade only.

**Never:** scale from 0; losing focus after close.

---

## 35. Bottom sheet

**Purpose and tier:** spatial, occasional.

**Values:** opens over 460ms `drawer`; follows the finger 1:1 downward and with 0.2 resistance upward; closes when dragged past 60px or released faster than 0.5px/ms; otherwise springs back; scrim fades over 300ms.

**Web:**
```js
sheet.addEventListener('pointerdown', e => { y0 = e.clientY; t0 = performance.now(); sheet.setPointerCapture(e.pointerId); sheet.style.transition = 'none'; });
sheet.addEventListener('pointermove', e => { dy = e.clientY - y0; sheet.style.transform = `translateY(${dy < 0 ? dy * .2 : dy}px)`; });
sheet.addEventListener('pointerup', () => { const v = dy / (performance.now() - t0); sheet.style.transition = ''; sheet.style.transform = ''; setOpen(!(dy > 60 || v > .5)); });
// .sheet { transform: translateY(105%); transition: transform 460ms cubic-bezier(.32,.72,0,1); touch-action: none } .sheet.open { transform: none }
```
The sheet is a dialog with a visible close control for keyboard and switch users.

**Compose:** native: `ModalBottomSheet(onDismissRequest, sheetState = rememberModalBottomSheetState())` has drag, fling and scrim built in. Custom: `AnchoredDraggable`.

**SwiftUI:** native: `.sheet(isPresented:) { Content().presentationDetents([.medium, .large]) }`. Custom drags use `value.predictedEndTranslation.height` to decide.

**Reduced motion:** no slide; appear and disappear with a fade.

**Never:** a sheet with no non-gesture way to close.

---

## 47. Grouped tooltips

**Purpose and tier:** explanation on icon toolbars, pointer and keyboard.

**Values:** the first tooltip waits 450ms, then scales from 0.97 and fades over 125ms; while one is open, and for 300ms after, neighbours open instantly with no animation; touch shows the tooltip on press for 1.2s.

**Web:**
```js
const enter = tt => { clearTimeout(wait); warm ? show(tt, true) : (wait = setTimeout(() => show(tt, false), 450)); };
const hide = () => { clearTimeout(wait); close(); clearTimeout(cool); cool = setTimeout(() => warm = false, 300); };
// show(tt, instant): tt.classList.toggle('instant', instant); tt.classList.add('show'); warm = true;
// .tip { transform: scale(.97); opacity: 0; transition: opacity 125ms, transform 125ms } .tip.show { transform: none; opacity: 1 } .tip.instant { transition: none }
```
Trigger on focus as well as hover; link with `aria-describedby`.

**Compose:** native: `TooltipBox(positionProvider = TooltipDefaults.rememberPlainTooltipPositionProvider(), tooltip = { PlainTooltip { Text(label) } }, state = rememberTooltipState()) { IconButton(...) }`: long-press on touch, hover with a pointer.

**SwiftUI:** `.help(label)` shows on pointer hover on iPad and Mac. iPhone has no tooltips: use a visible label or `.contextMenu`.

**Reduced motion:** no scale; fade or instant.

**Never:** a tooltip as the only label for an icon button; every tooltip waiting its full delay.
