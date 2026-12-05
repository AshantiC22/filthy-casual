# FILTHY CASUAL — How the site runs (data, React, JS)

The design canvas is the visual source of truth. This doc is the engineering plan for building it as a real store, plus how the canvas prototype already behaves. **The visuals don't change. This is the machinery underneath.**

---

## 1. Data layer (the database cycle)

**Flow:** Database → API → client store → UI → user action → optimistic update → API write → database → confirm or roll back → every open tab updated.

### Tables (Postgres; Supabase or Shopify's catalog both fit)

| Table | Key columns | Notes |
|---|---|---|
| `products` | id, slug, name, collection (`him`/`her`/`unisex`), line (`streetwear`/`gym`), description, fit, rating_avg, rating_count, is_new, badge | One row per style |
| `variants` | id, product_id → products, colour, size, sku, price_cents, compare_at_cents, stock | Price, sale price and stock live here. "Sold out" = `stock = 0` |
| `product_images` | id, product_id, variant_colour, url, alt, position | First image = card image |
| `collections` / `collection_products` | id, slug, title / collection_id, product_id, position | Drives "Gym Collection", "The Rip Set", "Women's Wear", "Men's Wear", "Limited drops" |
| `customers` | id, email, created_at | Auth via the platform |
| `carts` / `cart_items` | id, customer_id nullable, token / cart_id, variant_id, qty | Guest carts use a cookie token, merged on login |
| `wishlists` | customer_id, product_id, created_at | Guests: local only until login |
| `newsletter_signups` | email unique, source (`footer`), created_at, confirmed_at | Double opt-in |
| `orders` / `order_items` | standard | From checkout (Shopify / Stripe) |

**Indexes:** `variants(product_id)`, `collection_products(collection_id, position)`, `cart_items(cart_id)`, `wishlists(customer_id)`.

### Rules
- **Money:** prices are stored as integer cents and only formatted in the UI.
- **Stock:** checked twice, once when an item is added to the bag and again at checkout.
- **Caching:** catalog reads (products, collections) are cached at the edge with short revalidation (60s). Cart, wishlist and signup writes are never cached.
- **Who decides:** the API is the authority on price and stock. The client shows changes immediately, then reconciles with the API's answer.

### API routes
| Route | Does |
|---|---|
| `GET /api/collections/:slug` | Product cards for a rail |
| `POST /api/bag` | Add an item |
| `PATCH /api/bag/:variant` | Change quantity |
| `PUT /api/wishlist` | Save or unsave a product |
| `POST /api/newsletter` | Email signup |
| `POST /api/checkout/session` | Builds a Stripe Checkout Session from the server's bag; returns its client secret |
| `GET /api/orders/lookup?num&email` | Track your order: returns the order only when the number and email both match. Rate-limited |
| `POST /api/contact` | Contact form: emails the team, stores the message |
| `POST /api/stripe/webhook` | `checkout.session.completed` → write the order, decrement stock, send the receipt |

## 2. Client store (`website/components/store.js`)

There is one shared store for the bag, wishlist and newsletter.

1. **Hydrate:** read `localStorage` (`fc.store.v1`, versioned) on the client. The server render starts empty.
2. **Render:** components read their slice with `useSyncExternalStore`, so a heart only re-renders when its own product's saved state changes.
3. **Mutate:** the change appears instantly in the UI.
4. **Persist:** save to `localStorage`, debounced by 250ms.
5. **Sync:** the API is called in the background. If it refuses, the change is rolled back. The server's bag (true prices and stock) replaces the local one.
6. **Broadcast:** a `storage` event keeps every open tab's bag in step.

## 3. React lifecycle (where each effect lives)

**ProductRail** (`website/components/ProductRail.jsx`)
- `useRailMetrics`: a scroll listener (passive), a `ResizeObserver` and a `requestAnimationFrame`-throttled measure. All are cleaned up on unmount.
- `useReveal`: an `IntersectionObserver` that disconnects after the first reveal.
- `useTimers`: every `setTimeout` (toast, added state, click guard) is tracked and cleared on unmount.
- **Refs, not state, for every-frame work:** drag position, inertia, the eased scroll tween and the pointer-follow zoom never trigger a re-render.

**Navbar mouth**
- Reads the bag count.
- When the count goes up it plays the chomp animation. The class alternates between two names (`chA` / `chB`) so each add restarts it.
- Clicking opens the bag drawer.

**Bag drawer**
- Opening moves focus into the drawer, and closing returns it to the mouth.
- Escape closes it.
- The scrim closes it on click.
- Closed, it is `visibility: hidden`, so nothing inside can be tabbed to.

**Footer**
- The signup form is a controlled input with these states: `idle → error → sending → done`.
- Once signed up, the email is stored, so the footer still shows "You're on the list" after a reload.

## 4. JS / frame-budget rules (why it feels smooth)

**Motion**
- Animate only `transform` and `opacity`.
- Never animate layout properties (width/top) on scroll paths. The one exception is the free-shipping bar, which runs once per change.
- One easing family across the site:
  - `cubic-bezier(.2,.9,.25,1)` for entrances and drawers;
  - `cubic-bezier(.3,1.5,.5,1)` for springy hovers;
  - ease-out quart for scrolling.

**Event handling**
- Pointer and scroll handlers write to refs.
- State only changes in a `requestAnimationFrame` callback, and only when the value actually changed.
- Passive listeners for scroll and touch.
- No global keydown handlers. Keys are handled on the focused element (rail track, drawer).

**Respecting the visitor**
- `prefers-reduced-motion` turns off every animation and tween; scroll jumps straight to its target.

**Cleanup**
- Every observer, listener, timer and animation frame has a matching cleanup.

## 5. Checkout (Stripe)

