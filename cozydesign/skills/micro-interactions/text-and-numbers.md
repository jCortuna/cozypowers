# Text and number recipes

Words and figures that change in place. Tokens are in [tokens.md](tokens.md).

---

## 2. Number roll (number pop-in)

**Purpose and tier:** state change for counters, prices, totals; occasional to frequent.

**Values:** only the digits that changed move; up on increase, down on decrease; each digit travels 100% of its own height inside a mask; 420ms `ease-out` (or `spring-ui`); tabular numerals so width never jitters; width eases when the digit count changes; separators from `Intl.NumberFormat`.

**Web:**
```js
// one .slot per character, each overflow:hidden with a vertical mask; for a changed slot:
const from = up ? '100%' : '-100%', to = up ? '-100%' : '100%';
next.animate([{ transform: `translateY(${from})`, opacity: 0 }, { transform: 'none', opacity: 1 }], { duration: 420, easing: 'cubic-bezier(.23,1,.32,1)' });
prev.animate([{ transform: 'none', opacity: 1 }, { transform: `translateY(${to})`, opacity: 0 }], { duration: 420, easing: 'cubic-bezier(.23,1,.32,1)', fill: 'forwards' }).onfinish = () => prev.remove();
// .num { font-variant-numeric: tabular-nums } ; the digits are aria-hidden, a visually hidden span holds the final value
```
The NumberFlow library does this well if the project already uses it.

**Compose:**
```kotlin
Row { formatted.forEachIndexed { i, ch ->
    AnimatedContent(ch, transitionSpec = {
        val up = newValue > oldValue // whole numbers, remembered outside; not the two chars
        (slideInVertically { if (up) it else -it } + fadeIn()) togetherWith (slideOutVertically { if (up) -it else it } + fadeOut())
    }, label = "digit$i") { Text("$it", style = style.copy(fontFeatureSettings = "tnum")) }
} }
```

**SwiftUI:** native:
```swift
Text(value, format: .number)
    .monospacedDigit()
    .contentTransition(.numericText(value: Double(value)))
    .animation(.snappy, value: value)
```

**Reduced motion:** crossfade the value (web, Compose), or rely on the system (SwiftUI adapts).

**Never:** rolling every digit when one changed; proportional digits.

---

## 3. Text state swap

**Purpose and tier:** feedback for a label that changes ("Copy" to "Copied", "Save" to "Saved").

**Values:** old label exits up 10px with 4px blur over 200ms; new label enters from 10px below over 260ms `ease-out`; button width eases over 260ms; revert after about 2s; announce the new state.

**Web:**
```js
const w0 = btn.offsetWidth; old.style.position = 'absolute'; label.append(next); const w1 = btn.offsetWidth;
btn.animate([{ width: w0 + 'px' }, { width: w1 + 'px' }], { duration: 260, easing: 'cubic-bezier(.23,1,.32,1)' });
next.animate([{ transform: 'translateY(10px)', opacity: 0, filter: 'blur(4px)' }, { transform: 'none', opacity: 1, filter: 'blur(0)' }], { duration: 260, easing: 'cubic-bezier(.23,1,.32,1)' });
old.animate([{ opacity: 1 }, { transform: 'translateY(-10px)', opacity: 0, filter: 'blur(4px)' }], { duration: 200, fill: 'forwards' }).onfinish = () => old.remove();
liveRegion.textContent = 'Link copied';
```
With Motion: `<AnimatePresence mode="popLayout" initial={false}><motion.span key={label} .../></AnimatePresence>` and `layout` on the button.

**Compose:**
```kotlin
Button(onClick = copy, modifier = Modifier.animateContentSize()) {
    AnimatedContent(label, transitionSpec = { (slideInVertically { it / 3 } + fadeIn()) togetherWith (slideOutVertically { -it / 3 } + fadeOut()) }) { Text(it) }
}
```

**SwiftUI:**
```swift
Button(action: copy) { Text(label).id(label).transition(.blurReplace) }
    .animation(.snappy, value: label)
    .sensoryFeedback(.success, trigger: copied)
```

**Reduced motion:** opacity crossfade only.

**Never:** a width that jumps; a swap with no announcement.

---

## 13. Text reveal

**Purpose and tier:** explanation or delight on a first view (hero, onboarding). Not for text people re-read daily.

**Values:** split into words (characters only for a short display line); each from opacity 0, y 10px, blur 6px to rest over 520ms `ease-out`; 65ms stagger; run once.

