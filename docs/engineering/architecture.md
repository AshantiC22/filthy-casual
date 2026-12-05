# How everything connects

This repo has three layers:
- a **design pipeline** that generates the site's pages and its Design System;
- a **logic layer** of tested JavaScript that the real store will run on;
- the **docs** that explain both.

The production build (Phase 2) plugs the logic layer into React, Django and Stripe. That plan is in [`production-plan.md`](production-plan.md).

## The big picture

```mermaid
flowchart LR
  subgraph Source["Source of truth (this repo)"]
    T["design-system/tokens.json<br/>colours · type · spacing · motion"]
    C["tools/canvas/*.py<br/>page + component generators"]
    I["tools/imaging/*.py<br/>flat-lays · textures · photo prep"]
    L["web/src/lib/*.js<br/>bag · checkout · catalog · rail · orders"]
  end

  T -->|build_tokens.py| CSS["dist/tokens.css<br/>dist/tailwind.preset.cjs"]
  T -->|WCAG check| CI
  C -->|hero_model.py| DC["design/canvas/*.dc.html<br/>52 pages + components"]
  DC -->|publish| CANVAS[("Design canvas<br/>(live, clickable)")]
  C -->|build_ds.py reuses generators + CSS| DS[("Design System<br/>tokens · 10 components · assets")]
  T --> DS
  I -->|upload| ASSETS[("Image assets")]
  ASSETS --> CANVAS
  ASSETS --> DS
  L -->|node --test| CI{{"GitHub Actions CI"}}
  DC -->|rebuild + git diff| CI

  CSS --> REACT["Phase 2: React + Tailwind"]
  L --> REACT
  REACT <--> API["Django + Postgres API"]
  REACT --> STRIPE["Stripe Checkout Sessions<br/>(elements) + Stripe Tax"]
```

## Repo map

```
filthy-casual/
├── design/canvas/          The design canvas source: one .dc.html per page or component, plus canvas.json (board layout)
├── design-system/
│   ├── tokens.json         Single source of truth for design tokens
│   ├── build_tokens.py     tokens.json → dist/tokens.css + dist/tailwind.preset.cjs, plus a WCAG contrast check
│   ├── build_ds.py         Generates the Design System artifact from the site's own generators
│   ├── assets.json         Which image assets were copied into the Design System
│   ├── artifact/project/   The generated Design System files (README, tokens, component previews, bundle.js)
│   └── dist/               Generated CSS variables and Tailwind preset
├── tools/
│   ├── canvas/             Page builders. hero_model.py rebuilds the whole canvas
│   ├── imaging/            Image tools (flat-lay renderer, textures, photo prep). Inputs are not in the repo
│   ├── archive/            Superseded experiments (Rip Set gym set, split-personality hero), kept for history
│   └── requirements.txt    Pinned Python packages
├── web/
│   ├── src/lib/            Pure, tested logic: money, cart, checkout, catalog, rail, orders
│   ├── src/store.js        React store (useSyncExternalStore) built on lib/cart.js
│   ├── reference/          The React product rail written against the canvas design
│   └── test/               node:test unit tests (31)
├── docs/                   Brand, product, process and engineering docs (start at docs/README.md)
└── .github/workflows/ci.yml
```

## Layer 1: the design pipeline

### What a canvas page is
Each `.dc.html` file is a small component:
- a template with `{{holes}}`, loops (`<sc-for>`) and conditions (`<sc-if>`);
- its CSS;
- a logic class (`class Component extends DCLogic`) with React-style state (`setState`), lifecycle methods (`componentDidMount` / `componentWillUnmount`) and a `renderVals()` that fills the holes.

Pages import components with `<dc-import name="ProductRail" collection="him" layout="desktop">`. Every imported file is a board in `canvas.json`.

### Why Python generates them
Python functions write the HTML, CSS and JS strings, so:
- shared pieces are written once;
- desktop and mobile come from one function;
- the ransom letters are random but seeded;
- the whole canvas is reproducible.

`hero_model.py` is the entry point. It builds the hero, category tiles, rails, product pages, shop, checkout and small pages, then merges sections into the full Home page.

