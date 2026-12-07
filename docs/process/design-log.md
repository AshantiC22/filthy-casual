# FILTHY CASUAL — Website Design Log

Living record of each website section: what was decided, why, and where the design lives.
Design canvas: https://claude.ai/artifact/4tUax75RKwDb9QbK4YaTMw (each section has its own page; the combined page is "Home — Navbar + Hero + Gifting").

---

## 1. Navbar — FINAL: "The Watchers"
Canvas page: **Navbar — Final: The Watchers** (desktop + mobile)

- A torn parchment strip taped across the top of a black page, with the torn-paper logo taped on in the centre, hanging below the strip.
- **The logo stays still on hover** (the founder asked for it not to jump; the wobble was removed).
- Eyeballs stare out through ragged holes torn in the paper. They follow the cursor, blink, and go bloodshot (pupils widen) when the cursor is close.
- Wet, glossy blood pools in the sockets, runs down the paper, soaks into it as dried stains, and drips off the edge. The sockets bleed harder when the cursor is close. Blood also seeps out from under the logo.
- Nav links: Shop, Streetwear, Gym Wear, Collections, Universe (Soon), About. On hover a link twitches and blood runs down from under the word.
- Icons: search = magnifying glass with an eyeball lens; account = stitched head; cart = **mouth v2**: an illustrated glossy mouth.
  - **Look:** shaded lips with a cupid's bow, chapped lines and a wet shine; a dark throat and gums; individually shaped, slightly yellowed teeth, including a chipped incisor, a knocked-out tooth and a **gold fang grill** with a sparkle that twinkles.
  - **Count:** a silver lip ring holds a mustard tag showing the cart count.
  - **Idle:** blood drips from the corner, and the teeth chatter every few seconds.
  - **Hover:** the jaw drops and the upper lip snarls, strands of spit stretch between the teeth, the tongue licks, and the lip-ring tag swings.
  - **Click:** the mouth chomps shut.
- Removed at the founder's request: the scrolling announcement tape.
- Concept 01 (Torn Paper, with a full Shop dropdown menu and mobile menu) is kept for reference on its own page.

## 2. Hero — FINAL: "Drop 01" (model photos)
Canvas page: **Hero — Drop 01 (model)** (desktop 1440×900, mobile 390×844)

- The moldy plaster wall with the front and back shots of the model in the Signature Tee, a warm mustard glow behind him, drifting grime and a dark vignette.
- Copy: kicker **NEW IN**, headline **DROP 01: SIGNATURE TEE** (worn-paint mask), "Oversized black tee. 100% cotton. Too filthy to be ordinary." Buttons: **Shop now** (parchment, turns mustard on hover) and **Explore the collection** (outline).
- **Decision:** the founder rejected the "Street / Gym" split-personality poster art ("don't like it, keep the original") and brought this version back.

### Earlier hero versions (artwork kept in the canvas uploads)
- v1/v2 "The Breakout": a boarded window with the creature arms; then made filthy.
- v3: wall only.
- v5 "Street / Gym" split personality: the model turned into screen-print poster art, ripped down the middle (street side vs gym side in a compression top). Rejected.
- The scripts that generate all of this are kept.

## 3. Section 02 — Women's Wear / Men's Wear (two tiles)
Canvas page: **Section 02 — Women's / Men's Wear** (desktop 1440×741, mobile 390×762)

- **What it is:** the two-tile category row under the hero, based on the Gymshark reference. Header: kicker **HOLIDAY GIFTING**, headline **GIFT SOMETHING FILTHY.**, and a **Shop all gifts** link with a mustard underline. The tiles are **Women's Wear** and **Men's Wear**; each whole tile is a link.
- **Photos are PLACEHOLDERS.** They are the founder's Gymshark reference screenshot, cropped, with Gymshark's own labels painted out. They show Gymshark products and logos, so **they must be replaced with FILTHY CASUAL product shots before launch.** Match the 4:3 crop (936×707 or larger).
- **The button: the "ransom tag".**
  - A torn strip of aged parchment taped onto the photo with two bits of masking tape, with a coffee-ring stain.
  - The label is spelled out in cut-out ransom-note letters, one scrap per letter (mustard, crimson, bone, black, newsprint; Anton, Ultra, Courier Prime, Barlow Condensed), each tilted and torn differently, like the logo.
  - At the right end, an eyeball peers through a torn hole in the paper: mustard iris on Women's, crimson on Men's. When idle it is half-shut and blinks.
  - **Hover / keyboard focus:**
    - the tag lifts and tilts on a springy curve, and its shadow drops;
    - the letters twitch;
    - the eye snaps open, goes bloodshot, dilates and looks around;
    - wet blood wells out of the hole, runs over the paper edge and drips down the photo, with a stain soaking into the paper.
  - **Press:** the tag squashes flat against the photo.
  - Screen readers hear the plain label; the letters and eye are decorative.