**Web:**
```js
el.setAttribute('aria-label', text);
el.innerHTML = text.split(' ').map((w, i) => `<span aria-hidden="true" style="--i:${i}">${w}</span>`).join(' ');
```
```css
.reveal span { display: inline-block; opacity: 0; transform: translateY(10px); filter: blur(6px);
  animation: rise 520ms cubic-bezier(.23,1,.32,1) forwards; animation-delay: calc(var(--i) * 65ms); }
@keyframes rise { to { opacity: 1; transform: none; filter: none; } }
```
Escape the text before building markup if it is not your own.

**Compose:** a `FlowRow` of words, each in `AnimatedVisibility(visible, enter = fadeIn(tween(520, delayMillis = i * 65)) + slideInVertically(tween(520, delayMillis = i * 65)) { it / 3 })`; add `Modifier.blur` on API 31+; set `contentDescription` on the row with the full sentence.

**SwiftUI:** iOS 18 `TextRenderer` with a custom `Transition` animates lines or glyphs of one `Text`, which keeps it accessible. Simpler: words with `.transition(.blurReplace)` and `.animation(.smooth.delay(Double(i) * 0.065), value: shown)`, wrapped in `.accessibilityElement(children: .combine)`.

**Reduced motion:** fade the whole block once.

**Never:** re-running on every scroll pass; splitting a paragraph into characters.

---

## 14. Shimmer text

**Purpose and tier:** state ("Thinking", "Generating") while waiting 1 to 30s.

**Values:** a light band sweeps through clipped text, 1.8s `linear` loop; base is the muted text colour, the band a few steps lighter; stops the moment the work ends.

**Web:**
```css
.shimmer { color: transparent; background: linear-gradient(90deg, var(--muted) 0 40%, var(--ink) 50%, var(--muted) 60% 100%) 0 0 / 250% 100%;
  -webkit-background-clip: text; background-clip: text; animation: sweep 1.8s linear infinite; }
@keyframes sweep { from { background-position: 100% 0 } to { background-position: 0 0 } }
```
Give the element `role="status"`.

**Compose:**
```kotlin
val x by rememberInfiniteTransition().animateFloat(-1f, 2f, infiniteRepeatable(tween(1800, easing = LinearEasing)))
Text("Thinking", style = TextStyle(brush = Brush.linearGradient(listOf(muted, ink, muted),
    start = Offset(x * widthPx, 0f), end = Offset((x + 0.5f) * widthPx, 0f))))
```

**SwiftUI:**
```swift
Text("Thinking").foregroundStyle(.secondary)
    .overlay { LinearGradient(colors: [.clear, .primary, .clear], startPoint: .leading, endPoint: .trailing)
        .offset(x: phase).mask(Text("Thinking")) }
    .onAppear { withAnimation(.linear(duration: 1.8).repeatForever(autoreverses: false)) { phase = 200 } }
```

**Reduced motion:** static muted text, or a slow opacity pulse.

**Never:** shimmer on body text; shimmer that keeps going after the result arrives.

---

## 15. Organic shimmer

**Purpose and tier:** delight while waiting, rare. A softer, living version of 14.

**Values:** each letter breathes opacity 0.28 to 1 with its own duration of 2.1 to 3s and a wave-shaped negative delay, `ease-in-out` alternate; colour shifts from muted to ink.

**Web:**
```js
el.innerHTML = [...text].map((ch, i) => {
  const t = 2.1 + 0.9 * Math.abs(Math.sin(i * 1.7)), d = -(Math.sin(i * .55) + 1) * 1.3;
  return `<span aria-hidden="true" style="--t:${t.toFixed(2)}s;--d:${d.toFixed(2)}s">${ch}</span>`;
}).join('');
```
```css
.organic span { display: inline-block; white-space: pre; animation: breathe var(--t) ease-in-out var(--d) infinite alternate; }
@keyframes breathe { from { opacity: .28 } to { opacity: 1 } }
```
`sibling-index()` can replace the inline delays where supported. Keep the full text in `aria-label`.

**Compose:** per character, `infiniteTransition.animateFloat(0.28f, 1f, infiniteRepeatable(tween(durationFor(i)), RepeatMode.Reverse, StartOffset(offsetFor(i))))` applied with `Modifier.alpha`.

**SwiftUI:** `TimelineView(.animation)` computing `0.64 + 0.36 * sin(t * speed(i) + Double(i))` per character in an `HStack(spacing: 0)`, or a `TextRenderer` (iOS 18).

