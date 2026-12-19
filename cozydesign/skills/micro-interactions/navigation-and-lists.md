# Navigation and list recipes

Screens that change, lists that move, and content that scrolls. Tokens are in [tokens.md](tokens.md).

---

## 36. Shared element transition

**Purpose and tier:** continuity when a thumbnail opens into a detail view, occasional (every open of that item).

**Values:** the element keeps one identity across both states; it morphs position and size over 420ms on the drawer curve `cubic-bezier(.32,.72,0,1)`; surrounding content cross-fades at 200 to 250ms; back mirrors forward; it must stay interruptible.

**Web:**
```js
function open(card) {
  card.style.viewTransitionName = 'hero';
  if (!document.startViewTransition) { render(detail); return; }     // fallback: instant swap
  const t = document.startViewTransition(() => { card.style.viewTransitionName = ''; render(detail); detailImg.style.viewTransitionName = 'hero'; });
  t.finished.then(() => { detailImg.style.viewTransitionName = ''; });
}
```
```css
::view-transition-group(hero) { animation-duration: 420ms; animation-timing-function: cubic-bezier(.32,.72,0,1); }
::view-transition-old(root), ::view-transition-new(root) { animation-duration: 220ms; }
```
Only one element may hold a given `view-transition-name` at a time. Same-document View Transitions are Baseline (October 2025); for multi-page sites use `@view-transition { navigation: auto; }` where supported.

**Compose:**
```kotlin
SharedTransitionLayout {
    AnimatedContent(selected, label = "hero") { item ->
        if (item == null) Grid(onOpen = { selected = it }, scope = this@SharedTransitionLayout, anim = this)
        else Detail(item, scope = this@SharedTransitionLayout, anim = this)
    }
}
// on both sides:
Modifier.sharedElement(rememberSharedContentState("img-${item.id}"), animatedVisibilityScope = anim,
    boundsTransform = { _, _ -> spring(dampingRatio = 1f, stiffness = 247f) })
```
Use `sharedBounds` instead of `sharedElement` when the two sides have different content (a card becoming a page).

**SwiftUI:** for navigation (iOS 18+):
```swift
NavigationLink(value: item) { Thumb(item).matchedTransitionSource(id: item.id, in: ns) }
.navigationDestination(for: Item.self) { Detail($0).navigationTransition(.zoom(sourceID: $0.id, in: ns)) }
```
Within one view, `matchedGeometryEffect(id:in:)` with `withAnimation(.spring(duration: 0.4))`.

**Reduced motion:** cross-fade only at 150 to 200ms; no travel or scale.

**Never:** two elements with the same transition name at once; a morph that blocks the back gesture.

---

## 37. Page transition

**Purpose and tier:** hierarchy between screens: forward pushes in, back pops out; frequent.

**Values:** the new screen slides in from 100%; the old screen drifts to −25% and dims to opacity 0.4; 340ms ease-in-out `cubic-bezier(.77,0,.175,1)`; back is the exact mirror. Tabs and peers cross-fade instead of sliding.

**Web:**
```css
@keyframes in-r  { from { transform: translateX(100%); } }
@keyframes out-l { to   { transform: translateX(-25%); opacity: .4; } }
::view-transition-new(root) { animation: 340ms cubic-bezier(.77,0,.175,1) both in-r; }
::view-transition-old(root) { animation: 340ms cubic-bezier(.77,0,.175,1) both out-l; }
html.back::view-transition-new(root) { animation-name: in-l; }   /* mirror keyframes for back */
html.back::view-transition-old(root) { animation-name: out-r; }
```
Toggle `html.back` before calling `document.startViewTransition`. Move focus to the new screen's heading after it lands.

**Compose:** Navigation Compose:
```kotlin
composable<Detail>(
    enterTransition = { slideIntoContainer(SlideDirection.Start, tween(340, easing = CubicBezierEasing(.77f, 0f, .175f, 1f))) },
    exitTransition = { slideOutOfContainer(SlideDirection.Start, tween(340), targetOffset = { it / 4 }) + fadeOut(targetAlpha = .4f) },
    popEnterTransition = { slideIntoContainer(SlideDirection.End, tween(340), initialOffset = { it / 4 }) },
    popExitTransition = { slideOutOfContainer(SlideDirection.End, tween(340)) })
```
Android 14+ predictive back: keep the system back animation; do not fight it with a custom one.

