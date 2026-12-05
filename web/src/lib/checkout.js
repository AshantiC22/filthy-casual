// Checkout rules, as pure functions. Ported from the canvas checkout (tools/canvas/checkout.py)
// and switched to whole cents. In production Stripe confirms the card and Stripe Tax returns
// the real tax; these functions drive the form and the order summary the shopper sees.

import { percentOf } from "./money.js";

export const PROMOS = new Map([["DROP01", 10]]); // code -> percent off. Hash map: O(1) lookup.
export const SHIPPING = {
  standard: { cents: 600, freeFromCents: 10000, days: [5, 8] },
  express: { cents: 1500, freeFromCents: null, days: [2, 3] },
};
export const TAX_BASIS_POINTS = 825; // stand-in 8.25% until Stripe Tax is wired in

/**
 * Luhn checksum (the "mod 10" check every card number passes).
 * Walk the digits right to left, double every second one, subtract 9 if it went over 9,
 * and the total must be a multiple of 10. Catches every single-digit typo and most swaps.
 * O(d) time for d digits, O(1) space.
 */
export function luhn(digits) {
  if (!/^\d+$/.test(digits)) return false;
  let sum = 0;
  let double = false;
  for (let i = digits.length - 1; i >= 0; i--) {
    let n = digits.charCodeAt(i) - 48;
    if (double) {
      n *= 2;
      if (n > 9) n -= 9;
    }
    sum += n;
    double = !double;
  }
  return sum % 10 === 0;
}

/** Card brand from its first digits (IIN ranges). O(1). */
export function cardBrand(digits) {
  if (/^4/.test(digits)) return "Visa";
  if (/^(5[1-5]|2[2-7])/.test(digits)) return "Mastercard";
  if (/^3[47]/.test(digits)) return "Amex";
  if (/^6(011|5)/.test(digits)) return "Discover";
  return "";
}

/** "4242424242424242" -> "4242 4242 4242 4242"; Amex groups 4-6-5. O(d). */
export function formatCard(input) {
  const d = String(input).replace(/\D/g, "");
  if (/^3[47]/.test(d)) {
    const x = d.slice(0, 15);
    return [x.slice(0, 4), x.slice(4, 10), x.slice(10)].filter(Boolean).join(" ");
  }
  return d.slice(0, 16).replace(/(\d{4})(?=\d)/g, "$1 ");
}

const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const ZIP = /^\d{5}(-\d{4})?$/;

/** Field errors for the checkout form; an empty object means it can be submitted. O(fields). */
export function validateCheckout(f) {
  const e = {};
  for (const k of ["email", "first", "last", "address", "city", "state", "zip"]) if (!String(f[k] ?? "").trim()) e[k] = "Required";
  if (f.email && !EMAIL.test(f.email)) e.email = "Enter a valid email";
  if (f.zip && !ZIP.test(f.zip)) e.zip = "5 digits";
  if (f.pay === "card" || f.pay === undefined) {
    const d = String(f.card ?? "").replace(/\D/g, "");
    const amex = /^3[47]/.test(d);
    if (!d) e.card = "Required";
    else if (d.length !== (amex ? 15 : 16) || !luhn(d)) e.card = "Check the number";
    const exp = String(f.exp ?? "");
    if (!/^(0[1-9]|1[0-2])\s*\/\s*\d{2}$/.test(exp)) e.exp = "MM / YY";
    else if (isExpired(exp, f.now ?? new Date())) e.exp = "Card expired";
    const cvc = String(f.cvc ?? "");
    if (!cvc) e.cvc = "Required";
    else if (!/^\d+$/.test(cvc) || cvc.length !== (amex ? 4 : 3)) e.cvc = amex ? "4 digits" : "3 digits";
  }
  return e;
}

/** A card is good through the last day of its expiry month. O(1). */
export function isExpired(exp, now) {
  const [mm, yy] = exp.split("/").map((s) => parseInt(s.trim(), 10));
  const endOfMonth = new Date(2000 + yy, mm, 1); // first moment of the month after
  return now >= endOfMonth;
}

/** Look up a promo code, case-insensitive. Returns { code, pct } or null. O(1). */
export function applyPromo(code) {
  const c = String(code ?? "").trim().toUpperCase();
  return PROMOS.has(c) ? { code: c, pct: PROMOS.get(c) } : null;
}

/**
 * The order summary. Every amount is whole cents.
 * Order of operations matches the canvas: discount on the subtotal, free standard shipping
 * decided on the discounted amount, tax on the discounted amount (not on shipping),
 * and tax only once there is a state + ZIP to tax against.
 * O(n) for n bag lines.
 */
export function orderTotals({ lines, promo = null, method = "standard", hasAddress = false }) {
  const subtotalCents = lines.reduce((n, l) => n + l.qty * l.priceCents, 0);
  const discountCents = promo ? percentOf(subtotalCents, promo.pct * 100) : 0;
  const netCents = subtotalCents - discountCents;
  const ship = SHIPPING[method] ?? SHIPPING.standard;
  const freeShipping = ship.freeFromCents !== null && netCents >= ship.freeFromCents;
  const shippingCents = netCents === 0 || freeShipping ? 0 : ship.cents;
  const taxCents = hasAddress ? percentOf(netCents, TAX_BASIS_POINTS) : null;
  const totalCents = netCents + shippingCents + (taxCents ?? 0);
  return { subtotalCents, discountCents, netCents, shippingCents, freeShipping, taxCents, totalCents };
}

/** Pay-in-4 instalment: round UP so four payments always cover the total. O(1). */
export const instalment = (totalCents, parts = 4) => Math.ceil(totalCents / parts);