- **Placeholder markers (on the design itself):** a red rubber-stamp **PLACEHOLDER — Swap for FC product shot** sits in the top-left corner of each tile, and a dashed red flag next to the heading reads **Placeholder section — replace photos + copy before launch**. Remove all of these when real shots and final copy are in.
- **Mobile:** the tiles are stacked full width, and the tag is scaled to 74%.
- **Earlier version (replaced):** our own rendered tiles (Rip Set on a barbell rack; Signature Tees cut from the model photos) with a plain torn-paper label.

## 4. Sections 03 + 04 — Gifts for him / Gifts for her (product rails, v2)
Canvas page: **Sections 03 + 04 — Gifts for him / her** (desktop 1440×660 each, mobile 390×534 each)

- **Rebuilt as one stateful, data-driven component** (`ProductRail.dc.html` on the canvas), because the founder said v1 looked AI and hard-coded.
  - The Gifts for him / Gifts for her boards and the Home page all import the same component and pass `collection` (him/her) and `layout` (desktop/mobile).
  - The products are a data array; the cards render from it.
  - All the UI is driven by state: wishlist, quick-add open, the "added" confirmation, the toast, scroll progress, the edges, and the visible count.
  - Lifecycle setup and cleanup: an observer for the reveal, an observer for resize, and timers and animation frames that are cleared on unmount.
- **Rail behaviour:**
  - **Arrows:** plain **‹ ›** chevrons in a thin ring. On hover the ring fills parchment and the chevron nudges; they press in when clicked. Each arrow fades out and disables at its end of the rail.
  - **Counter:** shows the visible range, e.g. "01–04 / 05".
  - **Paging:** an eased glide (ease-out quart, length based on distance), with snapping switched off while it animates.
  - **Drag:** mouse drag with velocity tracking and inertia, then it settles on the nearest card. A drag never fires a click.
  - **Keyboard:** the arrow keys scroll the rail when it has focus. Trackpad and touch use native scroll with snap.
  - **Progress and edges:** a progress bar sized to the visible share of the rail, plus edge fades that appear only when there is more to scroll that way.
  - **Reveal:** the cards rise in, staggered, the first time the rail comes into view.
- **Card behaviour:**
  - **Image zoom:** the photo zooms toward the cursor. The zoom is written straight to the element, so it does not re-render on every mouse move.
  - **Wishlist:** the heart toggles with a pop and a particle burst, and shows a "Saved … to wishlist" toast.
  - **Quick add:** a frosted dark panel slides up with the sizes. Sold-out sizes are struck through and disabled. Picking a size turns the panel into "Added to bag · Size M" with a countdown line, shows an "Added …" toast, and resets after 1.9s.
  - **Mobile:** a + button opens quick add, because touch has no hover.
- **Placeholders:**
  - The photos are Gymshark people.
  - The product names, prices and ratings are invented.
  - Each photo carries a small red PLACEHOLDER label, and the header carries a flag.
- **End card:** the moldy wall with the "SHOP ALL HIS / HERS" ransom tag, kept from v1.
- **Production React (hooks) version:** `website/components/ProductRail.jsx` in this project. It has the same behaviour, built with useState, useEffect, useRef and custom hooks (useRailMetrics, useReveal, useTimers), and uses the same class names as the canvas CSS.

## 5. Section 05 — Footer (final section)
Canvas page: **Section 05 — Footer** (desktop 1440×640, mobile 390×1320). One stateful component, `SiteFooter.dc.html`, with a `layout` prop; the boards and Home import it.

- **Look:** a parchment slab with a torn top edge, mirroring the navbar's paper strip so the page is bookended by paper. Ink-dark type, with crimson hovers where the link twitches, like the nav links.
- **Columns:**
  - **Help:** FAQ, Track your order, Delivery information, Returns policy, Make a return, Orders, Size guide, Contact us.
  - **My account:** Login, Register, Wishlist.
  - **Pages:** About us, Collections, Streetwear, Gym wear, The Rip Set, The Universe (SOON), Student discount, Refer a friend, Accessibility statement.
