FILTHY CASUAL is a gym-to-street clothing brand. The site is dark, square and quiet, with four loud moments: the Watchers navbar, the ransom-note tags, the mouth cart and the Drop 01 hero. Build on these rules; never rebuild a look-alike of a component that already exists.

## Content fundamentals
- **"Filthy" appears once per page**, in the hero: *Too filthy to be ordinary.* Everything else is plain words.
- **Calls to action name the thing.** Write "Shop Drop 01", "See the back print", "Shop all gym", "Add to bag — $26". Never "Explore the collection" or "Discover more".
- **Voice:** short, direct, a little dry. Second person ("your order"), no exclamation marks, no emoji, no puns stacked on puns.
- **Case:** headlines, buttons, labels and tags are uppercase. Body copy and notes are sentence case.
- **Claims:** only what is true of the real blank. "100% cotton", "Runs a little small"; no GSM numbers until measured.
- **Don't copy other brands' concepts or copy** (no "Gifts for him", no student discount banner). Structure comes from FILTHY CASUAL's own meaning: gym to street, the collections, limited drops.

## Visual foundations
- **Colour:** the page is `surface` (ink). Text is `text`, labels `text-2`, notes `text-3`. `mustard` is the only accent (hover fills, the focus ring, link underlines, the 'New in' tag). `crimson` is for sale and the ransom letters. `signal` is reserved for PLACEHOLDER marks and the size error. No purple, no gradient washes, no glass.
- **Themes:** Ink is the default. Use Parchment for the navbar strip, the footer and paper panels; the same components flip (the primary button becomes ink on paper; the focus ring becomes `crimson-deep`).
- **Type:** Anton for uppercase headlines (`display-xl` to `display-s`, `hero`). Barlow Condensed 600–800 for everything a shopper reads or presses (`button`, `price`, `name`, `label`, `body`). Courier Prime only in `tag` and `stamp`. Ultra only inside ransom letters.
- **Spacing:** desktop layouts are 1440 wide with `space-120` side padding; mobile is 390 wide with `space-20`. `space-8` is the default gap.
- **Shape:** square corners everywhere (`radius-none`). `radius-round` only for true circles: eyes, the chevron ring, the heart button. Ink outlines and torn edges (clip-path polygons) instead of shadows.
- **Shadows:** no soft drop shadows on UI. `shadow-paper` burns the edge of paper panels, `shadow-tag` is inside the ransom tag, `shadow-hard` is the footer field's focus.
- **Imagery:** real photos of real people only. Product photos stay clean so the garment is the star; texture (paper, grime, mold) lives in the frame. Any stand-in carries a PlaceholderStamp.
- **Motion:** `ease-out` for entrances, drawers and rail glides; `ease-spring` for hover pops. Animate transform and opacity only. Scroll reveals use CSS scroll-driven animation inside `@supports`; everything respects `prefers-reduced-motion`.
- **States:** hover turns fills mustard with ink text; press moves 2px down-right; disabled drops to 30% and strikes through sizes; focus is a solid 2px `focus` ring at 3px offset on every interactive element.

## Iconography
- Inline SVG, drawn in `currentColor`, 2px strokes with round caps and joins, on a 24px grid: the chevrons, heart, check, plus and close.
- No icon font and no emoji. The ⚠ glyph appears only inside placeholder flags.
- Illustration is hand-built SVG (eyes, blood, the mouth) and belongs to the signature components only.

## Never
Running announcement stripes; illustrated or poster versions of people; cartoon monster hands; a wobbling logo; plain white buttons; boxed arrows; pill buttons; rounded SaaS cards; Inter; typewriter font everywhere.
