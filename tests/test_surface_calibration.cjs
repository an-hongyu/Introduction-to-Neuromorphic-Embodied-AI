'use strict';
const assert = require('node:assert/strict');
const M = require('../assets/surface-calibration-model.js');
const T = require('../assets/lab11-texture-data.js');
let passed = 0;
function test(name, fn) { fn(); passed++; console.log('ok ' + passed + ' - ' + name); }
function close(a, b, eps = 1e-10) { assert.ok(Math.abs(a - b) <= eps, `${a} versus ${b}, tolerance ${eps}`); }
function memoryEqual(a, b) { assert.deepEqual(a.gains, b.gains); assert.deepEqual(a.covariance, b.covariance); }
const appearance = (context, confidence = 1) => ({ context, confidence });
const packet = (u = 0.6, range = null, context = 'floor') => ({ dt: 0.05, u, range, appearance: appearance(context) });
const defaultRun = M.simulate();

test('real photographic pixels, neutral floor, and mixed footprint drive the fixed frontend', () => {
  assert.equal(T.provenance.asset, 'Carpet015');
  assert.match(T.provenance.originalSha256, /^[0-9a-f]{64}$/);
  assert.equal(T.carpet.data.length, 32 * 32 * 3);
  const camera = M.createPhotoSensor(T);
  const imageAt = x => camera({ x, carpetStart: 4, carpetEnd: 7, footprintLength: 0.2 });
  const carpet = M.extractAppearance(imageAt(5));
  const floor = M.extractAppearance(imageAt(2));
  const mixed = M.extractAppearance(imageAt(4));
  assert.equal(carpet.context, 'carpet');
  assert.equal(floor.context, 'floor');
  assert.equal(mixed.context, 'unknown');
  assert.ok(carpet.features.textureEdge > 0.0003);
  assert.ok(carpet.features.meanRGB[0] > carpet.features.meanRGB[1] + 0.15);
  close(mixed.features.redFraction, 0.5);
  // A class-looking extra property must not replace feature extraction.
  const poisoned = Object.assign(imageAt(2), { context: 'carpet', surface: 'carpet' });
  assert.equal(M.extractAppearance(poisoned).context, 'floor');
});

test('identical seed and configuration reproduce full sensor and estimator traces', () => {
  assert.deepEqual(defaultRun, M.simulate());
  const changed = M.simulate({ seed: 8 });
  assert.notEqual(defaultRun.trials.learning.samples[0].u, changed.trials.learning.samples[0].u);
});

test('independent RNG streams: enabling recall references or changing encoder noise does not change the world', () => {
  const referenceOn = M.simulate({ recallRange: true });
  const moreOdoNoise = M.simulate({ odoSigma: 0.10 });
  const a = defaultRun.trials.recall.samples, b = referenceOn.trials.recall.samples, d = moreOdoNoise.trials.recall.samples;
  assert.equal(a.length, b.length); assert.equal(a.length, d.length);
  for (let i = 0; i < a.length; i++) {
    assert.equal(a[i].xTrue, b[i].xTrue); assert.equal(a[i].u, b[i].u);
    assert.equal(a[i].rangeGenerated, b[i].rangeGenerated);
    assert.deepEqual(a[i].camera, b[i].camera);
    assert.equal(a[i].xTrue, d[i].xTrue);
    assert.equal(a[i].rangeGenerated, d[i].rangeGenerated);
  }
  assert.equal(defaultRun.trials.recall.metrics.referencesDelivered, 0);
  assert.ok(referenceOn.trials.recall.metrics.referencesDelivered > 60);
  assert.deepEqual(M.simulate({ recallReference: true }).trials, referenceOn.trials);
});

test('estimator adapter ignores all truth fields and consumes sensor-only packets', () => {
  const a = M.createEstimator(), b = M.createEstimator({ floorGain: 0.4, carpetGain: 1.4 });
  for (let i = 0; i < 100; i++) {
    const p = packet(0.5 + 0.1 * Math.sin(i), i % 5 === 4 ? 11 - (i + 1) * 0.025 : null);
    const q = Object.assign({}, p);
    for (const key of ['xTrue', 'trueX', 'gainTrue', 'surfaceTrue', 'wheelSpeed'])
      Object.defineProperty(q, key, { get() { throw new Error('Estimator read hidden truth: ' + key); } });
    assert.deepEqual(a.step(p), b.step(q));
  }
  assert.throws(() => a.step({ ...packet(), dt: Infinity }), /finite dt/);
});