**Reduced motion:** static text at about 75% opacity.

**Never:** more than one organic shimmer on screen.

---

## 50. Count-up stat

**Purpose and tier:** explanation on marketing or summary screens, once.

**Values:** counts from 0 when 60% visible, 1.2s ease-out cubic (`1 - (1 - p)^3`), tabular numerals, locale formatting; final value available to assistive tech from the start.

**Web:**
```js
const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { io.disconnect(); run(); } }, { threshold: .6 });
function run() { const t0 = performance.now();
  const f = now => { const p = Math.min(1, (now - t0) / 1200), e = 1 - (1 - p) ** 3;
    el.textContent = Math.round(target * e).toLocaleString(); if (p < 1) requestAnimationFrame(f); };
  requestAnimationFrame(f); }
// el has aria-label with the final value
```

**Compose:**
```kotlin
var started by remember { mutableStateOf(false) }
val v by animateIntAsState(if (started) target else 0, tween(1200, easing = EaseOutCubic))
LaunchedEffect(Unit) { started = true } // or when the item becomes visible in a LazyColumn
Text(NumberFormat.getInstance().format(v), style = style.copy(fontFeatureSettings = "tnum"))
```

**SwiftUI:**
```swift
Text(shown, format: .number).monospacedDigit()
    .contentTransition(.numericText(value: Double(shown)))
    .onAppear { withAnimation(.easeOut(duration: 1.2)) { shown = target } }
```

**Reduced motion:** show the final number.

**Never:** counting again on every scroll; counting numbers people need to read precisely in a work tool.

---

## 51. SVG line drawing

**Purpose and tier:** explanation or delight for illustrations and logos, once.

**Values:** each stroke draws with `stroke-dashoffset` from 1 to 0 on `pathLength="1"`, 750ms `ease-in-out`, 250ms apart; triggered when half visible.

**Web:**
```js
paths.forEach((p, i) => p.animate([{ strokeDashoffset: 1 }, { strokeDashoffset: 0 }],
  { duration: 750, delay: i * 250, easing: 'cubic-bezier(.77,0,.175,1)', fill: 'both' }));
// CSS: path { stroke-dasharray: 1; stroke-dashoffset: 1 } ; each path has pathLength="1"
```

**Compose:** `PathMeasure.getSegment(0f, length * progress, out)` per path inside a `Canvas`, progress from staggered `Animatable`s; or an `AnimatedVectorDrawable` animating `trimPathEnd`.

**SwiftUI:**
```swift
ForEach(paths.indices, id: \.self) { i in
    paths[i].trim(from: 0, to: drawn ? 1 : 0).stroke(.primary, style: StrokeStyle(lineWidth: 2.2, lineCap: .round))
        .animation(.timingCurve(0.77, 0, 0.175, 1, duration: 0.75).delay(Double(i) * 0.25), value: drawn)
}
```
For SF Symbols on iOS 26, `.symbolEffect(.drawOn)`.

**Reduced motion:** show the finished drawing.

**Never:** drawing text glyph outlines that people need to read.

---

## 52. Streaming text

**Purpose and tier:** state for AI or live output.

**Values:** words arrive every 35 to 80ms; each new word un-blurs from 3px and fades in over 220ms; a caret pulses opacity 1 to 0.15 over 900ms `ease-in-out` alternate; the caret disappears when done.

**Web:**
```css
.stream .w { animation: wf 220ms cubic-bezier(.23,1,.32,1) both; }
@keyframes wf { from { opacity: 0; filter: blur(3px) } to { opacity: 1; filter: none } }
.stream .caret { animation: cb 900ms ease-in-out infinite alternate; }
@keyframes cb { from { opacity: 1 } to { opacity: .15 } }
```
Append words with `textContent`, never `innerHTML`. Keep the region `aria-live="off"` while streaming and announce the finished text once (`aria-busy` during).

**Compose:** append chunks to a `buildAnnotatedString`, fade only the newest chunk with an `Animatable` alpha (or `AnimatedContent` on the last word); caret from `rememberInfiniteTransition`.

**SwiftUI:** append in a `Task`; iOS 18 `TextRenderer` can fade new runs; otherwise `Text(output).contentTransition(.opacity)` with `.animation(.easeOut(duration: 0.22), value: output)`.

**Reduced motion:** words appear without fade; static caret.

**Never:** typing out text that already exists in full (it only slows the reader); announcing every word to a screen reader.
