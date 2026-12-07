# What broke, why, and how it was fixed

The important failures from building FILTHY CASUAL, grouped by stage of the software life cycle. Each entry has the same four parts:
- **Broke:** what was seen.
- **Cause:** the root cause, not the symptom.
- **Fix:** what changed.
- **Lesson:** what I do differently now.

Small cosmetic tweaks are left out. The day-by-day design history is in [`../process/design-log.md`](../process/design-log.md).

---

## 1. Requirements: building the right thing

### 1.1 The site looked "AI-made"
- **Broke:** The founder's review: every section shouted the theme. There were puns everywhere, typewriter font everywhere, and "filthy" on every block.
- **Cause:** No rule said how much brand was enough, so every section got the maximum.
- **Fix:** A written "less is more" rule set:
  - one loud move per section;
  - "filthy" once per page, in the hero;
  - Courier only on tags;
  - CTAs that name the thing ("Shop Drop 01", not "Explore the collection").
- **Lesson:** Taste is a requirement. Writing it down ([`design-rules.md`](../brand/design-rules.md)) turned vague feedback ("looks AI") into rules a reviewer can check.

### 1.2 Copying a competitor's structure
- **Broke:** The first category section used a big brand's concepts and wording ("Gifts for him / her", a student-discount banner).
- **Cause:** "What do good e-commerce sites do?" became "what does one specific site do?".
- **Fix:** Rebuilt the sections around FILTHY CASUAL's own meaning: gym to street, the collections, limited drops.
- **Lesson:** "Never copy another brand" is a hard requirement. Check structure and copy, not only visuals.

