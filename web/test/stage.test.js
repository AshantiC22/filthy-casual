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
    assert.ok(s.zoom <= 1.33, `${w}px zoom ${s.zoom}`);
  }
});

test("laptops: desktop design never goes above true size", () => {
  assert.equal(stageFor(1024).desktop, true);
  for (const w of [1024, 1280, 1366, 1440, 1536, 1680]) assert.ok(stageFor(w).zoom <= 1);
  assert.equal(stageFor(1920).zoom, 1);
  assert.ok(Math.abs(fill(1920) - 0.75) < 0.001);
});

test("big monitors keep a 75% view instead of shrinking to a strip", () => {
  for (const w of [2560, 3440, 3840]) assert.ok(Math.abs(fill(w) - 0.75) < 0.01, `${w}px`);
});
