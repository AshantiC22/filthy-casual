// Shop grid logic: collections, filters, facet counts, sorting, and the help-page search.
// Ported from tools/canvas/shop.py and tools/canvas/pages.py.
//
// Notation: n = products, f = active filter groups, v = values shown in the filter panel.

/** Does a product belong to a collection tab? O(1). */
export function inCollection(p, col) {
  if (!col || col === "all") return true;
  if (col === "signature") return !!p.signature;
  return p.collection === col;
}

const available = (p, size) => p.sizes.includes(size) && !p.soldOut.includes(size);
const colours = (p) => [].concat(p.colour);

/**
 * One product against the filters. `skip` leaves one filter group out, which is exactly
 * what a facet count needs ("how many would match if I also ticked this box?").
 * Filters are AND across groups and OR inside a group (Tees OR Tanks, AND size M).
 */
export function matches(p, f, skip = null) {
  if (skip !== "cats" && f.cats?.length && !f.cats.includes(p.cat)) return false;
  if (skip !== "sizes" && f.sizes?.length && !f.sizes.some((z) => available(p, z))) return false;
  if (skip !== "colours" && f.colours?.length && !colours(p).some((c) => f.colours.includes(c))) return false;
  if (skip !== "sale" && f.sale && !p.wasCents) return false;
  return true;
}

/** Products in the tab that pass every filter. O(n·f). */
export function filterProducts(all, f) {
  return all.filter((p) => inCollection(p, f.col) && matches(p, f));
}

/**
 * Sort without mutating. Array.prototype.sort is stable (ES2019), so products with the
 * same price keep their catalogue order. O(n log n) time, O(n) space for the copy.
 */
export function sortProducts(list, sort) {
  const order = new Map(list.map((p, i) => [p.id, i])); // position lookup in O(1) instead of indexOf's O(n)
  const byPos = (a, b) => order.get(a.id) - order.get(b.id);
  const copy = list.slice();
  if (sort === "low") return copy.sort((a, b) => a.priceCents - b.priceCents || byPos(a, b));
  if (sort === "high") return copy.sort((a, b) => b.priceCents - a.priceCents || byPos(a, b));
  if (sort === "new") return copy.sort((a, b) => (b.isNew ? 1 : 0) - (a.isNew ? 1 : 0) || byPos(a, b));
  return copy; // "featured": catalogue order
}

/**
 * Facet counts, the straightforward way (what the canvas does):
 * for every value in every group, filter the whole tab again. O(v·n·f).
 * Kept as the reference the fast version is tested against.
 */
export function facetCountsNaive(all, f, groups) {
  const base = all.filter((p) => inCollection(p, f.col));
  const out = {};
  for (const [group, values] of Object.entries(groups)) {
    out[group] = {};
    for (const v of values) {
      out[group][v] = base.filter((p) => matches(p, f, group) && hasValue(p, group, v)).length;
    }
  }
  return out;
}

/**
 * Facet counts in one pass over the products: O(n·(f + k)) where k is the number of
 * facet values one product has (its sizes + colours + category), instead of O(v·n·f).
 * For each product, test each group with that group skipped once, then add 1 to every
 * value the product carries in that group. Hash maps make each increment O(1).
 */
export function facetCounts(all, f, groups) {
  const out = {};
  for (const [group, values] of Object.entries(groups)) {
    out[group] = Object.fromEntries(values.map((v) => [v, 0]));
  }
  for (const p of all) {
    if (!inCollection(p, f.col)) continue;
    for (const group of Object.keys(groups)) {
      if (!matches(p, f, group)) continue;
      for (const v of valuesOf(p, group)) {
        if (v in out[group]) out[group][v] += 1;
      }
    }
  }
  return out;
}

function valuesOf(p, group) {
  if (group === "cats") return [p.cat];
  if (group === "sizes") return p.sizes.filter((z) => !p.soldOut.includes(z));
  if (group === "colours") return [...new Set(colours(p))];
  if (group === "sale") return p.wasCents ? [true] : [];
  return [];
}

function hasValue(p, group, v) {
  return valuesOf(p, group).includes(v);
}

/**
 * Help-page search: every word typed must appear somewhere in the question or answer
 * (AND search, case-insensitive). O(w·L) per item for w words and L characters.
 * Fine for a few dozen FAQs; a real search index (inverted index: word -> items)
 * would be the move at thousands of articles.
 */
export function searchFaq(items, query) {
  const words = String(query ?? "").toLowerCase().split(/\s+/).filter(Boolean);
  if (!words.length) return items;
  return items.filter((it) => {
    const hay = `${it.q} ${it.a}`.toLowerCase();
    return words.every((w) => hay.includes(w));
  });
}
