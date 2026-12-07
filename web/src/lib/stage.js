// Sizing rules for the two fixed canvas designs (desktop 1440, mobile 390).
// Pure function so it can be unit-tested; Stage.jsx applies the result as CSS zoom.
//
// Target: the page should feel like a "75% view", never blown up.
//   - Phones (up to ~520px): mobile design fills the width (a phone has no room to spare).
//   - Tablets portrait (521-1023px): mobile design, zoom capped at MOBILE_MAX_ZOOM,
//     so it reads like a large phone layout centred on the dark ground (~65-75% of width).
//   - Laptops (1024-1920px): desktop design shrinks to fit, never above true size (1).
//     At 1920 that is exactly 75% of the screen.
//   - Big monitors (over 1920px): desktop design keeps filling 75% of the width.
//
// Time O(1), space O(1).
export const DESKTOP_W = 1440;
export const MOBILE_W = 390;
export const BREAKPOINT = 1024;
export const MOBILE_MAX_ZOOM = 1.33;
export const WIDE_FILL = 0.75;

const round3 = (n) => Math.round(n * 1000) / 1000;

export function stageFor(width) {
  const w = Math.max(320, width || DESKTOP_W);
  if (w >= BREAKPOINT) {
    const zoom = Math.max(Math.min(w / DESKTOP_W, 1), (w * WIDE_FILL) / DESKTOP_W);
    return { desktop: true, design: DESKTOP_W, zoom: round3(zoom) };
  }
  return { desktop: false, design: MOBILE_W, zoom: round3(Math.min(w / MOBILE_W, MOBILE_MAX_ZOOM)) };
}
