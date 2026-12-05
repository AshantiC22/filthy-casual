# SizePicker
A six-column grid of square size buttons with selected, available and sold-out states.

**Consumer provides:** the size list, which sizes are sold out, the selected size, and a fit note for this product.

- Sold out sizes stay visible, struck through and disabled, so shoppers see the full run.
- If someone presses Add to bag with no size, the grid shakes (`pdshake`) and the error shows in `signal`.
- Write the fit note from the real blank: "Runs a little small, so between sizes, go up one" (tee), "true to size" (cutoff).
