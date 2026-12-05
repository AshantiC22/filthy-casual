// Money is stored as whole cents (integers), never as floating-point dollars.
// Why: 0.1 + 0.2 === 0.30000000000000004 in JavaScript. Adding prices as floats drifts;
// adding integers never does. Convert to dollars only when showing a price.

/** 26 -> 2600. Rounds to the nearest cent so 19.999 -> 2000. O(1). */
export function toCents(dollars) {
  return Math.round(Number(dollars) * 100);
}

/** 6013 -> "$60.13". O(1). */
export function formatCents(cents) {
  const sign = cents < 0 ? "−" : "";
  const abs = Math.abs(Math.trunc(cents));
  const dollars = Math.floor(abs / 100);
  const rest = String(abs % 100).padStart(2, "0");
  return `${sign}$${dollars.toLocaleString("en-US")}.${rest}`;
}

/** Percentage of an amount in cents, rounded half-up to a whole cent. 825 basis points = 8.25%. O(1). */
export function percentOf(cents, basisPoints) {
  return Math.round((cents * basisPoints) / 10000);
}