test('without an independent reference, neither gain mean nor gain covariance can improve', () => {
  const e = M.createEstimator(), initial = e.exportMemory();
  for (let i = 0; i < 300; i++) e.step(packet(0.3 + 0.3 * Math.sin(i / 30), null,
    i < 80 ? 'floor' : i < 90 ? 'unknown' : i < 220 ? 'carpet' : 'floor'));
  memoryEqual(e.exportMemory(), initial);
  assert.ok(e.snapshot().positionSD > 0.1);
  const blue = { width: 2, height: 2, channels: 3, data: [20, 40, 220, 20, 40, 220, 20, 40, 220, 20, 40, 220] };
  const unknown = M.simulate({}, { sampleAppearance: () => blue });
  memoryEqual(unknown.memory.initial, unknown.memory.learned);
  assert.equal(unknown.trials.learning.metrics.contextUnknownFraction, 1);
});

test('current LiDAR cannot retroactively change current population speed or its integral', () => {
  const a = M.createEstimator(), b = M.createEstimator();
  for (let i = 0; i < 9; i++) { const p = packet(0.6, i === 4 ? 10.85 : null); a.step(p); b.step(p); }
  const aa = a.step(packet(0.6, 10.70)), bb = b.step(packet(0.6, 10.62));
  close(aa.predictiveSpeed, bb.predictiveSpeed);
  close(aa.speedDistance, bb.speedDistance);
  assert.deepEqual(aa.rates, bb.rates);
  assert.notEqual(aa.distance, bb.distance);
  assert.notEqual(aa.gains[0], bb.gains[0]);
});

test('learned scale survives known-fixture reset and improves held-out reference-free distance', () => {
  const { learned, final } = defaultRun.memory;
  close(learned.gains[0], 1, 0.04); close(learned.gains[1], 0.70, 0.04);
  memoryEqual(learned, final);
  const r = defaultRun.trials.recall;
  assert.ok(r.metrics.retained.speedDistanceRMSE < 0.25 * r.metrics.reset.speedDistanceRMSE);
  assert.ok(Math.abs(r.metrics.retained.finalSpeedDistanceError) < 0.3 * Math.abs(r.metrics.raw.finalDistanceError));
  assert.equal(r.metrics.gainUpdates, 0);
  for (const row of r.samples) memoryEqual({ gains: row.retained.gains,
    covariance: [[row.retained.covariance[1][1], row.retained.covariance[1][2]], [row.retained.covariance[2][1], row.retained.covariance[2][2]]] }, learned);
  for (const seed of [1, 2, 3, 9, 23]) {
    const trial = M.simulate({ seed }).trials.recall;
    assert.ok(trial.metrics.retained.speedDistanceRMSE < trial.metrics.reset.speedDistanceRMSE,
      'Matched recall did not improve in regression seed ' + seed);
  }
});

test('known-fixture reset keeps the full correlated gain posterior and discards only old pose', () => {
  const memory = { gains: [1.04, 0.73], covariance: [[0.03, 0.006], [0.006, 0.02]] };
  const e = M.createEstimator({}, memory);
  for (let i = 0; i < 20; i++) e.step(packet());
  assert.ok(e.snapshot().covariance[0][1] > 0);
  const before = e.exportMemory();
  const reset = e.resetPose();
  memoryEqual(e.exportMemory(), before);
  close(reset.distance, 0); close(reset.speedDistance, 0);
  assert.deepEqual(reset.covariance[0], [0, 0, 0]);
  assert.deepEqual(reset.covariance.slice(1).map(row => row[0]), [0, 0]);
  const exported = e.exportMemory(); exported.gains[0] = 99; exported.covariance[0][0] = 99;
  memoryEqual(e.exportMemory(), before);
});