- **More about FILTHY CASUAL cards** (they lift and tilt on hover):
  - **The Basement — blog:** the logo, which tilts on hover.
  - **Students get an extra 12% off:** a % stamp that spins on hover.
  - **The Universe — coming soon:** a blinking eyeball that snaps open and looks around on hover, the same eye as the navbar.
- **"Get filthy first" email signup:** a real form with state. It checks the email address. A bad one gets a red border, a shake and a message. While sending, the button shows a spinner and is disabled. On success it shows "You're on the list — {email}, welcome to the basement." The send is a stand-in timer until a real email service is connected.
- **Bottom:**
  - payment methods as uniform ink chips, plain text with no brand logos: Visa, Mastercard, Amex, PayPal, Apple Pay, Klarna, Afterpay;
  - socials as text links with ↗: Instagram, TikTok, YouTube, X, Discord;
  - © line, Terms, Privacy, Cookie settings;
  - a "Back to top" button.
- **Mobile:** the email signup comes first, then the three cards as full-width rows, then Help / My account / Pages as accordions. Only one opens at a time, Help is open by default, and they animate smoothly. Then socials, payments and legal.
- **Placeholder:** a red flag marks the links, the student discount %, and the legal name and copy as still to confirm.

## 6. Home — full page (combined)
Canvas page: **Home — full page (combined)**. Desktop is 1440×3741; mobile is 390×4104.

- The Watchers navbar sits on top. The Drop 01 hero starts just below the paper strip (140px down on desktop, 110px on mobile), then come the Women's / Men's Wear tiles, Gifts for him, Gifts for her, and the footer. A soft dark fade blends the bottom of the hero into the next section.
- The combined page is a merged copy of the sections, so after changing any section, rebuild it (`hero_model.py` writes the hero, Section 02, the rails and both Home pages in one go).

## 7. Working store (bag, wishlist, signup), added without changing the visuals
The full Home page now behaves like a working shop. Engineering details are in `website/architecture.md`, and the production client store is `website/components/store.js`.

- **One store for the page:** the bag, the wishlist and the newsletter signup live in one place.
- **Data cycle:** load from the browser → render → change → save (250ms debounce) → sync across tabs.
- **Adding to the bag:** picking a size in either gift rail adds it. The navbar mouth **chomps**, its lip-ring tag shows the live count, and its label reads "Bag, N items".
- **Bag drawer:** clicking the mouth opens it.
  - **Look:** a torn-edge parchment panel sliding in over a dark scrim.
  - **Contents:** quantity − / +, Remove, a free-shipping progress bar ($100, placeholder), the subtotal and Checkout.
  - **Empty state:** "Your bag is starving."
  - **Behaviour:** Escape or a click outside closes it, and focus moves in on open and back to the mouth on close.
- **Shared wishlist:** hearts in both rails use the same list.
- **Remembered signup:** after signing up in the footer, it shows "You're on the list" after a reload too.
- **Shared components:** the rail and footer components now sit on their own canvas page.

## 8. "Less is more" pass (after the founder asked if it looks AI)
- **Copy:**
  - "Too filthy to be ordinary." now appears once, in the hero.
  - The other puns became plain words: "Gift something filthy" → **Holiday gifting** (kicker removed); "Get filthy first" → **Early access**; "No spam, just dirt" and "welcome to the basement" removed; "Your bag is starving / Feed it something filthy" → **Your bag is empty.**; the end-card note "the whole filthy lot" removed; the footer © line is now just "© 2026 FILTHY CASUAL"; "The Basement — blog" → **Blog**.
