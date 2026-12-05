# FILTHY CASUAL — Website design rules ("taste file")

These are the founder's saved preferences: what he loved, what he rejected and how we work. Read this before designing or changing any section, so every new page starts from here instead of from zero.

## What he loves (keep, build on)
- **Navbar "The Watchers":**
  - a torn parchment strip with the torn-paper logo taped on;
  - bleeding eyeballs that follow the cursor;
  - links that twitch and drip blood;
  - the mouth cart (gold grill, lip-ring count tag, chomps when something is added).
- **Drop 01 hero:** real photography of the model in the Signature Tee (front + back) on the moldy wall, with "LET US OUT" scratched in.
- **Ransom-note tag buttons:** cut-out letters on parchment, masking tape, and an eye peeking through a torn hole that opens and bleeds on hover.
- **Parchment footer:** it bookends the page with the navbar.
- **Working behaviour:** a real bag, wishlist and signup with state, plus smooth scrolling rails.

## What he rejected (never bring back)
- A running or scrolling yellow announcement stripe. ("generic AI placement")
- Illustrated or poster-art versions of people, including the split-personality hero. He wants real photos.
- Cartoon monster hands and the notice sign on the hero.
- The logo moving or wobbling on hover.
- Plain, generic white buttons ("weak, generic React button"). Every button must feel made for this brand.
- Boxed arrow buttons. Rails use simple **‹ ›** chevrons in a thin ring.
- Copying another brand's concept or copy, such as Gymshark's "gifting", "Gifts for him/her" or "Students get 12% off". Use FILTHY CASUAL's own meaning instead: gym to street, its collections, Limited drops.
- Anything that "looks AI":
  - pasted-on cutouts with fake glows;
  - pun overload;
  - typewriter font everywhere;
  - every section shouting the theme at full volume.

## Visual system
- **Colours:**

| Name | Hex |
|---|---|
| Ink | #0B0A09 |
| Parchment | #E6D7B8 |
| Mustard | #E3A51C |
| Crimson | #B3241B / #9E1F19 (hover) |
| Bone | #CFC3A8 |
| Muted | #8F8676 |

  No purple, no gradient washes, no glassy SaaS look.
- **Type:**
  - **Anton:** headlines, uppercase.
  - **Barlow Condensed 600–800:** UI, body, prices, buttons.
  - **Courier Prime:** small tags only (badges, payment chips, "NEW IN", "SOON") and placeholder stamps.
  - Ultra appears only inside ransom-note letters.
- **Shapes:** square corners and ink outlines. Torn edges come from clip-path polygons or the torn-edge texture. No pill buttons, no rounded SaaS cards.
- **Textures:** paper, grime and mold, in the navbar, hero, footer and tags. Product photos stay clean.

## The "less is more" rules
1. **One loud move per section.** The signature moments are the navbar, the ransom tags, the bag mouth and the hero. Everything else stays quiet.
2. **"Filthy" once per page:** the slogan *Too filthy to be ordinary.* lives in the hero. Everything else is plain words.
3. **Specific CTAs:**
   - Do: "Shop Drop 01", "See the back print", "Shop all gym".
   - Don't: "Explore the collection", "Discover more".
4. **People must be real photos.** Every spot still waiting for a shoot carries a red **PLACEHOLDER — real photo needed** stamp until it's replaced.
5. **Product photos are clean**, so the garment is the star. The filth lives in the frame around them, not on the product.

## Motion
- **Easing tokens:**
  - `--fc-ease-out: cubic-bezier(.2,.9,.25,1)` for entrances, drawers and scroll.
  - `--fc-ease-spring: cubic-bezier(.3,1.5,.5,1)` for hover pops.
- **Animate only transform and opacity.** Respect reduced motion everywhere.
- **Hero:** the copy rises in on load in a short stagger; the photos drift a little slower than the page on scroll (parallax).
- **Sections:** headers, tiles and footer blocks rise into place as they scroll into view. This is pure CSS scroll-driven animation with no library; browsers that can't do it just show the page.
- **Rails:** an eased glide, mouse drag with inertia, snapping, and a progress bar.
- No 3D or WebGL in the header. The navbar is already the show.

## Component map (reuse these; never rebuild a look-alike)
Every page has to use the same component, not a copy that only looks the same. Copies drift apart, and a fix in one place never reaches the others.

| Component | Canvas file (design) | Production file (React) | Used on |
|---|---|---|---|
| Navbar "The Watchers" (eyes, blood, mouth cart) | `Watchers.dc.html` / `WatchersMobile.dc.html` | `Navbar.jsx` (to build) | Every page |
| Hero "Drop 01" | `Hero.dc.html` / `HeroMobile.dc.html` | `Hero.jsx` (to build) | Home |
| Ransom-tag button (letters + eye + blood) | inside `Gifting.dc.html` / `ProductRail.dc.html` | `RansomTag.jsx` (to build) | Category tiles, end cards |
| Category tiles (Women's / Men's Wear) | `Gifting.dc.html` / `GiftingMobile.dc.html` | `CategoryTiles.jsx` (to build) | Home |
| Product rail + product card | `ProductRail.dc.html` (props: `collection`, `layout`) | `website/components/ProductRail.jsx` | Home, collection pages |
| Product detail (gallery, sizes, add to bag, size guide) | `ProductDetail.dc.html` (prop: `layout`) | `ProductDetail.jsx` (to build) | Product pages |
| Shop grid (tabs, filters, sort, chips) | `ShopGrid.dc.html` (prop: `layout`) | `ShopGrid.jsx` (to build) | Shop / collection pages |
| Site footer (signup, accordions) | `SiteFooter.dc.html` (prop: `layout`) | `SiteFooter.jsx` (to build) | Every page |
| Bag drawer + page store | the store in `Home.dc.html` | `website/components/store.js` + `BagDrawer.jsx` (to build) | Every page |
| Motion tokens + scroll reveals | `scripts/motion.py` → `--fc-ease-*`, `.fc-in`, `.fc-rv`, `.fc-par` | global CSS | Everywhere |

**Known copies to fix:** on the canvas, the Home page carries merged copies of the navbar and hero, rebuilt by a script whenever those sections change. The rails and footer are true shared components. In React, everything above is one component used everywhere.

## How we work
- Build one section at a time on its own canvas page (desktop + mobile), then combine into **Home — full page**.
- Keep shared pieces as components: ProductRail, SiteFooter.
- Feedback goes one problem per message, and is specific.
- After a change, check it visually (a screenshot of the full page) before calling it done.
- Log every decision in `website/design-log.md`. Put engineering details in `website/architecture.md`.
