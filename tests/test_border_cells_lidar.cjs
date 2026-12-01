'use strict';
const assert = require('node:assert/strict');
const M = require('../assets/border-cells-lidar-model.js');
const near = (a, b, tolerance = 1e-9) => assert.ok(Math.abs(a - b) <= tolerance, `${a} != ${b}`);

// Analytic circle intersections and first-return occlusion by interior walls.
for (const angle of [0, 0.37, Math.PI, -2.1]) near(M.rayDistance(0, 0, angle, false), 2);
near(M.rayDistance(1.5, 0, 0, false), 0.5);
near(M.rayDistance(1.5, 0, Math.PI, false), 3.5);
near(M.rayDistance(0, 0, Math.PI / 4, true), Math.sqrt(2) * 0.70);
near(M.rayDistance(-1, 0, Math.PI / 2, true), 0.75);
near(M.rayDistance(0.5, 0, -Math.PI / 2, true), 0.70);
near(M.rayDistance(0, -0.8, Math.PI, true), 0.75);
assert.ok(Number.isNaN(M.rayDistance(2.1, 0, 0, false)));
for (const walls of [false, true]) {
  const rays = M.scan(0.1, -0.1, 0.37, walls);
  assert.equal(rays.length, 72);
  assert.ok(rays.every(ray => ray.valid && ray.range > 0 && ray.range <= 4));
  for (const ray of rays) {
    near(Math.hypot(ray.hitX - 0.1, ray.hitY + 0.1), ray.range);
    // Endpoints must actually lie on the enclosing wall or a partition.
    const boundaryError = Math.abs(Math.hypot(ray.hitX, ray.hitY) - M.R);
    const segmentError = Math.min(...M.WALLS.map(w => M.pointSegmentDistance(ray.hitX, ray.hitY, w)));
    assert.ok(Math.min(boundaryError, walls ? segmentError : Infinity) < 1e-8);
  }
  const turned = M.scan(0.1, -0.1, 0.37 + Math.PI, walls);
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

// Free navigation must remain reproducible, leave the centre, return to it,
// sample near boundaries, and never tunnel through a wall with its chassis.
for (const walls of [false, true]) {
  const paths = [];
  for (const seed of [23, 24]) {
    const e = M.createExplorer(seed, walls), duplicate = M.createExplorer(seed, walls);
    const bins = new Set(), quadrants = new Set();
    let nearOuter = 0, centre = 0, length = 0, stopped = 0;
    for (let i = 0; i < 5000; i++) {
      const oldX = e.x, oldY = e.y, oldHeading = e.heading;
      M.exploreStep(e); M.exploreStep(duplicate);
      near(e.x, duplicate.x); near(e.y, duplicate.y); near(e.heading, duplicate.heading);
      assert.ok(M.sweptClearance(oldX, oldY, e.x, e.y, walls) >= M.ROBOT_RADIUS + 0.015 - 1e-9);
      const moved = Math.hypot(e.x - oldX, e.y - oldY);
      assert.ok(moved <= 0.48 * M.DT + 1e-9, 'no position teleport');
      assert.ok(Math.abs(M.wrap(e.heading - oldHeading)) <= 1.8 * M.DT + 1e-9, 'bounded turning rate');
      length += moved;
      bins.add(Math.floor((e.x + 2) * 5) + 20 * Math.floor((e.y + 2) * 5));
      quadrants.add((e.x > 0 ? 1 : 0) + (e.y > 0 ? 2 : 0));
      if (Math.hypot(e.x, e.y) > 1.5) nearOuter++;
      if (i > 300 && Math.hypot(e.x, e.y) < 0.7) centre++;
      if (e.speed < 0.015) stopped++;
    }
    assert.equal(quadrants.size, 4);
    assert.ok(bins.size > 120, `coverage too narrow (${walls}, ${seed}): ${bins.size}`);
    assert.ok(nearOuter > 50 && centre > 80, 'must explore outer wall and return to centre');
    assert.ok(length > 50 && stopped < 700, 'must not become trapped at a partition endpoint');
    paths.push([e.x, e.y]);
  }
  assert.ok(Math.hypot(paths[0][0] - paths[1][0], paths[0][1] - paths[1][1]) > 0.05, 'seeds should differ');
}
console.log('Circular LiDAR model passed: first returns, sensor-only encoding, LIF dynamics, seeded coverage, and swept chassis collision safety.');
