// Sizing rules for the two fixed canvas designs (desktop 1440, mobile 390).
// Pure function so it can be unit-tested; Stage.jsx applies the result as CSS zoom.
//
// Target: the founder's approved look = the old site at 67% browser zoom on a 1920 screen,
// i.e. the desktop design about 1230px wide (~64% of the screen), never blown up.
//   - Phones (up to ~520px): mobile design fills the width (a phone has no room to spare).
//   - Tablets portrait (521-1023px): mobile design, zoom capped at MOBILE_MAX_ZOOM,
//     or TABLET_FILL (60%) of the width on wider tablets, whichever is bigger: a large phone
//     layout centred on the dark ground (60-68% of the width).
//   - Laptops (1024-1440px): desktop design shrinks to fit, never above DESKTOP_MAX_ZOOM.
//   - 1440px and up: the page fills WIDE_FILL (64%) of the width, centred on the dark ground.
//
// Time O(1), space O(1).
export const DESKTOP_W = 1440;
export const MOBILE_W = 390;
export const BREAKPOINT = 1024;
export const MOBILE_MAX_ZOOM = 1.33;
export const DESKTOP_MAX_ZOOM = 0.85;
export const WIDE_FILL = 0.64;
export const TABLET_FILL = 0.6;

const round3 = (n) => Math.round(n * 1000) / 1000;

export function stageFor(width) {
  const w = Math.max(320, width || DESKTOP_W);
  if (w >= BREAKPOINT) {
    const zoom = Math.max(Math.min(w / DESKTOP_W, DESKTOP_MAX_ZOOM), (w * WIDE_FILL) / DESKTOP_W);
    return { desktop: true, design: DESKTOP_W, zoom: round3(zoom) };
  }
  return { desktop: false, design: MOBILE_W, zoom: round3(Math.min(w / MOBILE_W, Math.max(MOBILE_MAX_ZOOM, (w * TABLET_FILL) / MOBILE_W))) };
}
