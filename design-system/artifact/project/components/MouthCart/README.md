# MouthCart
The bag button in the Watchers navbar: a mouth with a gold grill, and the item count on a tag hanging from the lip ring.

**Consumer provides:** the bag count (from the store) and the link to the bag drawer. It always sits on the parchment navbar strip, in both themes.

- Do update the count tag and set `aria-label` to "Cart, N items".
- Do trigger the chomp (`.chA`/`.chB` classes in `tools/canvas/store.py`) when an item is added.
- Don't place it anywhere but the navbar. Mobile uses the same mouth at a smaller size.
- Focus ring is `crimson-deep` because it sits on paper.