**SwiftUI:** `NavigationStack` already does this, with an interruptible edge swipe. Do not replace it. For a custom flow use `.transition(.asymmetric(insertion: .move(edge: .trailing), removal: .offset(x: -80).combined(with: .opacity)))`.

**Reduced motion:** cross-fade at 200ms.

**Never:** a slide for tab switches; a page transition over 400ms; losing focus position.

---

## 38. Theme reveal

**Purpose and tier:** delight on a light or dark switch, rare.

**Values:** a circle grows from the tap point with `clip-path: circle()`; the final radius is the distance to the farthest corner, `Math.hypot(max(x, w − x), max(y, h − y))`; 550ms ease-in-out.

**Web:**
```js
async function toggleTheme(e) {
  const x = e.clientX, y = e.clientY, r = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
  if (!document.startViewTransition || matchMedia('(prefers-reduced-motion: reduce)').matches) { flip(); return; }
  await document.startViewTransition(flip).ready;
  document.documentElement.animate({ clipPath: [`circle(0 at ${x}px ${y}px)`, `circle(${r}px at ${x}px ${y}px)`] },
    { duration: 550, easing: 'cubic-bezier(.77,0,.175,1)', pseudoElement: '::view-transition-new(root)' });
}
```
```css
::view-transition-old(root), ::view-transition-new(root) { animation: none; mix-blend-mode: normal; }
```

**Compose:** capture the old theme with `rememberGraphicsLayer()` + `layer.record { drawContent() }`, switch the theme, then draw the old layer clipped by an inverse circle (`clipPath(Path().apply { addOval(...) }, ClipOp.Difference)`) whose radius animates with `Animatable` over 550ms.

**SwiftUI:** snapshot the old screen with `ImageRenderer` (or a window snapshot in UIKit), place it over the new theme, and mask it with a growing `Circle().frame(width: r * 2)` positioned at the tap point, inverted with `.mask { Rectangle().overlay(Circle().blendMode(.destinationOut)) }`, over 0.55s.

**Reduced motion:** instant swap, or a 150ms cross-fade.

**Never:** a reveal on automatic theme change (system follows); a reveal on every page load.

---

## 39. List reorder (FLIP)

**Purpose and tier:** shows where items went after a sort, filter or drag; occasional.

**Values:** measure First, apply the change, measure Last, Invert with a transform, Play to zero; 420ms `cubic-bezier(.34,1.25,.64,1)` (slight overshoot); 15ms stagger; new items fade in, removed items fade and collapse.

**Web:**
```js
const first = new Map([...list.children].map(el => [el.dataset.id, el.getBoundingClientRect()]));
applySort();
[...list.children].forEach((el, i) => {
  const f = first.get(el.dataset.id); if (!f) return;
  const l = el.getBoundingClientRect(), dx = f.left - l.left, dy = f.top - l.top;
  if (dx || dy) el.animate([{ transform: `translate(${dx}px, ${dy}px)` }, { transform: 'none' }],
    { duration: 420, delay: i * 15, easing: 'cubic-bezier(.34,1.25,.64,1)' });
});
```
Or give each item a `view-transition-name` and wrap `applySort` in `document.startViewTransition`.

**Compose:** in `LazyColumn`, key every item and add `Modifier.animateItem(placementSpec = spring(dampingRatio = .8f, stiffness = 247f))`. For non-lazy layouts, `Modifier.animateBounds` (Compose 1.8+ inside a `LookaheadScope`).

**SwiftUI:** stable `id`s in `ForEach` plus `withAnimation(.spring(duration: 0.4, bounce: 0.15)) { items.sort(...) }`. `List` animates moves on its own.

**Reduced motion:** items move instantly; a 150ms fade on new items is fine.

**Never:** index keys (everything "moves"); animating hundreds of rows at once (cap the stagger).

---

## 41. Pull to refresh

**Purpose and tier:** feedback for a manual refresh, occasional.

**Values:** pull distance = min(90, drag × 0.5) (rubber band); spinner rotation = pull × 4°; refresh triggers past 55 to 60px, with a haptic tick at the threshold; on release, settle to the loading height with a spring, then back to 0 when done.

