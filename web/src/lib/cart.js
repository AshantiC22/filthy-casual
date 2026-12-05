// The bag, as pure functions. React's store (web/src/store.js) calls these and keeps the result.
//
// Data structure: a Map keyed by variant ("product:size").
//   - A JavaScript Map is a hash table that also remembers insertion order,
//     so lookups, adds and removes are O(1) on average and the bag still lists
//     items in the order they were added (a "linked hash map").
//   - The key makes duplicates impossible: adding the same tee in the same size
//     bumps the quantity instead of creating a second line.
//   - The canvas prototype used an array + findIndex, which is O(n) per add.
//     For a bag of a few lines that is just as fast in practice; the Map is
//     used for the uniqueness guarantee and clearer code, not for speed.
//
// Every function returns a NEW Map and never edits the one passed in.
// React re-renders when the reference changes, so immutability is what makes
// the UI update. Copying costs O(n), which is fine for n = bag lines.

import { percentOf } from "./money.js";

export const variantKey = (productId, size) => `${productId}:${size}`;
export const MAX_QTY = 10;

/** Add one of a product in a size. O(n) for the copy, O(1) for the lookup. */
export function addItem(bag, product, size, qty = 1) {
  if (!product?.id || !size) throw new Error("addItem needs a product with an id and a size");
  const next = new Map(bag);
  const key = variantKey(product.id, size);
  const line = next.get(key);
  if (line) {
    next.set(key, { ...line, qty: Math.min(MAX_QTY, line.qty + qty) });
  } else {
    next.set(key, {
      key,
      id: product.id,
      name: product.name,
      colour: product.colour ?? null,
      img: product.img ?? null,
      priceCents: product.priceCents,
      size,
      qty: Math.min(MAX_QTY, qty),
    });
  }
  return next;
}

/** Set a line's quantity; 0 or less removes it. Unknown keys are ignored. O(n). */
export function setQty(bag, key, qty) {
  if (!bag.has(key)) return bag;
  const next = new Map(bag);
  if (qty <= 0) next.delete(key);
  else next.set(key, { ...next.get(key), qty: Math.min(MAX_QTY, Math.floor(qty)) });
  return next;
}

export const removeItem = (bag, key) => setQty(bag, key, 0);

/** Count of items (not lines) and subtotal in cents. One pass: O(n) time, O(1) extra space. */
export function bagTotals(bag) {
  let count = 0;
  let subtotalCents = 0;
  for (const line of bag.values()) {
    count += line.qty;
    subtotalCents += line.qty * line.priceCents;
  }
  return { count, subtotalCents };
}

/** Progress toward free shipping, for the bag drawer's bar. O(1). */
export function freeShippingProgress(subtotalCents, thresholdCents = 10000) {
  return {
    leftCents: Math.max(0, thresholdCents - subtotalCents),
    pct: Math.min(100, (subtotalCents / thresholdCents) * 100),
    unlocked: subtotalCents >= thresholdCents,
  };
}

// ---- persistence: Map <-> JSON (localStorage only stores strings) ----
export function serialize(bag) {
  return JSON.stringify({ v: 1, lines: [...bag.values()] });
}

/** Rebuild a bag from storage. Bad or old data gives an empty bag instead of crashing the page. O(n). */
export function deserialize(text) {
  try {
    const data = JSON.parse(text);
    if (data?.v !== 1 || !Array.isArray(data.lines)) return new Map();
    const bag = new Map();
    for (const l of data.lines) {
      if (l && l.id && l.size && Number.isInteger(l.priceCents) && l.qty > 0) {
        bag.set(variantKey(l.id, l.size), { ...l, key: variantKey(l.id, l.size) });
      }
    }
    return bag;
  } catch {
    return new Map();
  }
}

export { percentOf };
