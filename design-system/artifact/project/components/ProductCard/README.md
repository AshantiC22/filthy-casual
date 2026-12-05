# ProductCard
The product tile used in rails and the shop grid: a clean product photo, a badge, a wishlist heart, then name, meta and price.

**Consumer provides:** product name, meta ("Regular fit · 5 colours"), price, image URL and alt text, an optional badge, the link, and the wish state. Card width is 330px on desktop and 250px on mobile; image height 412px and 312px.

- Do keep the photo clean: no texture or grime on the garment. The filth lives in the frame.
- Do show quick add (size buttons) on hover on desktop, and with the + button on mobile (`tools/canvas/rail2.py`).
- Don't add ratings until there are real reviews. The rating only shows when the data has one.
