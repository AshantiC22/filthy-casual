import { test } from "node:test";
import assert from "node:assert/strict";
import { stageFor } from "../src/lib/stage.js";

const fill = (w) => { const s = stageFor(w); return (s.design * s.zoom) / w; };
// Bands stretched by `bleed` must reach both screen edges.
const reachesEdges = (w) => { const s = stageFor(w); return (s.design + 2 * s.bleed) * s.zoom >= w && Math.abs((s.design + 2 * s.off) * s.zoom - w) < 1; };

test("phones: mobile design fills the screen", () => {
  for (const w of [360, 375, 390, 414, 430]) {
    assert.equal(stageFor(w).desktop, false);
    assert.ok(Math.abs(fill(w) - 1) < 0.01, `${w}px should fill`);
  }
});

test("tablets portrait: mobile design is capped, never ballooned", () => {
  for (const w of [600, 768, 820, 1000]) {
    assert.equal(stageFor(w).desktop, false);
    const f = fill(w); assert.ok(f >= 0.59 && f <= 0.87, `${w}px fill ${f}`);
  }
});

test("desktop: about a 55% browser-zoom look, never wider than the screen", () => {
  assert.equal(stageFor(1024).desktop, true);
  for (const w of [1024, 1280, 1366, 1440, 1509, 1536]) {
    const s = stageFor(w);
    assert.ok(s.zoom <= 0.72, `${w}px zoom ${s.zoom}`);
    assert.ok(fill(w) <= 1, `${w}px overflows`);
  }
});

test("big monitors keep the same proportion instead of shrinking to a strip", () => {
  for (const w of [1920, 2560, 3840]) assert.ok(Math.abs(fill(w) - 0.67) < 0.01, `${w}px`);
});

test("full-width bands always reach both screen edges", () => {
  for (const w of [360, 390, 768, 1023, 1024, 1366, 1509, 1920, 2560, 3840]) assert.ok(reachesEdges(w), `${w}px`);
});
