"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const root = path.resolve(__dirname, "..");
const { simulate, upperBound } = require("../assets/speed-replay.js");
const load = (file, name) => vm.runInNewContext(fs.readFileSync(path.join(root, "assets", file), "utf8") + `\n${name}`);
const data = load("speed-replay-data.js", "SpeedReplayData");
const tuning = load("speed-calibration-data.js", "speedCellRecording");

function constant(duration, step, speed = 0) {
  const times = Array.from({ length: Math.round(duration / step) + 1 }, (_, i) => i * step);
  return { times, valid: times.slice(1).map(() => true), speed_cm_s: times.slice(1).map(() => speed) };
}
function close(actual, expected, tolerance = 1e-9) {
  assert.ok(Math.abs(actual - expected) < tolerance, `${actual} differs from ${expected}`);
}

// Compare against the independent closed-form constant-current solution.
const params = { bias: .20, gain: 0, tau: 120, threshold: -50 };
const charge = .120 * Math.log(20 / 5), period = charge + .002;
const coarse = simulate(constant(2, 2), params);
const fine = simulate(constant(2, .02), params);
assert.equal(coarse.spikes.length, 1 + Math.floor((2 - charge) / period));
assert.equal(fine.spikes.length, coarse.spikes.length);
fine.spikes.forEach((spike, i) => { close(spike, charge + i * period); close(spike, coarse.spikes[i]); });
assert.ok(Array.from(fine.voltages).every(v => v >= -65 && v < -50));

// Subthreshold input is silent; increasing speed drives firing without rat events.
const driven = { bias: .12, gain: .32, tau: 120, threshold: -50 };
assert.equal(simulate(constant(2, .02), driven).spikes.length, 0);
assert.ok(simulate(constant(2, .02, 50), driven).spikes.length > 0);
const track = constant(2, .02, 25);
const original = simulate(track, driven).spikes;
assert.deepEqual(simulate({ ...track, spikes_s: [0, .01, .2, 1, 1.9] }, driven).spikes, original);

// A tracking gap emits no spikes, clears membrane history, and restarts charging.
const gap = { times: [0, .1, .3, 1], speed_cm_s: [0, null, 0], valid: [true, false, true] };
const restarted = simulate(gap, params);
close(restarted.spikes[0], .3 + charge);
assert.equal(restarted.voltages[2], -65);
assert.ok(restarted.spikes.every(t => t >= .3));

// Exported replay must reproduce the original counted spikes and occupancy bins.
assert.equal(data.session, tuning.session);
assert.equal(data.unit, tuning.unit);
assert.deepEqual(Array.from(data.blocks, b => b.spikes_s.length), [1127, 632]);
for (let blockIndex = 0; blockIndex < 2; blockIndex++) {
  const block = data.blocks[blockIndex], recorded = tuning[blockIndex ? "validation" : "calibration"];
  assert.equal(block.x_cm.length, block.times.length);
  assert.equal(block.y_cm.length, block.times.length);
  assert.equal(block.valid.length, block.times.length - 1);
  assert.equal(block.speed_cm_s.length, block.valid.length);
  const dwell = Array(10).fill(0), counts = Array(10).fill(0);
  const binOf = speed => speed >= 0 && speed <= 50 ? Math.min(9, Math.floor(speed / 5)) : -1;
  for (let i = 0; i < block.valid.length; i++) {
    assert.ok(block.times[i + 1] > block.times[i]);
    const bin = binOf(block.speed_cm_s[i]);
    if (block.valid[i] && bin >= 0) dwell[bin] += block.times[i + 1] - block.times[i];
  }
  for (const spike of block.spikes_s) {
    const i = upperBound(block.times, spike) - 1;
    assert.ok(i >= 0 && i < block.valid.length && block.valid[i]);
    const bin = binOf(block.speed_cm_s[i]);
    if (bin >= 0) counts[bin]++;
  }
  dwell.forEach((seconds, i) => close(seconds, recorded.occupancy_s[i], 1e-6));
  assert.deepEqual(counts, Array.from(recorded.spikes));
}
console.log("Speed replay passed analytic LIF timing, interval invariance, gap reset, independent spikes, and original-data reconciliation.");
