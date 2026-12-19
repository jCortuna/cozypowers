# Hover and card recipes

Pointer-led depth, card piles and reveals. Hover never carries meaning on touch: give every effect here a tap or focus equivalent, or let it simply not happen on touch. Tokens are in [tokens.md](tokens.md).

---

## 1. 3D tilt card

**Purpose and tier:** depth on a featured card, rare (one or two per page).

**Values:** perspective 900px; rotate at most 8° on each axis, rotateY = 16 × (px − 0.5), rotateX = −16 × (py − 0.5), with px and py the pointer position from 0 to 1; smooth with lerp 0.12 per frame; a radial-gradient glare follows the pointer at 15 to 25% opacity; on leave, settle to flat over 400 to 600ms.

**Web:**
```js
let tx = 0, ty = 0, cx = 0, cy = 0, raf;
card.addEventListener('pointermove', e => { const r = card.getBoundingClientRect();
  const px = (e.clientX - r.left) / r.width, py = (e.clientY - r.top) / r.height;
  tx = 16 * (px - .5); ty = -16 * (py - .5);
  card.style.setProperty('--gx', px * 100 + '%'); card.style.setProperty('--gy', py * 100 + '%');
  raf ??= requestAnimationFrame(loop); });
card.addEventListener('pointerleave', () => { tx = ty = 0; });
function loop() { cx += (tx - cx) * .12; cy += (ty - cy) * .12;
  card.style.transform = `perspective(900px) rotateX(${cy}deg) rotateY(${cx}deg)`;
  raf = Math.abs(tx - cx) + Math.abs(ty - cy) > .01 ? requestAnimationFrame(loop) : null; }
```
```css
.card::after { content: ''; position: absolute; inset: 0; border-radius: inherit; pointer-events: none;
  background: radial-gradient(circle at var(--gx) var(--gy), rgb(255 255 255 / .2), transparent 60%); }
@media (hover: none), (prefers-reduced-motion: reduce) { .card { transform: none !important; } }
```

**Compose:** pointer only (desktop, ChromeOS, stylus hover): `Modifier.pointerInput(Unit) { awaitPointerEventScope { ... PointerEventType.Move ... } }` feeding two `Animatable`s, then `graphicsLayer { rotationX = ry; rotationY = rx; cameraDistance = 12 * density }`. On phones, a tilt from the gyroscope is possible but rarely worth the battery.

**SwiftUI:** iPadOS and macOS pointer: `.onContinuousHover { phase in ... }` sets the target angles; `.rotation3DEffect(.degrees(rx), axis: (0, 1, 0), perspective: 0.5)` with `.animation(.spring(duration: 0.5), value: rx)`. visionOS: use `.hoverEffect()` instead.

**Reduced motion:** flat card; glare off.

**Never:** tilt on a card with text the user must read; more than 8°.

---

## 8. Avatar group

**Purpose and tier:** reveals who is in a stack of people, occasional.

**Values:** avatars overlap by −12px with a 2px ring in the surface colour; on group hover the stack spreads by 7px × index; the hovered avatar lifts −4px and scales 1.06 and shows a name tooltip; 200 to 250ms ease-out.

**Web:**
```css
.group { display: flex; }
.av { margin-left: -12px; box-shadow: 0 0 0 2px var(--surface); transition: transform 220ms cubic-bezier(.23,1,.32,1); }
.group:hover .av, .group:focus-within .av { transform: translateX(calc(var(--i) * 7px)); }
.group .av:hover, .group .av:focus-visible { transform: translateX(calc(var(--i) * 7px)) translateY(-4px) scale(1.06); z-index: 1; }
```
Each avatar is a focusable link or button with an accessible name; the tooltip is a real tooltip (`aria-describedby`), not a title attribute.

**Compose:** a `Row(horizontalArrangement = Arrangement.spacedBy((-12).dp))` where each avatar's `offset` and `scale` come from `animateDpAsState` / `animateFloatAsState` keyed on hover (`collectIsHoveredAsState`) or press; names in `TooltipBox` with `rememberTooltipState()`. On touch, tap opens a sheet listing everyone.

