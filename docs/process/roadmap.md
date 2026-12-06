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
5. ✅ **Design System.** Done: https://claude.ai/artifact/2VYgkUhx3TpTgEfPHAr6Q6
   - Tokens for colours (Ink and Parchment themes), type, spacing, radius, shadows and easing; every promised text colour pair passes WCAG contrast.
   - 10 components with live previews and guidelines, generated from the site's own code so they can't drift.
   - The brand book, the cover, and assets (logo, textures, product flats).

## Phase 2 — Build the real site
- **Stack (from the brand doc):**
  - React + Tailwind (design tokens → Tailwind config);
  - Django + PostgreSQL (the schema is in `architecture.md`);
  - Stripe Checkout Sessions in "elements" mode (our own checkout page, Stripe's payment fields) + Stripe Tax;
  - AWS hosting: CloudFront + S3, ECS Fargate, RDS Postgres, all in Terraform, deployed by GitHub Actions. No Vercel or Railway.
- **Build order:**
  1. ✅ Repo and tokens. Everything lives in the GitHub repo `AshantiC22/filthy-casual`: canvas source, generators, Design System build, docs, CI. Tokens → CSS variables + a Tailwind preset.
  2. ✅ Storefront. Every canvas page is compiled into React (`tools/web/dc2react.py`): 34 components, 12 routes, pixel-identical to the approved design. Desktop and mobile designs are zoomed to fit the screen; fluid in-between layouts come in version 2.
  3. ✅ Product catalog + admin. Django + Postgres with products, a variant per colour and size (SKU + stock), orders, newsletter signups and contact messages. The catalog comes from the same product data as the canvas.
  4. ✅ Bag store logic. `web/src/lib/cart.js` + `web/src/store.js`, unit tested. The checkout, catalog, rail and order rules are ported and tested too (31 tests).
  5. Stripe checkout: built. The server prices the bag and creates a Checkout Session; Stripe's Payment Element sits in our checkout page; a signature-verified webhook marks orders paid exactly once. It works end to end in demo mode. **Next:** one run with Stripe test keys. Order emails: Stripe receipts first, branded emails later.
     - Track your order, contact and newsletter now use the API (Track looks orders up by number + email).
  6. Run it on your computer + the Stripe test-mode payment (needs the Claude desktop app linked).
  7. **AWS, from scratch to pro.** Host the store on AWS, learned as a course with a lesson per piece (`docs/learning/aws-course.md`). Each module builds part of the real hosting:
     1. account safety;
     2. IAM;
     3. networking;
     4. the storefront live;
     5. the API on containers;
     6. the database;
     7. Terraform;
     8. CI/CD;
     9. monitoring;
     10. security;
     11. multi-account.
     The certification path: Solutions Architect Associate → CloudOps Associate → DevOps Engineer Professional.
  8. Newsletter
  9. Analytics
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
