# Algorithms, data structures and complexity

Every entry here is real code in this repo, with the file it lives in. The JavaScript is in `web/src/lib/` and is unit tested (`cd web && npm test`). The Python is the design pipeline in `tools/` and `design-system/`.

**Notation.**
- *n*: items (bag lines or products).
- *d*: digits.
- *f*: active filter groups.
- *v*: filter values shown.
- *s*: stages.
- *W×H*: image pixels.
- "avg" means average case for a hash table.

## Summary

| Problem | Approach | Time | Space | File |
|---|---|---|---|---|
| Bag add / update / remove | Hash map keyed by `product:size` (JS `Map`, insertion ordered) | O(1) avg lookup, plus O(n) immutable copy | O(n) | `web/src/lib/cart.js` |
| Bag count + subtotal | One pass | O(n) | O(1) | `cart.js` |
| Money maths | Integer cents, not float dollars | O(1) | O(1) | `money.js` |
| Card number check | Luhn checksum | O(d) | O(1) | `checkout.js` |
| Promo code | Hash map | O(1) avg | O(codes) | `checkout.js` |
| Order summary | One pass, fixed order of operations | O(n) | O(1) | `checkout.js` |
| Shop filters | Predicate per product, AND across groups, OR inside | O(n·f) | O(n) | `catalog.js` |
| Shop sort | Stable sort; position index in a `Map` for ties | O(n log n) | O(n) | `catalog.js` |
| Filter counts ("Tees (3)") | One pass with "skip own group" | O(n·(f + k)) | O(v) | `catalog.js` |
| Help search | AND of substrings | O(items·w·L) | O(1) | `catalog.js` |
| Rail: nearest card / snap | Division (cards are evenly spaced) | O(1) | O(1) | `rail.js` |
| Rail: fling distance | Geometric series closed form | O(1) | O(1) | `rail.js` |
| Delivery date | Business days by whole weeks + remainder | O(1) | O(1) | `orders.js` |
| Order status now | Binary search over sorted stage times | O(log s) | O(1) | `orders.js` |
| Track-order lookup | Composite-key hash map `NUMBER\|email` | O(1) avg | O(orders) | `orders.js` |
| Pull CSS rules out of a stylesheet | Brace-depth scan (a counter used as a stack) | O(length) | O(rules) | `design-system/build_ds.py` |
| Colour contrast (WCAG) | Relative luminance formula | O(1) per pair | O(1) | `design-system/build_tokens.py` |
| Ransom-note letters | Seeded PRNG + rejection sampling | O(letters), about 1.7 draws each | O(letters) | `tools/canvas/gifting.py` |
| Acid-wash texture | Multi-scale blurred noise, upsampled | O(W·H) | O(W·H) | `tools/imaging/flatlay.py` |
| Soft noise fields | FFT low-pass filter | O(N log N) | O(N) | `tools/imaging/fx.py` |
| Canvas → React compiler | Regex tokenizer + stack-based tree build, then a tree walk that emits JSX | O(template size) | O(depth + nodes) | `tools/web/dc2react.py` |
| CSS scoping | Brace-depth rule split; prefix every selector | O(stylesheet size) | O(rules) | `tools/web/dc2react.py` |
| Canvas link → route | One regex match + hash-map lookup | O(1) | O(routes) | `web/src/dc/routes.js` |
| Server pricing | Merge duplicate lines in a dict keyed by variant id | O(n) | O(n) | `api/shop/pricing.py` |
| Rate limiting | Fixed-window counter per IP in the cache | O(1) | O(clients) | `api/shop/views.py` |
| Pay exactly once | Row lock (`SELECT … FOR UPDATE`) + `stock_applied` flag | O(items) | O(1) | `api/shop/views.py` |
| Latest-wins async | Monotonic sequence number | O(1) | O(1) | `web/src/commerce/bridge.js` |

---

## 1. The bag is a hash map that remembers order
**Problem.** Adding the same tee in the same size twice should raise the quantity to 2, not add a second line. The bag must list items in the order they were added.