**Choice:** Stripe Checkout Sessions with `ui_mode: "elements"`, which used to be called `custom`. We build the checkout page ourselves; Stripe supplies the secure fields.
- **Payment Element:** card, Klarna, Afterpay.
- **Address Element:** delivery address with autocomplete.
- **Express Checkout Element:** Apple Pay, Google Pay, PayPal.
- **Styling:** the Appearance API sets colours, fonts and borders, so the fields match the canvas design: square corners, ink fields, and a mustard focus ring.
- **What the session handles:** tax (Stripe Tax), shipping rates and promo codes.
- **What we never handle:** card numbers. They never touch our servers.

**Flow:**
1. The bag drawer's Checkout button opens `/checkout`.
2. The server creates a session from the server-side bag (true prices and stock).
3. The client calls `stripe.initCheckout` with the session's client secret and mounts the elements.
4. Pay confirms the session.
5. Stripe redirects to `/order/:id`.
6. The webhook writes `orders` / `order_items`, decrements stock and sends the receipt email.

**Shipping rates on the session (placeholders):**
- Standard: $6, free over $100, 5–8 business days.
- Express: $15, 2–3 business days.

**Page states:**
- **Fields:** the error appears once you leave a field with something typed, or for every field after you try to pay. Pay focuses the first bad field, and a "Fix N fields above" line appears above the button.
- **Pay button:** idle → processing (spinner) → paid → confirmed page.
- **Mobile summary:** a collapsible "Show order summary" bar opens a dropdown panel. Escape closes it, and focus returns to the bar.

**Order confirmed:**
- Shows the order number, a receipt with items, totals, ship-to and payment method, and the arrival window. Business days are counted from the order time, skipping weekends.
- Next-steps timeline: confirmed → packed → shipped → delivered.
- A one-tap early-access signup when the shopper isn't already on the list.

## 6. Where the canvas prototype stands

The canvas runs this same cycle without a network.

**On the full Home page:**
- The store lives in the page.
- It persists to `localStorage` when the browser allows it, and syncs across tabs.
- Adding a size in either rail (Gym Collection or The Rip Set):
  - adds the item to the bag;
  - the mouth chomps and its tag count goes up;
  - clicking the mouth opens the bag drawer.
- The drawer has quantity steppers, Remove, a free-shipping progress bar, the subtotal and Checkout.
- Hearts in both rails share one wishlist.
- The footer signup is remembered.

**Checkout pages (canvas page "Checkout — bag → pay → order confirmed"):**
- **Reads the bag:** the checkout reads the same `fc.store.v1` bag. If the bag is empty on the canvas it shows a labelled sample bag.
- **Pay:** validates the fields, then saves the order to `fc.order.v1` and empties the bag. It can also add the email to the early-access list, then opens the confirmed page.
- **Express buttons:** they place the order straight away, the way a wallet sheet would.
- **Promo:** the demo code DROP01 takes 10% off.
- **Tax:** an 8.25% stand-in once the state and ZIP are in.
- **Test card:** 4242 4242 4242 4242, checked with the Luhn rule.
- **Canvas note:** the canvas runs pages in a sandbox that blocks native form submission, so every form there submits from its button's click and from Enter in its inputs. The footer signup was fixed the same way. In the real React build, normal `onSubmit` works.

**Small pages (canvas page "Small pages"):**

Each page is one component (prop `layout`) inside the navbar and footer.

- **Track your order:**
  - **Lookup:** an order number in the form FC-12345, plus email.
  - **What it checks:** the last order on this device (`fc.order.v1`), or the demo FC-48213 / you@email.com.
  - **Status:** comes from the time since the order (confirmed → packed → shipped → delivered). In the real build it comes from order status and carrier webhooks.
  - **Remembers:** the last number it tracked (`fc.track.v1`).
- **Contact:**
  - **Draft:** saved on the device as you type (`fc.contact.v1`, debounced), and cleared on send.
  - **Shortcut:** "Use my last order" fills in the order number.
- **Size guide:**
  - **Controls:** tabs, an in/cm switch, and column focus that lights up the matching line on the diagram.
  - **Remembers:** a tapped size is saved per tab (`fc.size.v1`).
- **Help:** live search plus topic filters with live counts, and a one-open accordion.
- **404:** the eye follows the pointer. It's written straight to the element once per frame, with no re-render, and it looks around on its own when idle.

**Links:**
- The footer's Help, My account and Pages links open the real pages.
- The navbar's About link opens the About page.
- The checkout footer and "Track your order" on the confirmed page are wired too.

**Still placeholders:** the photos, product names, prices, the $100 free-shipping threshold, shipping rates, the tax rate, the demo promo code, the returns and shipping-time copy, the contact email, hours and reply time, and the size measurements.

## 7. Code repo, tests and CI
- **Repo:** `AshantiC22/filthy-casual` on GitHub is the source of truth for code. The canvas files are generated from `tools/canvas/`, so edit the builders, not the `.dc.html` files.
- **Logic layer:** the rules above live in `web/src/lib/` as pure functions with unit tests (`cd web && npm test`): bag, money (integer cents), checkout (Luhn, totals, promo), catalog (filters, one-pass facet counts, sort), rail (snap, paging, inertia) and orders (business days, stage, lookup). `web/src/store.js` is the React store from §2, built on `lib/cart.js`.
- **Tokens:** `design-system/tokens.json` → `dist/tokens.css` + `dist/tailwind.preset.cjs` (`build_tokens.py`, with a WCAG contrast check).
- **CI (GitHub Actions):** unit tests, the contrast check, and a rebuild of the whole canvas that fails if any file differs from what's committed.
- **Deeper docs in the repo:** `docs/engineering/architecture.md`, `algorithms.md`, `decisions.md`, `sdlc-log.md`, `learning-notes.md`.
