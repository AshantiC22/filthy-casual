# design-system

- `tokens.json`: **the** source of truth for colours (Ink and Parchment themes), type, spacing, radius, shadows and easing.
- `build_tokens.py`: writes `dist/tokens.css` (CSS variables) and `dist/tailwind.preset.cjs`, and checks 22 text/background pairs against WCAG contrast. Exits 1 if one fails.
- `build_ds.py`: generates the Design System artifact (`artifact/project/`): the brand-book README, the tokens, 10 component previews with guidelines, the cover and a small behaviours bundle. Previews reuse the site's own generators and CSS (`tools/canvas/`).
- `assets.json`: image assets copied from the canvas into the Design System (same bytes, new ids).