**SwiftUI:** `HStack(spacing: -12)` with `.offset(x: spread ? CGFloat(i) * 7 : 0)` and `.onHover`; on iPhone, tap opens a list. `.help(name)` gives the pointer tooltip on iPadOS and macOS.

**Reduced motion:** no spread; tooltip appears without lift.

**Never:** names only on hover; more than five avatars before a "+N" chip.

---

## 9. Card stack

**Purpose and tier:** a pile that fans out to invite a look, occasional.

**Values:** at rest each card sits translateY(i × −10px) scale(1 − i × 0.06); on hover or focus it fans to translateY(i × −36px) rotate(−2° × i) scale(1 − 0.03 × i); 420ms `cubic-bezier(.34,1.45,.64,1)` with 30ms stagger.

**Web:**
```css
.stack .c { transform: translateY(calc(var(--i) * -10px)) scale(calc(1 - var(--i) * .06));
  transition: transform 420ms cubic-bezier(.34,1.45,.64,1); transition-delay: calc(var(--i) * 30ms); }
.stack:hover .c, .stack:focus-within .c {
  transform: translateY(calc(var(--i) * -36px)) rotate(calc(var(--i) * -2deg)) scale(calc(1 - var(--i) * .03)); }
```
Put the front card last in the DOM, or set `z-index: calc(10 - var(--i))`.

**Compose:** a `Box` of cards, each with `graphicsLayer { translationY = ...; rotationZ = ...; scaleX = scaleY = ... }` driven by `animateFloatAsState(if (open) ... else ..., spring(dampingRatio = .6f, stiffness = 247f))`; `open` toggles on tap.

**SwiftUI:** `ZStack { ForEach(cards.indices.reversed(), id: \.self) { i in Card().offset(y: CGFloat(i) * (open ? -36 : -10)).rotationEffect(.degrees(open ? -2 * Double(i) : 0)).scaleEffect(1 - CGFloat(i) * (open ? 0.03 : 0.06)).animation(.spring(duration: 0.42, bounce: 0.4).delay(Double(i) * 0.03), value: open) } }`, toggled by tap.

**Reduced motion:** no fan; tap opens the list directly.

**Never:** content only reachable through the fan; more than four cards.

---

## 19. Learn more arrow

**Purpose and tier:** points forward on a text link, frequent.

**Values:** on hover the arrow's stem draws in with scaleX 0 → 1 from the left and the chevron moves +3px; an underline grows with background-size 0 → 100%; 200 to 220ms ease-out.

**Web:**
```html
<a class="more" href="/pricing">Learn more <svg viewBox="0 0 16 16" aria-hidden="true">
  <path class="stem" d="M2 8h10"/><path class="chev" d="M8 4l4 4-4 4"/></svg></a>
```
```css
.more { background: linear-gradient(currentColor 0 0) 0 100% / 0 1px no-repeat; transition: background-size 220ms cubic-bezier(.23,1,.32,1); }
.more:hover, .more:focus-visible { background-size: 100% 1px; }
.more .stem { transform: scaleX(0); transform-origin: 2px 8px; transition: transform 200ms cubic-bezier(.23,1,.32,1); }
.more .chev { transition: transform 200ms cubic-bezier(.23,1,.32,1); }
.more:hover .stem, .more:focus-visible .stem { transform: scaleX(1); }
.more:hover .chev, .more:focus-visible .chev { transform: translateX(3px); }
```
The link text names the destination ("Learn more about pricing") for screen readers.

**Compose:** on press (`collectIsPressedAsState`) or hover, `animateDpAsState(if (active) 3.dp else 0.dp)` offsets the `Icons.AutoMirrored.Filled.ArrowForward`; underline drawn with `drawBehind` and an animated width fraction.

**SwiftUI:** `Label` with `Image(systemName: "arrow.right")` and `.offset(x: hovering ? 3 : 0)` plus `.onHover`; on iPhone there is no hover, so the static arrow is enough.

**Reduced motion:** colour change only.

**Never:** an arrow that moves on its own in a loop.

