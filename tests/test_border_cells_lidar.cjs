'use strict';
const assert = require('node:assert/strict');
const M = require('../assets/border-cells-lidar-model.js');
const near = (a, b, tolerance = 1e-9) => assert.ok(Math.abs(a - b) <= tolerance, `${a} != ${b}`);

// Empty circular geometry: every return ends on the enclosing perimeter.
for (const angle of [0, 0.37, Math.PI, -2.1]) near(M.rayDistance(0, 0, angle), 2);
near(M.rayDistance(1.5, 0, 0), 0.5);
near(M.rayDistance(1.5, 0, Math.PI), 3.5);
near(M.rayDistance(0, 0, Math.PI / 4), 2);
near(M.rayDistance(-1, 0, Math.PI / 2), Math.sqrt(3));
assert.ok(Number.isNaN(M.rayDistance(2.1, 0, 0)));
for (const [x, y, heading] of [[0.1, -0.1, 0.37], [1.8, 0, 0.174], [-0.9, 1.2, -1.51]]) {
  const rays = M.scan(x, y, heading);
  assert.equal(rays.length, 360);
  assert.ok(rays.every(ray => ray.valid && ray.range > 0 && ray.range <= 4));
  for (let i = 0; i < rays.length; i++) {
    const ray = rays[i], next = rays[(i + 1) % rays.length];
    near(Math.hypot(ray.hitX - x, ray.hitY - y), ray.range);
    near(Math.hypot(ray.hitX, ray.hitY), M.R);
    near(M.wrap(next.bodyAngle - ray.bodyAngle), Math.PI / 180, 1e-12);
  }
  const nearest = M.nearestReading(rays).range;
  // One-degree scanning estimates closest distance without reading radial pose.
  assert.ok(nearest >= M.clearance(x, y) - 1e-10);
  assert.ok(nearest - M.clearance(x, y) < 1e-4);
  const turned = M.scan(x, y, heading + Math.PI);
  near(M.nearestReading(rays).range, M.nearestReading(turned).range);
}

// The encoder uses measured ranges only. Arbitrary world-coordinate metadata
// cannot alter the current, and absent/invalid returns never imply a near wall.
const closest = M.nearestReading([
  {range: 0.01, valid: false}, {range: 0.3, valid: true, hitX: 999, hitY: -999},
  {range: 1.2, valid: true}, {range: NaN, valid: true}, {range: -1, valid: true}
]);
near(closest.range, 0.3);
near(M.currentFromDistance(closest.range), (100 + 180 * Math.exp(-0.5 * (0.3 / 0.30) ** 2)) * 1e-12, 1e-20);
assert.equal(M.nearestReading([{range: NaN, valid: false}]), null);
assert.equal(M.currentFromDistance(undefined), 0);
assert.equal(M.currentFromDistance(NaN), 0);
near(M.currentFromDistance(0), 280e-12, 1e-20);
assert.throws(() => M.currentFromDistance(0.4, 0), /positive/);
const currents = [0.1, 0.3, 0.7, 1.5].map(d => M.currentFromDistance(d));
for (let i = 1; i < currents.length; i++) assert.ok(currents[i] < currents[i - 1]);
assert.equal(M.lifRate(150e-12), 0);
assert.equal(M.stepLIF(M.newLIF(), 100e-12, 1), 0);
assert.equal(M.stepLIF(M.newLIF(), 0, 1), 0);
const neuron = M.newLIF(), events = [];
const current = M.currentFromDistance(0.2);
const count = M.stepLIF(neuron, current, 5, 0.001, (v, fired, t) => {
  assert.ok(v >= M.EL && v < M.THRESHOLD);
  if (fired) events.push(t);
});
assert.equal(count, events.length);
assert.equal(neuron.spikes, count);
assert.ok(Math.abs(count / 5 - M.lifRate(current)) / M.lifRate(current) < 0.08);
assert.ok(events.every((t, i) => i === 0 || t - events[i - 1] >= M.REFRACTORY));
const chunked = M.newLIF();
for (let i = 0; i < 100; i++) M.stepLIF(chunked, current);
assert.equal(chunked.spikes, count);

// Random navigation must visit the centre and the perimeter. The actual LIF
// spike samples, rather than a prefilled ring, must cover many perimeter angles.
const paths = [];
for (const seed of [23, 24, 51]) {
  const e = M.createExplorer(seed), duplicate = M.createExplorer(seed), cell = M.newLIF();
  const bins = new Set(), quadrants = new Set(), perimeterSpikeAngles = new Set();
  let nearOuter = 0, centre = 0, length = 0, stopped = 0, spikes = 0;
  for (let i = 0; i < 3600; i++) {
    const oldX = e.x, oldY = e.y, oldHeading = e.heading;
    M.exploreStep(e);
    if (i < 300) {
      M.exploreStep(duplicate);
      near(e.x, duplicate.x); near(e.y, duplicate.y); near(e.heading, duplicate.heading);
    }
    assert.ok(M.sweptClearance(oldX, oldY, e.x, e.y) >= M.ROBOT_RADIUS + 0.015 - 1e-9);
    const moved = Math.hypot(e.x - oldX, e.y - oldY);
    assert.ok(moved <= 0.48 * M.DT + 1e-9, 'no position teleport');
    assert.ok(Math.abs(M.wrap(e.heading - oldHeading)) <= 1.8 * M.DT + 1e-9, 'bounded turning rate');
    length += moved;
    bins.add(Math.floor((e.x + 2) * 5) + 20 * Math.floor((e.y + 2) * 5));
    quadrants.add((e.x > 0 ? 1 : 0) + (e.y > 0 ? 2 : 0));
    const d = M.nearestReading(e.scan).range;
    const emitted = M.stepLIF(cell, M.currentFromDistance(d));
    spikes += emitted;
    if (d > 0.50) assert.equal(emitted, 0, 'border neuron must be silent far from the perimeter');
    if (emitted > 0) perimeterSpikeAngles.add(Math.min(23, Math.floor((Math.atan2(e.y, e.x) + Math.PI) / (2 * Math.PI) * 24)));
    if (d < 0.48) nearOuter++;
    if (i > 300 && Math.hypot(e.x, e.y) < 0.7) centre++;
    if (e.speed < 0.015) stopped++;
  }
  assert.equal(quadrants.size, 4);
  assert.ok(bins.size > 160, `coverage too narrow for seed ${seed}: ${bins.size}`);
  assert.ok(nearOuter > 700 && centre > 80, 'must sample near wall and return to centre');
  assert.ok(length > 40 && stopped < 100, 'must keep moving freely');
  assert.ok(spikes > 1500, `too few measured-range-driven border spikes for seed ${seed}: ${spikes}`);
  assert.ok(perimeterSpikeAngles.size >= 20, `insufficient perimeter activity for seed ${seed}: ${perimeterSpikeAngles.size}/24`);
  paths.push([e.x, e.y]);
}
assert.ok(Math.hypot(paths[0][0] - paths[1][0], paths[0][1] - paths[1][1]) > 0.05, 'seeds should differ');
console.log('Circular LiDAR model passed: empty circle, 360 one-degree rays, sensor-only LIF encoding, random exploration, perimeter spike coverage, and swept chassis safety.');
