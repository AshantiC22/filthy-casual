import { test } from "node:test";
import assert from "node:assert/strict";
import { addItem, setQty, removeItem, bagTotals, freeShippingProgress, serialize, deserialize, variantKey, MAX_QTY } from "../src/lib/cart.js";
import { toCents, formatCents, percentOf } from "../src/lib/money.js";

const TEE = { id: "sig-tee", name: "Signature Tee", colour: "Black", priceCents: 2600 };
const CUT = { id: "sig-cutoff", name: "Signature Cutoff", colour: "Coffee", priceCents: 2400 };

test("money: integer cents avoid float drift", () => {
  assert.equal(0.1 + 0.2 === 0.3, false); // the reason this module exists
  assert.equal(toCents(0.1) + toCents(0.2), toCents(0.3));
  assert.equal(formatCents(6013), "$60.13");
  assert.equal(formatCents(5), "$0.05");
  assert.equal(formatCents(-500), "−$5.00");
  assert.equal(formatCents(123456), "$1,234.56");
  assert.equal(percentOf(5000, 825), 413); // 8.25% of $50 = $4.125 -> $4.13
});

test("adding the same variant twice bumps the quantity instead of adding a line", () => {
  let bag = new Map();
  bag = addItem(bag, TEE, "L");
  bag = addItem(bag, TEE, "L");
  bag = addItem(bag, TEE, "M");
  assert.equal(bag.size, 2);
  assert.equal(bag.get(variantKey("sig-tee", "L")).qty, 2);
});

test("bag functions never mutate their input (React needs a new reference)", () => {
  const a = addItem(new Map(), TEE, "L");
  const b = addItem(a, TEE, "L");
  assert.notEqual(a, b);
  assert.equal(a.get("sig-tee:L").qty, 1);
  assert.equal(b.get("sig-tee:L").qty, 2);
});

test("insertion order is kept (Map remembers it)", () => {
  let bag = addItem(new Map(), CUT, "M");
  bag = addItem(bag, TEE, "L");
  bag = addItem(bag, CUT, "M"); // updating does not move the line
  assert.deepEqual([...bag.keys()], ["sig-cutoff:M", "sig-tee:L"]);
});

test("setQty: clamps, floors, and removes at zero; unknown keys are a no-op", () => {
  let bag = addItem(new Map(), TEE, "L");
  bag = setQty(bag, "sig-tee:L", 99);
  assert.equal(bag.get("sig-tee:L").qty, MAX_QTY);
  bag = setQty(bag, "sig-tee:L", 2.7);
  assert.equal(bag.get("sig-tee:L").qty, 2);
  const same = setQty(bag, "nope:XL", 3);
  assert.equal(same, bag);
  bag = removeItem(bag, "sig-tee:L");
  assert.equal(bag.size, 0);
});

test("totals count items, not lines", () => {
  let bag = addItem(new Map(), TEE, "L", 2);
  bag = addItem(bag, CUT, "M");
  assert.deepEqual(bagTotals(bag), { count: 3, subtotalCents: 2 * 2600 + 2400 });
});

test("free shipping progress", () => {
  assert.deepEqual(freeShippingProgress(7600), { leftCents: 2400, pct: 76, unlocked: false });
  assert.equal(freeShippingProgress(10000).unlocked, true);
  assert.equal(freeShippingProgress(25000).pct, 100);
});

test("storage round trip, and bad data gives an empty bag instead of a crash", () => {
  let bag = addItem(new Map(), TEE, "L", 2);
  bag = addItem(bag, CUT, "S");
  const back = deserialize(serialize(bag));
  assert.deepEqual([...back.entries()], [...bag.entries()]);
  assert.equal(deserialize("not json").size, 0);
  assert.equal(deserialize(JSON.stringify({ v: 0, lines: [] })).size, 0);
  assert.equal(deserialize(JSON.stringify({ v: 1, lines: [{ id: "x", size: "M", priceCents: 1.5, qty: 1 }] })).size, 0);
});

test("addItem refuses a product without a size", () => {
  assert.throws(() => addItem(new Map(), TEE, ""));
});