---

## 40. Swipe deck

**Purpose and tier:** fast decisions on a stack of cards, frequent within that feature.

**Values:** the top card follows the finger; rotate = dx / 20 degrees; it flies out past 90px or above 0.6px/ms velocity; otherwise it springs back; the next card rises from scale 0.95 to 1 as the top one leaves. Always offer buttons that do the same.

**Web:**
```js
let x0, dx = 0, t0;
top.addEventListener('pointerdown', e => { x0 = e.clientX; t0 = e.timeStamp; top.setPointerCapture(e.pointerId); top.style.transition = 'none'; });
top.addEventListener('pointermove', e => { if (x0 == null) return; dx = e.clientX - x0;
  top.style.transform = `translateX(${dx}px) rotate(${dx / 20}deg)`; next.style.scale = .95 + Math.min(1, Math.abs(dx) / 90) * .05; });
top.addEventListener('pointerup', e => { const v = Math.abs(dx) / (e.timeStamp - t0); x0 = null;
  top.style.transition = 'transform 400ms cubic-bezier(.32,.72,0,1)';
  if (Math.abs(dx) > 90 || v > .6) { top.style.transform = `translateX(${Math.sign(dx) * 140}%) rotate(${Math.sign(dx) * 20}deg)`; decide(dx > 0); }
  else { top.style.transform = ''; next.style.scale = .95; } dx = 0; });
```
Set `touch-action: pan-y` on the card so vertical scroll still works.

**Compose:** `Modifier.pointerInput(Unit) { detectDragGestures(onDragEnd = { ... }) { change, drag -> scope.launch { offset.snapTo(offset.value + drag.x) } } }` with `graphicsLayer { translationX = offset.value; rotationZ = offset.value / 20f }`; decide with a `VelocityTracker`, then `offset.animateTo(±width * 1.4f, spring())` or back to 0. Haptic `GestureThresholdActivate` when crossing 90px.

**SwiftUI:** `DragGesture().onChanged { dx = $0.translation.width }.onEnded { v in let fling = abs(v.predictedEndTranslation.width) > 300; if abs(dx) > 90 || fling { withAnimation(.spring(duration: 0.4)) { dx = sign(dx) * 600 }; decide() } else { withAnimation(.spring(duration: 0.4, bounce: 0.2)) { dx = 0 } } }` with `.rotationEffect(.degrees(dx / 20))` and `.sensoryFeedback(.impact, trigger: crossed)`.

**Reduced motion:** the card fades out instead of flying; buttons remain the main path.

**Never:** swipe as the only way to decide; no undo.

---

## 42. Card flip

**Purpose and tier:** reveals a back side (answer, details, settings), occasional.

**Values:** rotateY 0 → 180° over 620ms ease-in-out `cubic-bezier(.77,0,.175,1)`; perspective 800px; both faces have `backface-visibility: hidden`; the back is pre-rotated 180°.

**Web:**
```css
.flip { perspective: 800px; }
.flip .inner { display: grid; transform-style: preserve-3d; transition: transform 620ms cubic-bezier(.77,0,.175,1); }
.flip .face { grid-area: 1 / 1; backface-visibility: hidden; }
.flip .back { transform: rotateY(180deg); }
.flip.on .inner { transform: rotateY(180deg); }
```
The trigger is a button with `aria-pressed`; put `inert` on the hidden face so it cannot take focus.

**Compose:**
```kotlin
val r by animateFloatAsState(if (flipped) 180f else 0f, tween(620, easing = CubicBezierEasing(.77f, 0f, .175f, 1f)))
Box(Modifier.graphicsLayer { rotationY = r; cameraDistance = 12 * density }) {
    if (r <= 90f) Front() else Box(Modifier.graphicsLayer { rotationY = 180f }) { Back() }
}
```

**SwiftUI:** `.rotation3DEffect(.degrees(flipped ? 180 : 0), axis: (0, 1, 0), perspective: 0.6)` on a `ZStack` of the two faces, with `.opacity` of each face switching at 90° (or show front when the angle is under 90), animated with `.easeInOut(duration: 0.62)`.