| Builder | Makes |
|---|---|
| `hero_model.py` | Hero, Home (desktop + mobile), product pages, shop pages; calls the others |
| `gifting.py` | Category tiles and the ransom-note tag (`tag()`), placeholder stamp (`stamp()`) |
| `rail2.py` | `ProductRail`: product cards, chevrons, drag + inertia, quick add |
| `pdp.py` | `ProductDetail`: gallery, colour swatches, size picker, add to bag, accordions, size-guide modal |
| `shop.py` | `ShopGrid`: tabs, filters with counts, sort, chips |
| `checkout.py` | Checkout and Order confirmed |
| `pages.py` | About, Size guide, Help (FAQ search), Contact, Track your order, 404 |
| `footer.py`, `store.py`, `motion.py` | Footer, the page store + bag drawer, shared motion CSS |

### How the prototype keeps state
The canvas pages behave like the real store, using `localStorage`:

| Key | Holds | Written by | Read by |
|---|---|---|---|
| `fc.store.v1` | bag, wishlist, newsletter email | product cards, product page, bag drawer, footer | every page (mouth count, bag drawer), checkout |
| `fc.order.v1` | the last placed order | checkout (Pay) | Order confirmed, Track your order |
| `fc.track.v1` | last tracked order number | Track your order | Track your order |
| `fc.contact.v1` | contact form draft (saved 400 ms after typing stops) | Contact | Contact |
| `fc.size.v1` | the size picked in each size-guide table | Size guide | Size guide |

Each component follows **load → render → mutate → persist → sync**:
1. Read storage on mount.
2. Render.
3. Change state on a click.
4. Write storage.
5. Other tabs pick it up through the `storage` event.

### The Design System
`build_ds.py` imports the same generator functions (`gifting.tag`, `rail2.CSS`, `pdp.CSS`, …) and copies the exact CSS rules into each preview, swapping hex colours for token variables. So the Design System can't drift from the site, and editing a token on the Design System page recolours every preview. It also writes a small `bundle.js` of shared behaviours (single-choice groups, toggles) that the previews use and the React build can reuse.

## Layer 2: the logic layer (`web/src/lib`)
The rules the canvas proved, ported to plain JavaScript modules with no framework and no DOM:

| Module | Ported from | Main functions |
|---|---|---|
| `money.js` | n/a (new) | `toCents`, `formatCents`, `percentOf` |
| `cart.js` | `store.js` (project doc), `rail2.py` | `addItem`, `setQty`, `bagTotals`, `freeShippingProgress`, `serialize` / `deserialize` |
| `checkout.js` | `checkout.py` | `luhn`, `cardBrand`, `formatCard`, `validateCheckout`, `applyPromo`, `orderTotals`, `instalment` |
| `catalog.js` | `shop.py`, `pages.py` | `filterProducts`, `sortProducts`, `facetCounts`, `searchFaq` |
| `rail.js` | `rail2.py` | `nearestIndex`, `snapTarget`, `pageTarget`, `easeOutQuart`, `predictGlide` |
| `orders.js` | `pages.py` | `addBusinessDays`, `stageTimes`, `currentStage`, `buildOrderIndex`, `lookupOrder` |

`web/src/store.js` is the React side. It is one external store read with `useSyncExternalStore`, does optimistic updates with rollback, debounces writes to `localStorage`, and syncs across tabs. All bag rules come from `lib/cart.js`.

## Layer 3: checks that run on every push
`.github/workflows/ci.yml` runs two jobs:
1. **Unit tests:** `cd web && npm test` (31 tests: bag, money, checkout, catalog, rail, orders).
2. **Design checks:**
   - `build_tokens.py` regenerates the token files and fails if a promised colour pair misses WCAG contrast.
   - The canvas is rebuilt from source; `git diff --exit-code` fails if anything differs from what's committed.

## Run it

```bash
# logic tests (Node 20+, no install needed)
cd web && npm test

# tokens + contrast check
python3 design-system/build_tokens.py

# rebuild every canvas page from source (needs numpy)
pip install -r tools/requirements.txt
cd tools/canvas && python3 hero_model.py

# regenerate the Design System files
python3 design-system/build_ds.py
```