- **Typewriter font (Courier Prime):** now used only for tags (badges, payment chips, the SOON tag, the hero's NEW IN) and for placeholder stamps. Product details, ratings, counters, quick-add labels, footer copy, legal and the bag drawer text switched to Barlow Condensed.
- **Photo placeholders:**
  - **Hero:** the model shots have a red **PLACEHOLDER — Real photo shoot needed (model, front + back)** stamp on desktop and mobile.
  - **Women's / Men's Wear tiles:** stamped "Real photo needed".
  - **Gift rail product photos:** marked "Photo placeholder".
- **Unchanged:** the visuals the founder loves (navbar eyes, blood, mouth, ransom tags, hero layout, parchment footer).

## 9. Gymshark "gifting" replaced with FILTHY CASUAL's own meaning
The founder had copied the gifting idea from Gymshark, so it was swapped for the brand's own structure. "Casual" means clothes that go from the gym to the street, and the brand's collections are Gym, Street, Signature, Character and Limited Drops.

- **Section 02:** "Holiday gifting" → **GYM TO STREET.**, with a "Shop all" link. The Women's Wear / Men's Wear tiles stay.
- **Section 03:** "Gifts for him" → **GYM COLLECTION**. The end card's ransom tag now reads "SHOP ALL GYM".
- **Section 04:** "Gifts for her" → **THE RIP SET**, the women's training set. The products are the Rip Set Shelf Tank, Halter Bra, Baby Tee and Racer Tank. The end card's tag reads "SHOP THE SET".
- **Badges:** "Basement basics" → "Bestseller".
- **Footer:** Gymshark's "Students get an extra 12% off" card → **Limited drops**, with a crimson FC wax-seal icon taken from the brand's packaging direction; it tilts on hover. In the Pages list, "Student discount" → "Limited drops".

## 10. Applied the "premium site" playbook (from the founder's Reddit research)
- **Saved taste file:** `website/design-rules.md` records what the founder loved and rejected, the visual system, the "less is more" rules, motion and how we work. Every new section starts from it.
- **Copy:** the hero CTAs are now specific: "Shop Drop 01" and "See the back print" (the back graphic is the main attraction). They used to be "Shop now / Explore the collection". The buttons never wrap.
- **Motion (no libraries):**
  - **Tokens:** one easing family as CSS custom properties.
  - **Hero:** the copy rises in on load in a short stagger, and the model photos drift slower than the page as you scroll (parallax).
  - **Sections:** headers, tiles and footer blocks rise into place as they scroll into view. This uses CSS scroll-driven animations; browsers without support, or with reduced motion on, show the static page.
  - **Safety:** the entrance moves only, it doesn't fade, so a frozen or static capture never shows a hidden hero.
- **Checked visually:** a full-page screenshot was taken after the change, and nothing was left hidden.
- **Taken from the playbook:** taste rules, copy fixes, a design-lint mindset, CSS custom properties, observer and scroll-driven reveals, and screenshot checks.
- **Left out, because they fight this brand:** pill buttons, "bezel" cards, Tailwind/shadcn defaults, and 3D in the header.

## 11. Product page — Signature Tee
Canvas page: **Product page — Signature Tee**. It has the section on its own (desktop 1440×1110, mobile 390×1610) and the full page with the navbar, "Complete the look" rail and footer (desktop 1440×2550, mobile 390×3574).
One stateful component, `ProductDetail.dc.html` (prop: `layout`), wired to the page store.

- **Gallery:**
  - **Desktop:** a 2×2 grid. Model front and back on the moldy wall, then the tee laid flat (back, front) on a clean warm-grey ground.
  - **Zoom:** hovering zooms toward the cursor.
  - **Mobile:** a swipe carousel with progress dashes and a "1 / 4" counter.
  - **Placeholders:** every photo is stamped "Photo placeholder".
- **Info panel:**
  - NEW IN / DROP 01 tags, then the SIGNATURE TEE title, then "Oversized fit · Black".
  - Empty stars with "Be the first to review". No invented review counts.
  - Price ($26, placeholder) and a placeholder flag.
- **Size and colour:**
  - The colour swatch, then sizes S–3XL (3XL shown sold out) and the fit note "Between sizes? Go down one."
- **Add to bag:**
  - Without a size picked, the size row shakes and says "Pick a size first."
  - Otherwise: Adding (spinner), then **Added to bag**. The navbar mouth chomps and the bag count goes up. The wishlist heart is shared with the rails.
- **Size guide:** a parchment pop-up with a chest/length table that highlights the picked size. Escape and click-outside close it, and focus moves in and back. The measurements are placeholders: measure the real samples.
- **More detail:** free shipping and easy returns (placeholders). Fold-out sections for Details, Fit, Care and Shipping & returns, using only claims the brand doc supports (100% cotton, oversized, no GSM).
- **Below the product:** a **Complete the look** rail, which is the same ProductRail with a `title` prop, then the footer.
- **Links:** the hero's "Shop Drop 01" and "See the back print" now open this page in Play. The breadcrumb's Home goes back.
- **Checked visually:**
  - the full page renders;
  - no size gives the error;
  - picking L and adding updates the bag to "Bag, 1 item";
  - the size guide opens with L highlighted.

## 12. Shop page — all products
Canvas page: **Shop page — all products**. It has the grid on its own (desktop 1440×2590, mobile 390×1910) and the full page with the navbar and footer (desktop 1440×3370, mobile 390×3340).
One stateful component, `ShopGrid.dc.html` (prop: `layout`), wired to the page store.

- **Header:** the breadcrumb, a big Anton title and a one-line intro, both of which change with the collection.
  - All → "Everything we make, gym to street."
  - Gym → "Built to train in."
  - Street → "Built for everywhere else."
  - Signature → "The tee that started it."
  - The Rip Set → "The women's training set."
- **Collection tabs:** All, Gym, Street, Signature and The Rip Set, with live counts.
- **Filters:** a left sidebar on desktop; a bottom sheet on mobile, opened by a "Filter (n)" button and closed with a "Show N products" button.
  - **What you can filter by:** category checkboxes with counts, sizes (only sizes in stock count), colour swatches, and On sale.
  - **Counts stay honest:** each filter's counts reflect the other active filters.
- **Toolbar:** a live product count, removable chips for each active filter, Clear all, and Sort (Featured, Newest, Price low → high, high → low) using a real select.
- **Grid:** 3 columns on desktop and 2 on mobile, with the same product card as the rails (zoom, wishlist, quick add on desktop, toasts). Cards rise in as they scroll into view, and the grid settles after every filter change. When nothing matches, it says "Nothing matches that." with a Clear filters button.
- **Data:** 10 products. The Signature Tee links to its product page. The rail's "Signature Oversized Tee" was renamed **Oversized Pump Cover** so it doesn't clash with the real Signature Tee. Sizes are written the same way everywhere (XXL, never 2XL).
- **Links:**
  - The navbar's Shop, Streetwear, Gym Wear and Collections links (desktop) open the shop page, and the logo goes Home.
  - Section 02's "Shop all" and the rails' "View all" open it too.
- **Checked visually:**
  - All shows 10 products; the Gym tab shows 4.
  - Adding the Shorts filter shows 2, with a chip.
  - Price sort works.
  - The mobile filter sheet opens.

## 13. Signature Tee — straight flat-lays + colourways
- **Why the old flats looked crooked:** they were cut out of the AI model photos, so each tee kept the tilt and drape of the body it came off.
- **New flats:** rendered from a straight, mirrored outline, so the left and right halves match exactly. They show the real FC logo (big on the back, small on the chest), a ribbed collar, a back-neck tag, and a cotton texture with no repeating pattern. They sit on the same warm-grey ground. Script: `flatlay.py` (colours are one line each, so a new colourway takes seconds).
- **Colourways on the product page:** Black, Charcoal and Bone swatches are real buttons.
  - Picking one switches the gallery (with a small settle), the "Colour" label and the "Oversized fit · X" line.
  - The bag item carries the colour, so a Bone L and a Black L are separate lines.
  - The gallery always starts on the first photo of the new colour, and the mobile carousel goes back to the start.
- **Black** keeps the model front and back shots, plus the new straight flats.
- **Charcoal and Bone** only exist as renders. Their two on-body slots show **Real photo needed** tiles. They are colour concepts until the founder confirms the blanks exist with the supplier.
- **Shop card:** the Signature Tee now uses the straight black front flat.
- **Checked visually:** desktop and mobile; switching to Bone and Charcoal swaps the gallery and labels with no errors.

## 14. Checkout + order confirmed
Canvas page: **Checkout — bag → pay → order confirmed**. Checkout is desktop 1440×2250 and mobile 390×2410; Order confirmed is desktop 1440×1200 and mobile 390×2040.
Two stateful components, `Checkout.dc.html` and `OrderConfirmed.dc.html` (prop: `layout`), wired to the same browser store as the bag.

- **The flow:**
  - The bag drawer's **Checkout** button (on Home, product and shop pages) opens the checkout.
  - **Pay** opens the order-confirmed page.
  - "Keep shopping" goes back to the shop, and the logo goes Home.
- **Header:** no navbar, so nothing pulls people out of paying. The parchment strip and the taped logo stay so it still feels like the brand, with "Keep shopping" on the left and "Secure checkout" on the right.
- **Checkout, left column:**
  - **Express checkout:** Apple Pay / Google Pay / PayPal.
  - **01 Contact:** email, plus an early-access tick box. It's hidden if they're already on the list.
  - **02 Delivery:** US address with a state picker.
  - **03 Shipping:** Standard and Express cards, with Standard going free over $100.
  - **04 Payment:** Card / Klarna / Afterpay tabs. The card number formats as you type and shows the card brand.
  - **Pay button:** a big parchment "Pay $XX.XX".
  - **Errors:** shown in the label row in red, so the layout never jumps.
- **Checkout, right column:** the order summary as a torn-edge parchment receipt. It has the items with quantity badges, a promo code, the free-shipping bar, the totals and a big Anton total. On mobile it's a "Show order summary · $58.00" bar that drops the receipt down.
- **Order confirmed:**
  - **Headline:** "ORDER CONFIRMED.", with a thank-you line naming the email.
  - **Receipt:** the parchment receipt taped to the wall, tilted slightly. The crimson **FC wax seal** stamps onto its corner when the page opens. This is the page's one loud move, and it echoes the packaging (black mailer, parchment tissue, wax seal).
  - **Delivery:** the arrival window, and a 4-step timeline (Confirmed, Packed, Shipped, Delivered).
  - **Buttons:** Keep shopping and Track your order.
  - **Early access:** a one-tap early-access row for shoppers not yet signed up.
- **Copy stays plain:** no "filthy" puns. The slogan stays in the hero only.
- **Placeholders, all flagged on the page:**
  - shipping rates;
  - the tax rate;
  - the DROP01 demo code;
  - returns and shipping times.
  - **Sample data:** the sample bag and sample order are tagged as samples.
- **Engineering:** see `architecture.md` §5. In the real build the card fields are Stripe's own secure fields, styled to match this design.
- **Checked visually:**
  - **Empty pay:** shows 10 field errors and focuses Email.
  - **Filled form:** totals, the promo code and Illinois tax all work.
  - **Klarna tab:** shows 4 payments.
  - **Paying:** saves the order, empties the bag and opens the confirmed page.
  - **Mobile:** the summary dropdown works.

## 15. Small pages: Track your order, About, Size guide, Help, Contact, 404
Canvas page: **Small pages**, desktop and mobile, each with the Watchers navbar and the footer. The page components sit on the Shared components page.

- **Track your order:**
  - **Form:** order number and email.
  - **On this device:** a "Recent order on this device" one-tap.
  - **While waiting:** before tracking, the page explains each step and answers "Where's my order?".
  - **When found:** the form steps aside for a big status headline (ON ITS WAY.) and a 4-step progress bar that fills mustard.
  - **Updates and shipment:** an updates list, newest first, and a taped parchment shipment card with carrier, tracking, items and ship-to.
  - **Demo:** FC-48213 + you@email.com, or the order you just placed.
- **About:**
  - **Hero:** the slogan, used once on the page as the hero, with the back-print photo (stamped as a placeholder).
  - **What the name means:** three parchment cards, Grimy / Loud / Weird, from the brand doc's three meanings, plus "Casual keeps it wearable."
  - **Gym / Street:** outlined words that fill mustard on hover.
  - **Made properly:** tested before it's sold, prints that hold up, packed like a collectible.
  - **Teaser:** "The Universe — Soon". The character names stay private until they're final.
- **Size guide:**
  - **Tabs:** Tops / Shorts / The Rip Set, with an IN/CM switch.
  - **Diagram:** a parchment "how to measure" drawing whose red line follows the column you're on.
  - **Your size:** tap a size to keep it highlighted. It's saved on the device.
- **Help:**
  - **Finding answers:** search, topic chips with counts, and grouped questions in a one-open accordion.
  - **Links:** answers link to Track order, Contact and the Size guide.
  - **Side cards:** Track / Size guide / "Still stuck?".
- **Contact:**
  - **The loud move:** the form is a taped parchment sheet with ink fields.
  - **Order number:** formats itself, and "Use my last order" fills it in.
  - **Topic and message:** a topic picker and a message box with a 1000-character counter.
  - **Draft:** auto-saved on the device.
  - **Sent state:** a big "SENT."
- **404:**
  - **The loud move:** "4 [eye] 4" scratched into the moldy LET US OUT wall. The 0 is a torn hole with an eye that follows your cursor and blinks.
  - **Pink eye (founder's call):** the eye now has a severe case of pink eye. It bulges out of the hole past the edges, with an inflamed pink sclera, a swollen red rim, dark veins that branch thicker at the edge, a wet shine, and a slow throb. The blood drip underneath is gone.
  - **Copy and buttons:** "Nothing here but the walls.", with Shop Drop 01 and Back home.
- **Links:** footer links, the navbar's About, the checkout footer and the confirmed page's "Track your order" now go to these pages.
- **Placeholders, all flagged:**
  - every [X];
  - the contact email and hours;
  - the size measurements;
  - the return policy for limited drops (a decision to make).

## 16. Signature Tee matched to the real blank (Setwell LTX006)
- **Colourways:** the founder bought the Setwell vintage acid-wash 4-pack (see `products/signature-tee-blank.md`). The colours are now **Black, Grey, Coffee and Apricot**, replacing the Charcoal and Bone concepts. They match the brand palette, while the listing's purple, pink and blue don't.
- **Flat-lays:** re-rendered with an acid-wash finish (soft mottling, faded seams) so they look like the real shirts. The print sits on top, unwashed, the way DTF goes on after washing.
- **Fit advice is now "runs a little small, go up one".** Amazon's review summary says the blank runs small. This is updated on the product page note, the Fit accordion, the size guide and the Help FAQ.
- **Details:** added "no stretch" and "vintage acid wash, so no two are exactly alike."
- **Shop:** the Signature Tee card reads "Oversized fit · 4 colours". The colour filter now handles products that come in several colours, and it has Grey, Coffee and Apricot swatches.
- **Fix:** the product section was cutting off its last fold-out sections when Details was open. Desktop is now 1440×1180 and mobile 390×1770.

## 17. Catalogue = only what exists (Signature Tee + Signature Cutoff)
The founder's call: show only the shirts we actually have. That means two men's designs, and nothing for women until that line is ready.

- **New piece: Signature Cutoff.** It's the SnowElve acid-wash cutoff in Black, Grey and Coffee (see `products/signature-cutoff-blank.md`). It has flat-lay renders with the acid wash, a scooped armhole and the Signature print front and back. It also gets its own product page (desktop + mobile): $24 placeholder, S–XXL, "Regular fit, true to size."
- **One product component for both pages:** ProductDetail now takes a `pid` prop and serves both products.
- **Home:**
  - **Section 02:** the **Men's Wear** tile shows our two pieces (the tee and the cutoff, back prints). **Women's Wear** becomes a "Coming soon" tile: the bare wall, the same ransom tag, and a red stamp.
  - **Section 03:** the rail is now **Men's Wear** with just the two pieces and a "Shop all" end card. Each card opens its product page.
  - **Section 04:** The Rip Set rail is removed, and so are its canvas boards.
- **Product pages:** the rail is now "Pair it with" and shows the other piece.
- **Shop:**
  - two products;
  - tabs All / Gym / Street / Signature (The Rip Set tab removed);
  - categories Tees / Tanks;
  - shorter boards, desktop 1440×1000 and mobile 390×780.
- **Everywhere else:**
  - **Checkout and tracking sample orders:** now the tee + the cutoff.
  - **Size guide:** tabs are Signature Tee / Signature Cutoff, with a tank "how to measure" drawing.
  - **Help:** the fit and fabric answers cover both pieces.
  - **About:** the Gym and Street lines link to the Cutoff and the Tee.
  - **Footer:** the Rip Set link is gone.
- **Left alone:** the separate "Gym Set — The Rip Set (concept)" canvas page stays as a concept for later.
- **Checked visually:** the Home page and the Cutoff product page.
- **New model photos:** the Signature Tee product page now uses the founder's new front/back model photos (light grey backdrop, washed black tee) for Black. They're split from one side-by-side image and cropped to the 4:5 gallery. The hero still uses the moldy-wall shots.
- **Every colour has model photos now.** Grey, Coffee and Apricot each have front/back model photos from the founder, prepared the same way. All four colours show model front → model back → flat back → flat front, and the "Real photo needed" tiles are gone from the Signature Tee. The Cutoff still has them.
- **The Cutoff now has 5 colours, all with model photos:** **Black** (solid, unwashed: a new colour), **Washed Black**, Grey, Coffee and **Blue** (new). Each shows model front → model back → flat back → flat front, with new flat-lay renders for solid Black and Blue. The solid-black photo was taller than the others, so its plain studio backdrop was extended sideways to reach 4:5 rather than cropping the head or the hem. The shop and rail cards read "Regular fit · 5 colours" and use the solid-black flat. The shop colour filter gained Blue.

## 18. Design System + GitHub repo
- **Design System:** https://claude.ai/artifact/2VYgkUhx3TpTgEfPHAr6Q6
  - **Tokens:** colours in two themes named for the brand's real grounds (**Ink** for the page, **Parchment** for the navbar strip, footer and paper panels), plus type, spacing, radius, shadows and easing.
  - **Contrast:** every text colour pair the notes promise passes WCAG contrast, checked by a script.
  - **Components:** 10, each with a live preview and guidelines: RansomTag, PlaceholderStamp, MouthCart, ChevronButton, Button, Tag, ProductCard, SizePicker, ColourSwatch, TextField.
  - **No drift:** the previews are generated from the site's own generators and CSS, so they match the canvas exactly.
  - **The rest:** a brand-book README (voice, visual rules, iconography, the "never" list), a cover, and the logo, textures and product flats as assets.
- **Repo:** `AshantiC22/filthy-casual`.
  - **What's in it:** the canvas source (52 files), the Python generators, the Design System build, the tokens → CSS + Tailwind build, and the engineering docs (architecture, algorithms and complexity, decisions, a log of what broke and how it was fixed, learning notes).
  - **Logic layer:** the store logic (bag, money in cents, checkout, catalog, rail, orders) is ported into tested JavaScript modules, with 31 tests.
  - **Reproducible:** rebuilding the canvas from the repo gives byte-identical files.
  - **CI:** runs the tests, the contrast check and the rebuild on every push.

## 19. The real store: React storefront, Django API, Stripe checkout
- **Storefront:** the canvas pages are *compiled* into React by `tools/web/dc2react.py`, so the site looks exactly like the approved canvas: every page, both widths, the navbar eyes, the mouth cart and the ransom tags.
  - **Layout:** 1100 px and wider shows the desktop design zoomed to fit; narrower screens show the mobile design.
  - **Navigation:** canvas links become real URLs (`/shop`, `/products/signature-cutoff`, `/checkout`, `/track`, …).
- **API:** Django + Postgres. Products and a variant per colour and size with stock, orders, newsletter signups and contact messages, plus an admin to change stock and mark orders shipped. The server always sets the price.
- **Checkout:**
  - **Card:** with a Stripe key, Stripe's Payment Element replaces our card fields, so card numbers only go to Stripe, and the Apple Pay / Google Pay / PayPal buttons give way to Stripe's own.
  - **Paid:** after paying, the confirmation page only shows once the API confirms with Stripe. A webhook also marks the order paid, exactly once.
  - **No key:** the API runs a clearly labelled demo mode (no money moves), or says "Checkout isn't open yet".
- **On the canvas:** it now has small hooks so the same pages talk to the API on the live site. The canvas itself behaves and looks the same as before.
- **Checked:**
  - a scripted shopper bought a Blue cutoff in size M; the server created and priced order FC-42986;
  - the confirmation showed it;
  - Track your order found it by number + email.

## 20. Live demo on GitHub Pages
- **Link:** https://ashantic22.github.io/filthy-casual/. Every push to `main` updates it.
- **It's a showcase, not a shop.** GitHub Pages doesn't allow e-commerce, so:
  - a red rubber stamp, in the same style as the PLACEHOLDER stamps, sits bottom-left on every page: "Demo store · Not open for orders · Nothing is charged";
  - checkout's Payment section becomes a dashed crimson "PAYMENTS ARE OFF" panel. No card fields and no wallet buttons; Pay places a sample order so the confirmation page still shows;
  - the receipt reads "Paid with: Demo order, nothing charged."
- **Unchanged:** the canvas and the real build. The demo panel only appears in the showcase build.
- **Checked:**
  - desktop and mobile;
  - deep links;
  - every image loads under the /filthy-casual/ path;
  - a scripted shopper went product → size M → bag → checkout → Pay → order confirmed with no console errors.

## Placeholders still to fill
[DROP DATE] · [YOUR PRICE] · [$XX] free-shipping threshold · female model photo · $100 free-shipping threshold · checkout link · **FILTHY CASUAL product photos for the Women's/Men's Wear tiles and both gift rails (currently Gymshark placeholders), plus real product names, prices and ratings for the rails**

## Build notes (React / Tailwind)
- All motion is transform and opacity only, and turns off when the visitor's device asks for reduced motion.
- Blood: an SVG filter (blur and threshold to merge the drops, plus lighting for the wet shine) applied to animated circles.
- Eye tracking: one pointer listener updates rotations, throttled to one update per animation frame.
- Ransom tag: each letter is its own clip-path scrap with a paper texture multiplied in. The blood reuses the navbar's wet SVG filter (goo threshold plus lighting), and the eye reuses the navbar eye. All hover motion is transform and opacity only.
- Model cutouts use rembg (isnet-general-use).