**Reduced motion:** cross-fade between faces at 200ms.

**Never:** a flip for a plain state toggle; text that must be read mid-flip.

---

## 43. Spotlight border

**Purpose and tier:** a glow that follows the pointer along a card's edge, rare (feature grids).

**Values:** a radial-gradient 150px wide at the pointer, shown only on a 1.5px border via a mask; fades in over 200ms on enter, out on leave. Neighbouring cards can share one pointer position for a "torch" across the grid.

**Web:**
```css
.spot { position: relative; }
.spot::before { content: ''; position: absolute; inset: 0; border-radius: inherit; padding: 1.5px; opacity: 0;
  background: radial-gradient(150px circle at var(--x) var(--y), var(--accent), transparent 70%);
  mask: linear-gradient(#000 0 0) content-box exclude, linear-gradient(#000 0 0);
  transition: opacity 200ms; pointer-events: none; }
.spot:hover::before { opacity: 1; }
```
```js
grid.addEventListener('pointermove', e => { for (const c of grid.children) { const r = c.getBoundingClientRect();
  c.style.setProperty('--x', e.clientX - r.left + 'px'); c.style.setProperty('--y', e.clientY - r.top + 'px'); } });
```

**Compose:** pointer only: track hover position with `pointerInput` and draw `drawRoundRect(Brush.radialGradient(listOf(accent, Color.Transparent), center = pos, radius = 150.dp.toPx()), style = Stroke(1.5.dp.toPx()))` in `drawWithContent`.

**SwiftUI:** iPadOS and macOS: `.onContinuousHover` stores the location; `.overlay(RoundedRectangle(cornerRadius: r).strokeBorder(RadialGradient(colors: [.accentColor, .clear], center: UnitPoint(x: p.x / w, y: p.y / h), startRadius: 0, endRadius: 150), lineWidth: 1.5))`. On iPhone, skip it.

**Reduced motion:** a static accent border on hover.

**Never:** on touch screens; on every card in a long list.

---

## 44. Image reveal

**Purpose and tier:** editorial entrance for a hero or section image, rare (once per image, on first view).

**Values:** clip-path `inset(100% 0 0 0)` → `inset(0)` over 650ms ease-in-out `cubic-bezier(.77,0,.175,1)`; the image inside scales 1.14 → 1 over 900ms ease-out; triggered once when 20 to 30% visible.

**Web:**
```css
.reveal { clip-path: inset(100% 0 0 0); transition: clip-path 650ms cubic-bezier(.77,0,.175,1); overflow: hidden; }
.reveal img { scale: 1.14; transition: scale 900ms cubic-bezier(.23,1,.32,1); }
.reveal.in { clip-path: inset(0); } .reveal.in img { scale: 1; }
@media (prefers-reduced-motion: reduce) { .reveal, .reveal img { clip-path: none; scale: 1; transition: none; } }
```
```js
new IntersectionObserver((es, o) => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); o.unobserve(e.target); } }),
  { threshold: .25 }).observe(el);
```
Never hide an image that is the page's largest contentful paint behind this; reveal below the fold only.

**Compose:** when the item first becomes visible (`LaunchedEffect` keyed on visibility from `onGloballyPositioned` or `LazyListState`), animate a 0→1 fraction; draw with `Modifier.drawWithContent { clipRect(top = size.height * (1 - f)) { this@drawWithContent.drawContent() } }` and `graphicsLayer { scaleX = 1.14f - .14f * g; scaleY = scaleX }`.

**SwiftUI:** `.mask(alignment: .bottom) { Rectangle().frame(height: shown ? nil : 0) }` with `.scaleEffect(shown ? 1 : 1.14)`, set in `.onAppear` with `withAnimation(.easeInOut(duration: 0.65))` and a separate `.easeOut(duration: 0.9)` for the scale. iOS 17+: `.scrollTransition(.animated.threshold(.visible(0.25)))`.

**Reduced motion:** image is simply there; or a 200ms fade.

**Never:** replaying on every scroll; on the LCP image.
