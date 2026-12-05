import { test } from "node:test";
import assert from "node:assert/strict";
import { nearestIndex, snapTarget, pageTarget, easeOutQuart, glideMs, simulateGlide, predictGlide, smoothVelocity } from "../src/lib/rail.js";
import { addBusinessDays, addBusinessDaysSlow, stageTimes, currentStage, buildOrderIndex, lookupOrder, STAGES } from "../src/lib/orders.js";

const STEP = 342; // desktop card 330 + gap 12

test("nearest card and snap points", () => {
  assert.equal(nearestIndex(0, STEP, 3), 0);
  assert.equal(nearestIndex(170, STEP, 3), 0);
  assert.equal(nearestIndex(172, STEP, 3), 1);
  assert.equal(nearestIndex(99999, STEP, 3), 2);
  assert.equal(snapTarget(500, STEP, 2000), 342);
  assert.equal(snapTarget(1990, STEP, 1800), 1800); // never past the end
});

test("paging keeps one card in view for context and stays inside the track", () => {
  assert.equal(pageTarget(0, STEP, 4, +1, 5000), 3 * STEP);
  assert.equal(pageTarget(0, STEP, 4, -1, 5000), 0);
  assert.equal(pageTarget(0, STEP, 1, +1, 5000), STEP); // at least one card
  assert.equal(pageTarget(3 * STEP, STEP, 4, +1, 1500), 1500);
});

test("easing and duration", () => {
  assert.equal(easeOutQuart(0), 0);
  assert.equal(easeOutQuart(1), 1);
  assert.ok(easeOutQuart(0.5) > 0.9); // most of the move happens early
  assert.equal(glideMs(0), 420);
  assert.equal(glideMs(10000), 950);
});

test("velocity smoothing damps a single spike", () => {
  const v = smoothVelocity(0.5, 40, 10); // a 4 px/ms spike after 0.5 px/ms
  assert.ok(v < 4 && v > 0.5);
  assert.equal(smoothVelocity(1, 5, 0), 0.75 * 5 + 0.25); // dt guarded at 1 ms
});

test("the O(1) glide prediction matches the frame-by-frame simulation", () => {
  for (let v0 = -60; v0 <= 60; v0 += 0.75) {
    if (Math.abs(v0) < 1.5) continue; // below this the rail just snaps
    const a = simulateGlide(v0);
    const b = predictGlide(v0);
    assert.equal(b.frames, a.frames, `frames at v0=${v0}`);
    assert.ok(Math.abs(a.distance - b.distance) < 1e-6, `distance at v0=${v0}`);
  }
});

test("business days: the O(1) version matches the loop for every start day and n up to 60", () => {
  const start = new Date(2026, 10, 30, 15, 30); // a Monday
  for (let day = 0; day < 14; day++) {
    const d = new Date(start.getTime());
    d.setDate(d.getDate() + day);
    for (let n = 0; n <= 60; n++) {
      assert.equal(addBusinessDays(d, n).getTime(), addBusinessDaysSlow(d, n).getTime(), `start ${d.toDateString()} + ${n}`);
    }
  }
});

test("current stage is the last one whose time has passed (binary search)", () => {
  const at = new Date(2026, 11, 7, 10).getTime(); // Monday 10:00
  const t = stageTimes(at, [5, 8]);
  assert.equal(STAGES[currentStage(t, at)], "Confirmed");
  assert.equal(STAGES[currentStage(t, at + 19 * 3600e3)], "Packed");
  assert.equal(STAGES[currentStage(t, at + 30 * 3600e3)], "Shipped");
  assert.equal(STAGES[currentStage(t, t[3])], "Delivered");
  const many = Array.from({ length: 1000 }, (_, i) => i * 10);
  for (const now of [0, 5, 10, 9989, 9990, 99999]) {
    const linear = many.reduce((ans, x, i) => (x <= now ? i : ans), 0);
    assert.equal(currentStage(many, now), linear);
  }
});

test("order lookup needs both the number and the email", () => {
  const idx = buildOrderIndex([{ num: "FC-48213", email: "You@Email.com", total: 6013 }]);
  assert.equal(lookupOrder(idx, " fc-48213 ", "you@email.com ").total, 6013);
  assert.equal(lookupOrder(idx, "FC-48213", "someone@else.com"), null);
});