### 1.3 The shop showed products that don't exist
- **Broke:** Rails and the shop grid listed placeholder products (a women's line, a gym set) that weren't being made.
- **Cause:** Placeholder data that looked finished was never removed.
- **Fix:** The catalogue is only what exists: Signature Tee (4 colours) and Signature Cutoff (5 colours). Women's is a "coming soon" tile.
- **Lesson:** Placeholder data that looks real is a lie waiting to ship. Real data, or a loud placeholder stamp.

### 1.4 Product claims we couldn't prove
- **Risk:** The supplier listing gives a shipping weight for a 3-pack, which is easy to misquote as fabric weight (GSM).
- **Fix:** Claims come only from the real blank's listing: "100% cotton", "runs a little small", "true to size". No GSM until it is measured.
- **Lesson:** Product copy is a contract with the buyer.

---

## 2. Design: deciding how it works

### 2.1 Copies of components drifted apart
- **Broke:** The Home page held its own copies of the navbar and hero. A fix to one didn't reach the other.
- **Cause:** Duplicated markup.
- **Fix:** Shared pieces became real components (rails, footer, product detail), imported everywhere. The navbar and hero copies on Home are rebuilt by script from one source, never edited by hand.
- **Lesson:** One component, many uses. A look-alike is a future bug.

### 2.2 Fixed-height boards clipped content
- **Broke:** Opening the product page's accordions pushed content past the board's bottom edge, where it was cut off.
- **Cause:** Canvas artboards have a fixed height; the content grew.
- **Fix:** Measured the open state and raised the board heights (desktop 1180, mobile 1770).
- **Lesson:** Design for the largest state (everything open, longest name, error showing), not the resting one.

---

## 3. Implementation: bugs in the code

### 3.1 Forms that never submitted
- **Broke:** Checkout, the promo code, footer signup, contact and track-order did nothing when submitted.
- **Cause:** The canvas runs pages in a sandboxed iframe without `allow-forms`, so the browser blocks form submission and the `submit` event never fires.
- **Fix:** Buttons are `type="button"` with an `onClick`, plus an Enter-key handler on the inputs, so keyboard users still submit with Enter.
- **Lesson:** Know the runtime's sandbox. Don't depend on one browser event when two explicit handlers are safer.

### 3.2 Click handlers that "forgot" what they were attached to
- **Broke:** Tabs and FAQ items sometimes ignored clicks after a re-render.
- **Cause:** `data()`, `faq()` and `topics()` built **new** arrays (and new handler functions) on every render, so the identities the template had bound to kept changing.
- **Fix:** Build the lists once and cache them on the component.
- **Lesson:** Referential stability. In React-style code, a value recreated on every render is a different value.

### 3.3 A text field overflowed its column on mobile
- **Broke:** The promo-code input pushed past the edge of the order summary on a 390 px screen.
- **Cause:** Grid and flex items default to `min-width: auto`, so they refuse to shrink below their content.
- **Fix:** `grid-template-columns: minmax(0, 1fr) auto` and `min-width: 0` on the item.
- **Lesson:** The classic CSS overflow cause. Reach for `minmax(0, 1fr)` first.

### 3.4 A deleted animation during a rewrite
- **Broke:** After rewriting the 404 page (blood drip removed, "pink eye" added), the eyelid stopped blinking.
- **Cause:** The `@keyframes nfBlink` block was deleted along with the drip styles.
- **Fix:** Re-added it, and now look at the page after every rewrite.
- **Lesson:** Large edits need a regression check, even for "just CSS".

### 3.5 Edit scripts that failed silently
- **Broke:** A patch script's search text didn't match (the file had changed), so the change was skipped without anyone noticing.
- **Fix:** Every scripted edit asserts that its anchor text exists before writing. A wrong anchor stops loudly.
- **Lesson:** Fail fast. A crash you see beats a skip you don't.

### 3.6 Business days landed a weekend late
- **Broke:** The faster delivery-date function (whole weeks plus remainder) gave the wrong date when the order was placed on a weekend.
- **Cause:** Jumping whole weeks from a Saturday lands on a Saturday. Counting from a weekend has to behave like counting from the Friday before.
- **Fix:** Start weekend counts from that Friday ([`web/src/lib/orders.js`](../../web/src/lib/orders.js)).
- **Proof:** The test compares the fast version with the slow loop for every start day and n = 0…60. With the fix removed on purpose, it fails at `Sat Dec 05 2026 + 5`.
- **Lesson:** When you optimise, keep the slow version as the test oracle.

---

## 4. Testing and verification: proving it works

### 4.1 Automated clicks didn't reach the page
- **Broke:** Playwright's `locator.click()` timed out on elements inside the canvas.
- **Cause:** The page runs inside the canvas's nested frames, and Playwright's pointer-based click didn't land on the element.
- **Fix:** Run `element.click()` inside the frame with `evaluate`, which fires the same handlers.
- **Lesson:** Test through the layer the user actually hits, and know when a tool's assumptions don't hold.

### 4.2 The preview refused a 2 MB page
- **Broke:** The product page 404'd in the local preview.
- **Cause:** The preview inlines product images as base64 data URIs. Ten full-size photos made the file over 2 MB, past the viewer's limit.
- **Fix:** Downscale inlined images in the preview step only (`tools/canvas/preview_prep.py`). The real site keeps full-size images.
- **Lesson:** Test fixtures have budgets too. Keep the test environment close to production, but not heavier.

### 4.3 "Done" means looked at
Every change ended with a full-page screenshot in the real viewer, desktop and mobile. That caught the clipped accordions, the missing blink and invisible help-card text (parchment on parchment).

**Lesson:** A visual definition of done catches what unit tests can't.

### 4.4 Design System previews: white cards and dead scripts
- **Broke:** First publish of the Design System. The previews showed a white background, and the interactive ones (sizes, swatches, wishlist) didn't respond.
- **Cause:**
  - The host page overrides the preview's `body` background.
  - Previews only get permission to run scripts when the system ships a component bundle.
- **Fix:**
  - Paint the dark ground on the preview's own wrapper.
  - Add a small `bundle.js` of shared behaviours (single-choice groups, toggles) that the previews call.
- **Lesson:** Read the host's contract (what it loads, what it allows) before assuming your page runs as written.

---

## 5. Release: shipping changes safely

### 5.1 Overwriting someone else's edit
- **Risk:** Publishing a canvas file from an older local copy would silently undo edits the founder made in the browser.
- **Fix:**
  - Before every publish, compare each live file's sha256 with the local copy.
  - Publish with `base_version`, so the server rejects the change if the live version moved since I last read it.
- **Lesson:** That is optimistic concurrency control, the same idea as a database row version or a Git push being rejected when you're behind.

### 5.2 Upload limits
- **Broke:** Uploading 14 new product images in one call was refused.
- **Cause:** The asset API accepts at most 10 files per call.
- **Fix:** Split into batches.
- **Lesson:** Read the API's limits first. Batching is part of the design, not an afterthought.

### 5.3 A build that only worked on one machine
- **Broke:** The build scripts had absolute paths (`/home/claude/...`), so they ran only in the original workspace.
- **Fix:** Paths are now relative to each script.
- **Proof:** Rebuilding the whole canvas from a fresh copy of the repo produces byte-identical files. CI repeats that check on every push.
- **Lesson:** Reproducible builds. If the output can't be rebuilt from the repo, the repo isn't the source of truth.

---

## 6. Maintenance: images and assets

| Broke | Cause | Fix |
|---|---|---|
| Cutoff silhouette looked like a boxy tee | Armhole points too straight | Scooped the armhole control points (`kind='tank'`) |
| Pale halo around garments placed on new backgrounds | The renderer baked in its own background, so edges carried it | `render()` can return RGBA, giving clean alpha edges |
| Streaks in the widened photo backdrop | Skin pixels got into the edge colour samples | Sample only low-saturation pixels before fitting the gradient |
| Blue cutoff render looked cyan | Base colour too light before the wash | Darker base, RGB (34, 64, 134) |

---

## 7. Phase 2: building the real store

### 7.1 The Stripe library changed shape (caught by tests before any real payment)
- **Broke:** The webhook handler crashed with `'get' is a dict method, but a Session is not a dict`.
- **Cause:** Stripe's Python library v17 no longer lets its objects be read like dictionaries; older examples (and my first version) used `session.get("metadata")`.
- **Fix:** One `plain()` helper turns Stripe objects into ordinary dicts before any field is read (`api/shop/views.py`).
- **Lesson:** Tests with realistic payloads found an API change that reading docs didn't. Without them, the first real customer's payment would have been taken but never marked paid.

### 7.2 Whitespace that the browser and the canvas treat differently
- **Risk:** Converting HTML to JSX changes how whitespace between tags renders, which can shift inline buttons by a few pixels.
- **Cause:** JSX drops whitespace with newlines; HTML collapses it to one space. The canvas runtime has its own rule: whitespace-only text is dropped unless it contains a space character.
- **Fix:** The compiler copies the canvas rule exactly, found by reading the canvas runtime's text-node function.
- **Lesson:** When porting, match the old system's actual behaviour, not what you assume it is. Read the source.

### 7.3 Scaling the page without breaking fixed elements
- **Risk:** The first idea, `transform: scale()`, makes any `position: fixed` element inside the page position against the page instead of the window. Drawers and toasts would scroll away.
- **Fix:** CSS `zoom` instead. It scales layout without creating a containing block, and it's supported in every current browser.
- **Lesson:** Two CSS properties can look the same and behave differently in exactly the case that matters.

### 7.4 Quick add sent a product id without a colour
- **Broke:** Bag items added from a rail or the shop grid carried `sig-tee` (no colour); items from the product page carried `sig-tee-black`.
- **Fix:** The server resolves both: a bare product id means its first colour, the same one the card shows. Matching uses the longest product slug first, so a future `sig-tee-long` can't be misread as `sig-tee` + colour `long`.
- **Lesson:** Find every caller of an API before deciding its input format.

### 7.5 A contact form that could fail silently
- **Risk:** Once the form posts to the API, a network or server error would leave the button looking idle with no message.
- **Fix:** On failure the button reads "Couldn't send. Try again" and the draft stays.
- **Lesson:** Every remote call needs a visible failure state; the canvas never needed one because nothing could fail.

### 7.6 Two sessions from one page in development
- **Broke:** In development, React's StrictMode mounts components twice on purpose, so the checkout created two Stripe sessions (two pending orders).
- **Fix:** A sequence number in the bridge: only the newest session start is kept, and older ones are discarded when they resolve. Abandoned pending orders are cancelled when Stripe's `checkout.session.expired` webhook arrives.
- **Lesson:** StrictMode's double mount is a feature. It surfaces code that isn't safe to run twice.

### 7.7 Sizing for real screens (founder review, Dec 2026)
- **Broke:** The desktop page was zoomed up to 1.25× on wide screens, so on a 1920 px monitor it looked "zoomed in". Shrinking it left the 1440 px design floating in empty dark space.
- **Fix:** The sizing rules moved into a pure, tested function (`web/src/lib/stage.js`, 5 tests). Desktop now renders at 0.69×, about the original seen at 55% browser zoom. Phones render at 0.75×. The function also returns `bleed`/`off`, the gap between the page and the screen edge. CSS uses them to stretch the navbar, hero, rails and footer to the edges while the content stays aligned.
- **Lesson:** "Make it smaller" and "make it fill the screen" pull against each other with a fixed-width design. Full-width bands plus centred content is how to get both without redesigning every page.

### 7.8 A z-index that hid the headline
- **Broke:** After the hero was stretched, the "DROP 01" headline disappeared on desktop.
- **Cause:** I added `z-index: 1` to the hero to layer it over a new backdrop. That created a new stacking context, and the headline's `mask-image` (the worn-ink effect) stopped rendering inside it in Chrome.
- **Fix:** Removed the z-index. The backdrop already sat behind the hero by source order. I found it by toggling one rule at a time in the live page.
- **Lesson:** When something vanishes after a CSS change, bisect the new rules in the browser before guessing.

### 7.9 Pinning the navbar left the logo behind
- **Broke:** The navbar was made `position: fixed`, but the logo, its drip and the two tape strips are separate elements next to it, so they scrolled away (founder screenshot). The bag drawer was `absolute` too, so it opened at the top of the page, out of view if you had scrolled.
- **Fix:** All of the navbar's sibling elements are pinned too, shifted by `--off` so they line up with the centred page. The bag is fixed at full screen height (`100vh / zoom`). Overscroll bounce and sideways scroll are off (`overscroll-behavior: none`, `overflow-x: clip`).
- **Lesson:** "Pin the header" means pinning every element that looks like the header, not just the one with the header's name.
