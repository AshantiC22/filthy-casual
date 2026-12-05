# RansomTag
The signature button: a label cut from mixed paper, taped on, with an eye that opens and bleeds on hover. Use it only on category tiles and the end card of a product rail.

**Consumer provides:** the label (one to three short words, e.g. "Shop all", "Men’s Wear"), the link, a seed (a whole number that fixes the letter layout so it never reshuffles between renders), a scale `z` (0.8 desktop, 0.6 mobile) and the iris (`ir-c` crimson or `ir-m` mustard). It sits inside a `.gtile` link, which carries hover and focus.

- Do generate it with `tag(label, seed, z, iris)` in `tools/canvas/gifting.py`. Never type the letters by hand.
- Do keep one ransom tag per tile, and only a few per page. It is one of the four loud moments.
- Don't use it for form actions (Pay, Add to bag). Those use Button.
- Don't recolour the scraps. They come from `scrap-*`, `crimson` and `mustard`.
- Motion: lift on `ease-spring`; the eye and blood use transform and opacity only. Reduced motion turns it off.
