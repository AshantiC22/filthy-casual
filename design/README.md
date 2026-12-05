# design/canvas

The design canvas source: one `.dc.html` file per page or component, plus `canvas.json` (which boards sit where on which canvas page). These files are **generated**. Edit the builders in `tools/canvas/`, not these files, then run `python3 tools/canvas/hero_model.py`.

Pages come in pairs: `X.dc.html` (desktop, 1440 wide) and `XMobile.dc.html` (390 wide). Shared components (`ProductRail`, `ProductDetail`, `ShopGrid`, `SiteFooter`, `Checkout`, …) take a `layout` prop and are imported by the pages.