test('mixed or changed context freezes gain updates until a fresh pure-context anchor', () => {
  const e = M.createEstimator();
  for (let i = 0; i < 10; i++) e.step(packet(0.6, i === 4 || i === 9 ? 11 - 0.025 * (i + 1) : null));
  assert.ok(e.snapshot().covariance[0][1] !== 0);
  const before = e.exportMemory();
  const unknown = e.step(packet(0.6, 10.3, 'unknown'));
  assert.equal(unknown.update, 'position-only'); memoryEqual(e.exportMemory(), before);
  e.step(packet(0.6, null, 'carpet')); e.step(packet(0.6, null, 'carpet'));
  const anchor = e.step(packet(0.6, 10.0, 'carpet'));
  assert.equal(anchor.update, 'reference-anchor'); assert.equal(anchor.gainUpdated, false);
  memoryEqual(e.exportMemory(), before);
  close(anchor.distance, 1); close(anchor.positionSD, M.DEFAULTS.lidarSigma);
  close(anchor.covariance[0][1], 0); close(anchor.covariance[0][2], 0);
  e.step(packet(0.6, null, 'carpet'));
  const changed = e.step(packet(0.6, 9.96, 'carpet'));
  assert.equal(changed.update, 'joint-update');
  assert.ok(changed.gainUpdated);
});

test('noise-free gains recover exactly and rate code is an actual unit-consistent 12-cell transform', () => {
  const clean = M.simulate({ odoSigma: 0, slipSigma: 0, lidarSigma: 0 });
  close(clean.memory.learned.gains[0], 1, 1e-9); close(clean.memory.learned.gains[1], 0.7, 1e-9);
  for (const v of [0, 0.001, 0.05, 0.3, 0.75, 1, 1.5]) {
    const rates = M.encodeSpeed(v);
    assert.equal(rates.length, 12);
    close(rates[0], 2 + 22 * v); close(rates[11], 4.75 + 66 * v);
    close(M.decodeSpeed(rates), v, 1e-12);
  }
  close(M.decodeSpeed(M.encodeSpeed(-0.1)), 0);
  for (const trial of Object.values(clean.trials)) {
    let previous = 0;
    for (const row of trial.samples) {
      assert.deepEqual(row.retained.rates, M.encodeSpeed(row.retained.predictiveSpeed));
      close(row.retained.speedDistance, previous + M.decodeSpeed(row.retained.rates) * clean.config.dt);
      previous = row.retained.speedDistance;
    }
  }
  // Boundary abstention and the one-step endpoint fixture remain explicit even
  // with noiseless sensors; this is not asserted to be a perfect odometry oracle.
  assert.ok(clean.trials.recall.metrics.retained.speedDistanceRMSE < 0.15);
});

test('covariance remains symmetric PSD, with sensor timing at 20 Hz / 4 Hz', () => {
  function determinant(p) {
    return p[0][0] * (p[1][1] * p[2][2] - p[1][2] * p[2][1]) -
      p[0][1] * (p[1][0] * p[2][2] - p[1][2] * p[2][0]) +
      p[0][2] * (p[1][0] * p[2][1] - p[1][1] * p[2][0]);
  }
  for (const trial of Object.values(defaultRun.trials)) for (const [i, row] of trial.samples.entries()) {
    close(row.t, (i + 1) * 0.05);
    assert.equal(row.referenceSample, (i + 1) % 5 === 0);
    for (const key of ['retained', 'reset']) {
      const p = row[key].covariance;
      for (let j = 0; j < 3; j++) {
        assert.ok(p[j][j] >= 0);
        for (let k = j + 1; k < 3; k++) {
          close(p[j][k], p[k][j]);
          assert.ok(p[j][j] * p[k][k] - p[j][k] ** 2 >= -1e-10);
        }
      }
      assert.ok(determinant(p) >= -1e-10);
    }
  }
});

test('one-way physical motion and the terminal fixture are explicit and never train stop-induced slip', () => {
  const run = M.simulate({ wheelSpeed: 0.2, carpetGain: 0.3, slipSigma: 0.5, maxDuration: 90 });
  for (const trial of Object.values(run.trials)) {
    let previous = 0;
    for (const row of trial.samples) {
      assert.ok(row.distanceTrue >= previous - 1e-12); assert.ok(row.vTrue >= 0);
      if (row.endpointIntervention) {
        assert.equal(row.range, null); assert.equal(row.retained.gainUpdated, false);
        assert.ok(row.endpointOvershoot >= 0);
        assert.ok(row.endpointOvershoot < row.vUnclampedTrue * run.config.dt + 1e-12);
        close(row.endpointOvershoot, previous + row.vUnclampedTrue * run.config.dt - (run.config.endX - run.config.startX));
      }
      previous = row.distanceTrue;
    }
    assert.equal(trial.metrics.endpointGuard, 1);
    close(trial.samples.at(-1).xTrue, run.config.endX);
  }
});

console.log(`Surface calibration: ${passed} meaningful checks passed.`);
