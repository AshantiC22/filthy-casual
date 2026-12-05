import { test } from "node:test";
import assert from "node:assert/strict";
import { filterProducts, sortProducts, facetCounts, facetCountsNaive, searchFaq, inCollection } from "../src/lib/catalog.js";

const P = [
  { id: "sig-tee", cat: "Tees", collection: "street", signature: true, sizes: ["S", "M", "L", "XL", "XXL", "3XL"], soldOut: ["3XL"], colour: ["Black", "Grey", "Coffee", "Apricot"], priceCents: 2600, isNew: false },
  { id: "sig-cutoff", cat: "Tanks", collection: "gym", signature: true, sizes: ["S", "M", "L", "XL", "XXL"], soldOut: [], colour: ["Black", "Grey", "Coffee", "Blue"], priceCents: 2400, isNew: true },
];

test("collections: signature is a flag, gym/street are the collection field", () => {
  assert.deepEqual(P.filter((p) => inCollection(p, "gym")).map((p) => p.id), ["sig-cutoff"]);
  assert.equal(P.filter((p) => inCollection(p, "signature")).length, 2);
});

test("filters are AND across groups, OR inside a group; sold-out sizes don't match", () => {
  assert.deepEqual(filterProducts(P, { col: "all", cats: ["Tees", "Tanks"] }).length, 2);
  assert.deepEqual(filterProducts(P, { col: "all", colours: ["Apricot"] }).map((p) => p.id), ["sig-tee"]);
  assert.deepEqual(filterProducts(P, { col: "all", sizes: ["3XL"] }), []);
  assert.deepEqual(filterProducts(P, { col: "all", colours: ["Blue"], cats: ["Tees"] }), []);
});

test("sorting is stable and never mutates the input", () => {
  const before = P.map((p) => p.id);
  assert.deepEqual(sortProducts(P, "low").map((p) => p.id), ["sig-cutoff", "sig-tee"]);
  assert.deepEqual(sortProducts(P, "high").map((p) => p.id), ["sig-tee", "sig-cutoff"]);
  assert.deepEqual(sortProducts(P, "new").map((p) => p.id), ["sig-cutoff", "sig-tee"]);
  assert.deepEqual(P.map((p) => p.id), before);
  const ties = [{ id: "a", priceCents: 1 }, { id: "b", priceCents: 1 }, { id: "c", priceCents: 0 }];
  assert.deepEqual(sortProducts(ties, "low").map((p) => p.id), ["c", "a", "b"]);
});

// Deterministic pseudo-random generator (mulberry32) so a failing case can be replayed.
function rng(seed) {
  return () => {
    seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

test("one-pass facet counts equal the naive counts on 300 random catalogues and filter sets", () => {
  const CATS = ["Tees", "Tanks", "Shorts", "Hoodies"];
  const SIZES = ["XS", "S", "M", "L", "XL", "XXL"];
  const COLS = ["Black", "Grey", "Coffee", "Blue", "Apricot"];
  const groups = { cats: CATS, sizes: SIZES, colours: COLS, sale: [true] };
  const pickSome = (r, arr) => arr.filter(() => r() < 0.4);
  for (let seed = 1; seed <= 300; seed++) {
    const r = rng(seed);
    const all = Array.from({ length: 1 + Math.floor(r() * 40) }, (_, i) => {
      const sizes = pickSome(r, SIZES);
      return { id: "p" + i, cat: CATS[Math.floor(r() * CATS.length)], collection: r() < 0.5 ? "gym" : "street", signature: r() < 0.3,
        sizes, soldOut: pickSome(r, sizes), colour: pickSome(r, COLS), priceCents: 1000 + Math.floor(r() * 5000), wasCents: r() < 0.2 ? 9000 : null };
    });
    const f = { col: ["all", "gym", "street", "signature"][Math.floor(r() * 4)], cats: pickSome(r, CATS), sizes: pickSome(r, SIZES), colours: pickSome(r, COLS), sale: r() < 0.2 };
    assert.deepEqual(facetCounts(all, f, groups), facetCountsNaive(all, f, groups), `seed ${seed}`);
  }
});

test("FAQ search needs every word, in any order, any case", () => {
  const faq = [{ q: "How much is shipping?", a: "Standard is $6, free over $100." }, { q: "Can I return it?", a: "Within 30 days, unworn." }];
  assert.equal(searchFaq(faq, "").length, 2);
  assert.deepEqual(searchFaq(faq, "FREE shipping").map((x) => x.q), ["How much is shipping?"]);
  assert.deepEqual(searchFaq(faq, "free returns"), []);
});
