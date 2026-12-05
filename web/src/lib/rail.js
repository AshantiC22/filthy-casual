// Product rail motion maths, ported from tools/canvas/rail2.py. Pure numbers, no DOM,
// so it can be unit tested and reused by the React rail.

export const clamp = (x, lo, hi) => Math.max(lo, Math.min(hi, x));

/** Cards are evenly spaced (card width + gap = step), so the nearest card is a division, not a search. O(1). */
export function nearestIndex(scrollLeft, step, count) {
  if (count <= 0) return 0;
  return clamp(Math.round(scrollLeft / step), 0, count - 1);
}

/** Where a snap lands: the nearest card's left edge, never past the end of the track. O(1). */
export function snapTarget(scrollLeft, step, maxScroll) {
  return Math.min(maxScroll, Math.round(scrollLeft / step) * step);
}

/** The ‹ › buttons move by one "page": the cards in view minus one, so one card stays for context. O(1). */
export function pageTarget(scrollLeft, step, visible, dir, maxScroll) {
  const page = Math.max(1, visible - 1);
  const cur = Math.round(scrollLeft / step);
  return clamp((cur + dir * page) * step, 0, maxScroll);
}

/** Ease-out quart: fast start, gentle stop. p in [0, 1]. O(1). */
export const easeOutQuart = (p) => 1 - Math.pow(1 - p, 4);

/** Glide duration grows with distance but is capped, so long jumps don't drag. O(1). */
export const glideMs = (distance) => Math.min(950, 420 + Math.abs(distance) * 0.32);

/**
 * Drag velocity is smoothed with an exponential moving average so one jittery
 * pointer event doesn't fling the rail: v = 0.75·latest + 0.25·previous. O(1) per event.
 */
export const smoothVelocity = (prev, dx, dt) => 0.75 * (dx / Math.max(1, dt)) + 0.25 * prev;

/**
 * Inertia after a drag: each frame the speed is multiplied by `decay` until it drops below `stop`.
 * simulateGlide runs it frame by frame: O(frames).
 */
export function simulateGlide(v0, decay = 0.93, stop = 0.7) {
  let v = Math.abs(v0);
  let distance = 0;
  let frames = 0;
  while (true) {
    v *= decay;
    distance += v;
    frames += 1;
    if (v <= stop) break;
  }
  return { distance: Math.sign(v0) * distance, frames };
}

/**
 * The same answer in O(1), from the geometric series:
 *   frames k = smallest k with v0·decay^k <= stop  ->  k = ceil(log(stop/v0) / log(decay))
 *   distance = v0·decay·(1 - decay^k) / (1 - decay)
 * Useful to predict where a fling will land before animating it.
 */
export function predictGlide(v0, decay = 0.93, stop = 0.7) {
  const a = Math.abs(v0);
  const k = a * decay <= stop ? 1 : Math.ceil(Math.log(stop / a) / Math.log(decay));
  const distance = (a * decay * (1 - Math.pow(decay, k))) / (1 - decay);
  return { distance: Math.sign(v0) * distance, frames: k };
}