**Approach.** A JavaScript `Map` keyed by `"sig-tee:L"`. A `Map` is a hash table that also keeps insertion order (like Java's `LinkedHashMap`), so `get`, `set` and `delete` are O(1) on average and iteration still follows the order items were added. The key makes duplicate lines impossible by construction.

**Immutability.** Every function returns a new `Map` (`new Map(bag)` copies in O(n)). React only re-renders when the reference changes, so mutating in place would leave the UI stale. O(n) per change is the price; with a bag of a few lines it is nothing.

**Honest comparison.** The canvas prototype used an array and `findIndex`, which is O(n) per add. With n ≤ 10 there is no speed difference you could measure. The `Map` is there for correctness (uniqueness) and clarity, not speed.

## 2. Money is whole cents
`0.1 + 0.2` is `0.30000000000000004` in JavaScript, because binary floating point cannot store 0.1 exactly. Adding prices as floats drifts by fractions of a cent and breaks equality checks. Storing cents as integers makes every sum exact; dollars appear only in `formatCents()`. Percentages use basis points (`825` = 8.25%) and round once, at the end: `percentOf(5000, 825) = 413` cents.

## 3. Luhn checksum (card numbers)
Walk the digits right to left and double every second digit; if a doubled digit is over 9, subtract 9. The total must be a multiple of 10. One pass is O(d) time and O(1) space.

**Why it catches every single-digit typo.** The "double, minus 9 if over 9" step maps 0–9 to 0,2,4,6,8,1,3,5,7,9. That is a permutation, so changing any one digit changes the total by a non-zero amount below 10, and the total stops being a multiple of 10. The test checks all 144 one-digit typos of a test card.

## 4. Order totals: the order of operations matters
The rules, in order:
1. Subtract the discount from the subtotal.
2. Decide free shipping on the discounted amount.
3. Charge tax on the discounted amount, not on shipping.
4. Add tax only once there is a state and ZIP.

The test catches a bag of $104 with `DROP01`: it drops to $93.60, so it does **not** get free shipping. Getting this order wrong gives away shipping or overcharges tax. One pass over the lines: O(n).

## 5. Shop: filter, then stable sort
- **Filter:** each product is tested against each active group (category, size, colour, sale). Groups are combined with AND, and values inside one group with OR. That is O(n·f).
- **Sort:** `Array.prototype.sort` has been stable since ES2019, so equal prices keep catalogue order. That is O(n log n).
- **A bug-shaped trap the port removes:** the canvas "New" sort calls `order.indexOf(id)` *inside* the comparator. `indexOf` is O(n), and the comparator runs O(n log n) times, so the sort is O(n² log n).
  - With 2 products it is invisible.
  - With 2,000 products it is about 44 million steps.
  - The port builds a position `Map` once, in O(n), and each comparison becomes O(1).

## 6. Filter counts in one pass
The number next to each filter ("Coffee (2)") must answer: *how many products would match if I also ticked this?* So it applies every **other** group's filter, but not its own.
- **Naive** (what the canvas does): for each of the v values, filter all n products again. That is O(v·n·f).
- **One pass:** for each product, test each group once with that group skipped, then add 1 to every value the product carries in that group. That is O(n·(f + k)), where k is the number of facet values one product has.

**Proof it's right:** `facetCountsNaive` stays in the code as the reference. The test generates 300 random catalogues and filter sets from a seeded generator (mulberry32) and checks both give identical counts. This is property-based testing in miniature: when the fast and the obvious versions agree on hundreds of random inputs, the fast one is very likely right, and a failing seed can be replayed.

## 7. Help search
Every word typed must appear in the question or answer, in any order and any case. Each item costs O(w·L), which is fine for a few dozen FAQs. At thousands of articles the move is an **inverted index** (word → items), built once, so a query intersects a few short lists instead of scanning every article.

## 8. Product rail motion
- **Nearest card.** Cards are evenly spaced (step = 330 px card + 12 px gap), so the nearest card is `round(scrollLeft / step)`: O(1). With uneven card widths this would become a binary search over card edges: O(log n).
- **Paging.** The ‹ › buttons move by (cards in view − 1), so one card stays visible for context.
- **Easing.** `1 − (1 − p)^4` (ease-out quart). Duration grows with distance and is capped at 950 ms.
- **Drag velocity.** Smoothed with an exponential moving average (`0.75·latest + 0.25·previous`), so one jittery pointer event doesn't fling the rail.
- **Inertia.** After a drag, speed is multiplied by 0.93 every frame until it drops below 0.7. Simulating this is O(frames). The closed form is a geometric series:
  - frames: k = ⌈log(stop/v₀) / log(decay)⌉
  - distance: v₀·decay·(1 − decayᵏ) / (1 − decay)

  Both are O(1). The test checks that the simulation and the formula agree for 158 starting speeds. The formula lets the rail know where a fling will land before it animates.
- **Frame budget.** Scroll events can fire faster than the screen refreshes. The rail does its work at most once per animation frame (`requestAnimationFrame`), works out the new state, and calls `setState` only if something visible changed (with a small tolerance on progress). That keeps React from re-rendering 120 times a second for nothing.

## 9. Delivery dates in O(1)
"Delivered in 5 business days" means skipping weekends. The canvas loops one day at a time, which is O(n). The port does whole weeks with arithmetic (5 business days = 7 calendar days) and walks at most 4 more days, so it is O(1) for any n.

**The edge case:** counting from a Saturday or Sunday has to behave like counting from the Friday before. Without that, Saturday + 5 lands a weekend late. The test compares the fast version with the loop for 14 start days × n = 0…60. When the weekend fix is removed on purpose, the test fails at "Sat Dec 05 2026 + 5".

**Not handled yet:** public holidays. That would need a sorted holiday list and a binary search to count the holidays in a range.

## 10. Order status by binary search
Stage times (Confirmed, Packed, Shipped, Delivered) are sorted, so "which stage are we in" is the last time ≤ now: an upper-bound binary search, O(log s). With 4 stages a loop is just as good. The search is the right pattern for a carrier's scan history, which can have dozens of events. The test checks it against a linear scan on 1,000 times.

## 11. Order lookup needs both keys
Orders are indexed by `"FC-48213|you@email.com"` in a hash map, so lookup is O(1). Requiring **both** keys is the security point: knowing someone's order number alone shows nothing. In production the same rule runs on the server (`GET /api/orders/lookup`), rate limited.

## 12. Design pipeline (Python)
- **CSS rule extraction.** The Design System previews copy the exact CSS rules from the site's generators. `rules()` scans the stylesheet once and tracks brace depth: depth goes up on `{` and down on `}`, and a rule ends when depth returns to 0. That handles nested blocks like `@keyframes`, works like a stack, and runs in O(length). A regex can't match nested braces reliably.
- **WCAG contrast.**
  1. Convert sRGB to linear light.
  2. Compute relative luminance L = 0.2126R + 0.7152G + 0.0722B.
  3. Contrast = (L₁ + 0.05)/(L₂ + 0.05).

  Semi-transparent colours are composited over their background first. `build_tokens.py` checks 22 promised text/background pairs and fails the build if one drops below 4.5:1 (or 3:1 for large text and focus rings).
- **Ransom-note letters.** Each letter picks a paper colour and a typeface at random, but never the same colour or typeface as the previous letter. It redraws until both differ (rejection sampling). Acceptance probability is 4/5 × 3/4 = 0.6, so it takes 1/0.6 ≈ 1.7 draws on average: O(1) expected per letter. The generator is **seeded** per tag, so the same tag renders identically on every build. That is why CI can check the whole canvas byte for byte.
- **Torn edges.** `poly()` makes a ragged `clip-path` polygon by jittering evenly spaced points along each edge, O(points).

## 13. Image tools (Python, numpy)
- **Diptych split.** A photo of the front and back side by side is cut at the middle and each half is cropped to 4:5 from the top. Slicing is O(W·H).
- **Backdrop extension.** For the odd-sized photo, I widened the grey backdrop. I fitted a smooth gradient to the edge pixels, using only low-saturation pixels so skin tones didn't streak it, then filled the new margins with the fit: O(sampled pixels + new pixels). This was a one-off script during the photo swap and is not in the repo.
- **Acid-wash texture.** Random noise blurred at three scales and blended. The coarse layers are made at 1/6 resolution and upscaled, so blurring them costs 1/36 of full size. Total O(W·H).
- **Soft noise via FFT.** `pnoise()` low-pass filters white noise in the frequency domain: FFT, multiply by a Gaussian, inverse FFT. That is O(N log N) whatever the blur radius, where a direct convolution would be O(N·r²).

## 14. The canvas → React compiler (`tools/web/dc2react.py`)
**Problem.** Turn 34 machine-generated HTML templates with `{{holes}}`, `<sc-for>` loops and `<sc-if>` conditions into React components that render the same DOM.

**Approach: a small compiler.**
1. **Tokenize.** One regex finds tags and comments; whatever lies between them is text. This works because the templates are machine-generated: attributes are always double-quoted and every tag is closed. Case is preserved, which matters for SVG (`viewBox`, `feTurbulence`) and for React event names (`onPointerMove`).
2. **Build the tree with a stack.** An opening tag is pushed, and a closing tag pops back to its match. Void tags (`img`, `input`) are never pushed. That is O(n) for n characters, the same idea as matching brackets.
3. **Emit JSX by walking the tree.**
   - Holes become expressions: `{{name}}` → `v.name`, and `{{it.ref}}` stays `it?.ref` inside a loop over `it`.
   - Attributes are mapped to React names: `class` → `className`, `stroke-width` → `strokeWidth`, `style` text → an object.
   - `sc-for` becomes `.map()` with index keys, and `sc-if` becomes a ternary, exactly as the canvas runtime does.
   - Each emission is O(1) per node, so the whole pass is O(n).
4. **Scope the CSS.** Each component's styles are prefixed with `[data-dc="Name"]`, so two components that both define `.btn1` can't clash. The rules are split with the same brace-depth scan as section 12, O(stylesheet).

**Why not a real HTML parser?** HTML parsers lowercase attribute names (`viewBox` → `viewbox`, `onPointerMove` → `onpointermove`). That breaks SVG and React. The input is known and regular, so a case-preserving tokenizer is simpler and exact.

**Verification:** every page is rendered in a real browser at both widths with no console errors, and a scripted shopper buys a product end to end.

## 15. Server-side money and safety
- **Pricing never trusts the browser.** `quote()` looks up every variant and merges duplicate lines in a dict keyed by variant id: O(n) for n lines. It then applies the same order of operations as the client (section 4), in integer cents. A test sends `price: 0.01` and checks it's ignored.
- **Rate limiting.** A fixed-window counter per IP in the cache (`add` sets it to 1 if missing; `incr` counts), O(1) per request.
  - Order lookups are limited to 20 an hour, so order numbers can't be brute-forced against emails.
  - Checkout, signup and contact have their own limits.
  - *Trade-off:* fixed windows allow a burst at a window edge. A sliding window or token bucket would smooth that, at more cost per request.
- **Paying exactly once.** Stripe retries webhooks, and the return page also asks. `mark_paid()` locks the order row (`SELECT … FOR UPDATE`) and checks a `stock_applied` flag inside one transaction. However many times it runs, stock is taken once. That's *idempotency*: same input, same effect, no matter how often it runs. The test fires the webhook three times and checks stock dropped by one.
- **Latest wins in the browser.** Changing the promo code re-creates the Stripe session. If two requests overlap, a sequence number makes the older response a no-op when it arrives, so the page never shows a stale session. O(1).
