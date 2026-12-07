// Sizing rules for the two fixed canvas designs (desktop 1440, mobile 390).
// Pure function so it can be unit-tested; Stage.jsx applies the result as CSS zoom.
//
// Target (founder feedback, Dec 2026): the site should look like the original at about 50%
// browser zoom (then bumped 5% up), with the navbar, hero and footer running edge to edge.
//   - Phones (up to ~520px): mobile design at 85% of the width (same smaller look as
//     desktop), with the navbar, hero, rails and footer running edge to edge.
//   - Tablets portrait (521-1023px): mobile design at up to MOBILE_MAX_ZOOM, or TABLET_FILL
//     of the width, centred.
//   - Desktop (1024px+): desktop design at DESKTOP_ZOOM (0.69), growing to WIDE_FILL (67%) of
//     the width on big monitors. It never goes past the screen width.
//   - `off` is how far (design px) the page's left edge sits from the screen's left edge;
//     fixed elements (navbar decorations, bag) shift by it.
//   - `bleed` is how far (in design px) each side of the page sits from the screen edge.
//     Full-width bands (navbar paper, hero backdrop, footer paper) stretch by that much,
//     so they reach the screen edges while the content stays centred.
//
// Time O(1), space O(1).
export const DESKTOP_W = 1440;
export const MOBILE_W = 390;
export const BREAKPOINT = 1024;
export const MOBILE_MAX_ZOOM = 1.13;
export const PHONE_FILL = 0.85;
export const TABLET_FILL = 0.51;
export const DESKTOP_ZOOM = 0.69;
export const WIDE_FILL = 0.67;

const round3 = (n) => Math.round(n * 1000) / 1000;

export function stageFor(width) {
  const w = Math.max(320, width || DESKTOP_W);
  const desktop = w >= BREAKPOINT;
  const design = desktop ? DESKTOP_W : MOBILE_W;
  const zoom = round3(
    desktop
      ? Math.min(w / DESKTOP_W, Math.max(DESKTOP_ZOOM, (w * WIDE_FILL) / DESKTOP_W))
      : Math.min((w * PHONE_FILL) / MOBILE_W, Math.max(MOBILE_MAX_ZOOM, (w * TABLET_FILL) / MOBILE_W)),
  );
  // off: exact distance (design px) from the screen's left edge to the page's left edge.
  const off = Math.max(0, (w / zoom - design) / 2);
  const bleed = Math.ceil(off) + 2;
  return { desktop, design, zoom, bleed, off: round3(off) };
}
