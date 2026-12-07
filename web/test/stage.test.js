import { test } from "node:test";
import assert from "node:assert/strict";
import { stageFor } from "../src/lib/stage.js";

const fill = (w) => { const s = stageFor(w); return (s.design * s.zoom) / w; };

test("phones: mobile design fills the screen", () => {
  for (const w of [360, 375, 390, 414, 430]) {
    const s = stageFor(w);
    assert.equal(s.desktop, false);
    assert.ok(Math.abs(fill(w) - 1) < 0.01, `${w}px should fill`);
  }
});

test("tablets portrait: mobile design is capped, never ballooned", () => {
  for (const w of [600, 768, 820, 1000]) {
    const s = stageFor(w);
    assert.equal(s.desktop, false);
    const f = fill(w); assert.ok(f >= 0.59 && f <= 0.87, `${w}px fill ${f}`);
  }
});

test("laptops: desktop design is never blown up", () => {
  assert.equal(stageFor(1024).desktop, true);
  for (const w of [1024, 1280, 1366, 1440]) assert.ok(stageFor(w).zoom <= 0.85, `${w}px`);
});

test("1920 screen matches the approved 67%-zoom look (~1230px page, 64% fill)", () => {
  const s = stageFor(1920);
  assert.ok(Math.abs(s.design * s.zoom - 1229) < 5);
  assert.ok(Math.abs(fill(1920) - 0.64) < 0.005);
});

test("big monitors keep the same 64% view instead of shrinking to a strip", () => {
  for (const w of [2560, 3440, 3840]) assert.ok(Math.abs(fill(w) - 0.64) < 0.01, `${w}px`);
});
