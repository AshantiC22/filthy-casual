# FILTHY CASUAL — Website roadmap

Order of work. Product shots and photos come last, by the founder's choice. Placeholders hold their spots until then.

## Phase 1 — Finish the design (canvas)
1. ✅ **Product page.** Done on the canvas. This is where sales happen. It has:
   - a front + back gallery (the back print is the star) and a zoom;
   - a size picker with sold-out states and a size guide pop-up;
   - add to bag, which connects to the existing bag drawer and the mouth chomp;
   - details: fabric, fit and care. Claim only what's verified, so no GSM claims;
   - shipping and returns, reviews (placeholder), and a "Complete the look" rail.
2. ✅ **Shop / collection page.** Done on the canvas. A product grid with filters (Gym / Street, size, colour), sort, and the collection header.
3. ✅ **Checkout.** Done on the canvas. The bag drawer's Checkout opens our own checkout page (contact, delivery, shipping, payment, order summary), Pay leads to an order-confirmed page. In the real build Stripe runs it behind the scenes (Checkout Sessions with Stripe's payment fields styled to match), so shoppers never leave the site.
4. ✅ **Small pages.** Done on the canvas: Track your order, About (what FILTHY means), Size guide, Help (FAQ / shipping / returns), Contact, and a 404 page. Footer, navbar and checkout links now open them.
5. **Design System.** Lock the colours, fonts, spacing, motion and components into one reference so every page and every future asset uses them.

## Phase 2 — Build the real site
- **Stack (from the brand doc):**
  - React + Tailwind (design tokens → Tailwind config);
  - Django + PostgreSQL (the schema is in `architecture.md`);
  - Stripe Checkout Sessions in "elements" mode (our own checkout page, Stripe's payment fields) + Stripe Tax;
  - AWS or similar hosting.
- **Build order:**
  1. Repo and tokens
  2. Components from the component map (`design-rules.md`)
  3. Product catalog + admin
  4. Bag store (`store.js`)
  5. Stripe checkout + order emails
  6. Newsletter
  7. Analytics
- **Trade-off to accept:** a custom site means owning payments, tax, inventory and order emails. Stripe covers most of that.

## Phase 3 — Business backbone (can run in parallel)
- Domain + business email, and social handles.
- Prices for every item, plus the free-shipping threshold (currently a $100 placeholder).
- Shipping rates and carriers, packaging (black mailers, parchment tissue, FC wax seal).
- Sales tax setup.
- Legal pages: privacy, terms, returns policy.

## Phase 4 — Last: product + photos
- Order samples and wash-test the DTF prints (cracking, peeling, fade) before selling.
- Final pricing from real costs.
- Photoshoot with real people: harsh flash, a real grimy location, the front and back of every piece.
- Swap every red PLACEHOLDER, then launch.

**Note:** sample orders and print testing take weeks. Ordering one sample early, in parallel, protects the launch date without changing the plan.