**Web:** native pull to refresh is the browser's; for an in-app scroller:
```js
let y0, pull = 0;
scroller.addEventListener('pointerdown', e => { if (scroller.scrollTop === 0) y0 = e.clientY; });
scroller.addEventListener('pointermove', e => { if (y0 == null) return;
  pull = Math.min(90, Math.max(0, (e.clientY - y0) * .5));
  content.style.transform = `translateY(${pull}px)`; spinner.style.transform = `rotate(${pull * 4}deg)`; });
scroller.addEventListener('pointerup', async () => { y0 = null;
  content.style.transition = 'transform 400ms cubic-bezier(.32,.72,0,1)';
  if (pull > 58) { content.style.transform = 'translateY(48px)'; await refresh(); }
  content.style.transform = ''; pull = 0; });
```
Set `overscroll-behavior-y: contain` on the scroller so the browser's own gesture does not fire too. Always offer a refresh button as well.

**Compose:** `PullToRefreshBox(isRefreshing = loading, onRefresh = { scope.launch { reload() } }) { LazyColumn { ... } }` (Material 3). Customise the indicator with `state` and `PullToRefreshDefaults.Indicator`.

**SwiftUI:** `.refreshable { await reload() }` on a `List` or `ScrollView`. Do not rebuild it.

**Reduced motion:** keep the indicator, drop the rubber band overshoot.

**Never:** pull to refresh as the only way to refresh; triggering on a tiny pull.

---

## 45. Carousel with parallax

**Purpose and tier:** depth in a swipeable gallery, occasional.

**Values:** scroll snapping per card; inside each card the image moves at a fraction of the scroll: translateX(−offset × 28px), where offset is the card's distance from centre in card widths (−1 to 1); the image is scaled 1.15 so its edges never show.

**Web:**
```css
.track { display: flex; overflow-x: auto; scroll-snap-type: x mandatory; gap: 12px; }
.card  { flex: 0 0 80%; scroll-snap-align: center; overflow: hidden; }
.card img { scale: 1.15; animation: px linear both; animation-timeline: view(inline); }
@keyframes px { from { translate: 28px 0; } to { translate: -28px 0; } }
```
Scroll-driven animations are Baseline (Chrome 115, Safari 26, Firefox 159). Without them, compute the offset in a `scroll` listener inside `requestAnimationFrame`. Keep prev and next buttons.

**Compose:**
```kotlin
HorizontalPager(state, contentPadding = PaddingValues(horizontal = 40.dp), pageSpacing = 12.dp) { page ->
    val offset = (state.currentPage - page) + state.currentPageOffsetFraction
    Image(..., modifier = Modifier.graphicsLayer { translationX = offset * 28.dp.toPx(); scaleX = 1.15f; scaleY = 1.15f })
}
```

**SwiftUI:** `ScrollView(.horizontal)` + `.scrollTargetBehavior(.viewAligned)` + `.scrollTransition { content, phase in content.offset(x: phase.value * -28) }` on the image (iOS 17+).

**Reduced motion:** no parallax; snapping stays.

**Never:** autoplay without pause; parallax on text.

---

## 46. Marquee

**Purpose and tier:** ambient motion for logos or a ticker, rare.

**Values:** duplicate the strip once and translate the pair by −50% so it loops seamlessly; 16s linear, infinite; slow to 25% on hover or focus; fade the edges with a mask.

**Web:**
```css
.marquee { overflow: hidden; mask-image: linear-gradient(90deg, transparent, #000 10%, #000 90%, transparent); }
.strip   { display: flex; width: max-content; animation: mq 16s linear infinite; }
@keyframes mq { to { transform: translateX(-50%); } }
@media (prefers-reduced-motion: reduce) { .strip { animation: none; } .marquee { overflow-x: auto; } }
```
```js
const a = strip.getAnimations()[0];
marquee.addEventListener('pointerenter', () => a.updatePlaybackRate(.25));
marquee.addEventListener('pointerleave', () => a.updatePlaybackRate(1));
```
Mark the duplicate copy `aria-hidden="true"`. WCAG 2.2.2 requires a pause control for motion longer than 5 seconds.

**Compose:** `Text(..., maxLines = 1, modifier = Modifier.basicMarquee(iterations = Int.MAX_VALUE, velocity = 40.dp))`. `basicMarquee` does not honour the animator scale, so pass `iterations = 0` when reduce motion is on (see [tokens.md](tokens.md)).

**SwiftUI:** `TimelineView(.animation)` driving an offset of `(t * speed).truncatingRemainder(dividingBy: stripWidth)` over two copies of the strip; stop when `accessibilityReduceMotion` is true.

**Reduced motion:** stop; let the user scroll the strip by hand.

**Never:** a marquee for important text; no pause control.
