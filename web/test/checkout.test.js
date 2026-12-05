import { test } from "node:test";
import assert from "node:assert/strict";
import { luhn, cardBrand, formatCard, validateCheckout, isExpired, applyPromo, orderTotals, instalment } from "../src/lib/checkout.js";

test("luhn accepts real test cards and rejects one-digit typos", () => {
  for (const ok of ["4242424242424242", "5555555555554444", "378282246310005", "6011111111111117"]) assert.equal(luhn(ok), true, ok);
  const card = "4242424242424242";
  for (let i = 0; i < card.length; i++) {
    for (let d = 0; d <= 9; d++) {
      if (String(d) === card[i]) continue;
      const typo = card.slice(0, i) + d + card.slice(i + 1);
      assert.equal(luhn(typo), false, `typo at ${i}: ${typo}`);
    }
  }
  assert.equal(luhn(""), false);
  assert.equal(luhn("4242 4242"), false);
});

test("card brand and formatting", () => {
  assert.equal(cardBrand("4242"), "Visa");
  assert.equal(cardBrand("5555"), "Mastercard");
  assert.equal(cardBrand("2221"), "Mastercard");
  assert.equal(cardBrand("3782"), "Amex");
  assert.equal(cardBrand("6011"), "Discover");
  assert.equal(cardBrand("9999"), "");
  assert.equal(formatCard("4242424242424242"), "4242 4242 4242 4242");
  assert.equal(formatCard("378282246310005"), "3782 822463 10005");
  assert.equal(formatCard("4242-4242"), "4242 4242");
});

const GOOD = { email: "you@email.com", first: "A", last: "C", address: "1 Main St", city: "Austin", state: "TX", zip: "78701",
  pay: "card", card: "4242 4242 4242 4242", exp: "12 / 30", cvc: "123", now: new Date("2026-12-05") };

test("a complete form has no errors; each broken field reports its own", () => {
  assert.deepEqual(validateCheckout(GOOD), {});
  assert.equal(validateCheckout({ ...GOOD, email: "you@email" }).email, "Enter a valid email");
  assert.equal(validateCheckout({ ...GOOD, zip: "7870" }).zip, "5 digits");
  assert.equal(validateCheckout({ ...GOOD, zip: "78701-1234" }).zip, undefined);
  assert.equal(validateCheckout({ ...GOOD, card: "4242424242424241" }).card, "Check the number");
  assert.equal(validateCheckout({ ...GOOD, card: "378282246310005", cvc: "123" }).cvc, "4 digits");
  assert.equal(validateCheckout({ ...GOOD, exp: "13 / 30" }).exp, "MM / YY");
  assert.equal(validateCheckout({ ...GOOD, exp: "11 / 26" }).exp, "Card expired");
  assert.equal(validateCheckout({ ...GOOD, pay: "klarna", card: "" }).card, undefined);
});

test("a card is valid through the end of its expiry month", () => {
  assert.equal(isExpired("12 / 26", new Date("2026-12-31T23:59:00")), false);
  assert.equal(isExpired("12 / 26", new Date("2027-01-01T00:00:00")), true);
});

test("promo codes are case-insensitive and unknown codes are null", () => {
  assert.deepEqual(applyPromo(" drop01 "), { code: "DROP01", pct: 10 });
  assert.equal(applyPromo("FREE"), null);
});

const LINES = [{ qty: 1, priceCents: 2600 }, { qty: 1, priceCents: 2400 }];

test("order totals match the canvas sample order (FC-48213: $60.13)", () => {
  const t = orderTotals({ lines: LINES, hasAddress: true });
  assert.deepEqual(t, { subtotalCents: 5000, discountCents: 0, netCents: 5000, shippingCents: 600, freeShipping: false, taxCents: 413, totalCents: 6013 });
});

test("tax waits for an address; the discount comes off before tax and the free-shipping check", () => {
  assert.equal(orderTotals({ lines: LINES }).taxCents, null);
  const promo = applyPromo("DROP01");
  const t = orderTotals({ lines: [{ qty: 4, priceCents: 2600 }], promo, hasAddress: true }); // $104 - 10% = $93.60
  assert.equal(t.discountCents, 1040);
  assert.equal(t.netCents, 9360);
  assert.equal(t.freeShipping, false); // $104 before the code, but $93.60 after it
  assert.equal(t.shippingCents, 600);
  assert.equal(t.taxCents, 772); // 8.25% of 93.60 = 7.722
});

test("free standard shipping from $100; express is never free", () => {
  const big = [{ qty: 4, priceCents: 2600 }];
  assert.equal(orderTotals({ lines: big }).shippingCents, 0);
  assert.equal(orderTotals({ lines: big, method: "express" }).shippingCents, 1500);
});

test("pay-in-4 rounds up so the parts always cover the total", () => {
  assert.equal(instalment(6013), 1504);
  assert.ok(instalment(6013) * 4 >= 6013);
});
