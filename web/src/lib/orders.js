// Order tracking: the delivery estimate and the status a shopper sees.
// Ported from tools/canvas/pages.py (TrackOrder) and made exact.

export const STAGES = ["Confirmed", "Packed", "Shipped", "Delivered"];
const HOUR = 3600 * 1000;

/**
 * Add n business days (Mon–Fri) to a date.
 * The canvas loops one day at a time: O(n). This version does whole weeks with
 * arithmetic and only walks the last few days, so it is O(1) whatever n is.
 * (Holidays would need a sorted holiday list and a binary search; not handled yet.)
 */
export function addBusinessDays(date, n) {
  const d = new Date(date.getTime());
  if (n <= 0) return d;
  // Counting from a Saturday or Sunday gives the same answer as counting from the Friday
  // before it (the next business day is Monday either way), so start from that Friday.
  // Without this, Saturday + 5 business days lands a weekend late. The test checks this
  // version against the loop version for every start day and n up to 60.
  const back = { 6: 1, 0: 2 }[d.getDay()] ?? 0;
  d.setDate(d.getDate() - back);
  const weeks = Math.floor(n / 5);
  let rest = n % 5; // at most 4 days left to walk, so the loop below is constant time
  d.setDate(d.getDate() + weeks * 7);
  while (rest > 0) {
    d.setDate(d.getDate() + 1);
    const w = d.getDay();
    if (w !== 0 && w !== 6) rest--;
  }
  return d;
}

/** The loop version, kept as the reference the fast one is tested against. O(n). */
export function addBusinessDaysSlow(date, n) {
  const d = new Date(date.getTime());
  let k = 0;
  while (k < n) {
    d.setDate(d.getDate() + 1);
    const w = d.getDay();
    if (w !== 0 && w !== 6) k++;
  }
  return d;
}

/** When each stage happens for an order placed at `at`. A sorted list of times. */
export function stageTimes(at, shipDays = [5, 8]) {
  return [at, at + 18 * HOUR, at + 28 * HOUR, addBusinessDays(new Date(at), shipDays[0]).getTime()];
}

/**
 * Which stage an order is in now: the last stage whose time has passed.
 * The times are sorted, so this is an "upper bound" binary search: O(log s) for s stages.
 * With 4 stages a loop would do; the search is the pattern for a long event history
 * (a carrier's scan list can have dozens of events).
 */
export function currentStage(times, now) {
  let lo = 0;
  let hi = times.length - 1;
  let ans = 0;
  while (lo <= hi) {
    const mid = (lo + hi) >> 1;
    if (times[mid] <= now) {
      ans = mid;
      lo = mid + 1;
    } else {
      hi = mid - 1;
    }
  }
  return ans;
}

/**
 * Orders indexed by "number|email" so a lookup is one hash-map read: O(1).
 * Both must match, so knowing only someone's order number shows nothing.
 */
export function buildOrderIndex(orders) {
  const index = new Map();
  for (const o of orders) index.set(`${o.num.trim().toUpperCase()}|${o.email.trim().toLowerCase()}`, o);
  return index;
}

export function lookupOrder(index, num, email) {
  return index.get(`${String(num).trim().toUpperCase()}|${String(email).trim().toLowerCase()}`) ?? null;
}
