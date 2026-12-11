'use strict';
const assert = require('node:assert/strict');
const {Engine} = require('../simulator/tmaze/engine.js');
const Spatial = require('../simulator/tmaze/spatial.js');
const {makeRecord} = require('../simulator/tmaze/experiment.js');

function run(engine, seconds) {
  engine.running = true;
  engine.advance(seconds);
  engine.running = false;
  return engine.snapshot();
}

function assertFresh(engine, gridCount, mode) {
  const state = engine.snapshot();
  assert.equal(state.status, 'paused');
  assert.equal(state.time, 0);
  assert.equal(state.spatial.time_s, 0);
  assert.deepEqual(state.pose, [0, 0, Math.PI / 2]);
  assert.deepEqual(state.trajectory, [[0, 0, 0, Math.PI / 2]]);
  assert.equal(state.path, 0);
  assert.equal(state.rewards, 0);
  assert.equal(state.targetsVisited, 0);
  assert.equal(state.totalSpikes, 0);
  assert.equal(state.spatial.total_spikes, 0);
  assert.deepEqual(state.spikes, []);
  assert.deepEqual(state.spatial.spikes, []);
  assert.deepEqual(state.spatial.maps, []);
  assert(state.spatial.counts.every(value => value === 0));
  assert.equal(state.spatial.config.n_grid, gridCount);
  assert.equal(state.spatial.place_mode, mode);
  assert.equal(state.spatial.counts.length, gridCount + 18);
  assert.equal(state.model.grid_neurons, gridCount);
}

// A frozen position should produce the declared 40 Hz peak in both a grid cell
// and its colocated Gaussian place cell, up to one initial-condition event.
const bank = new Spatial.Bank('reference', 12);
bank.hold([0, 0]);
for (let step = 0; step < 5000; step++) bank.step();
const fixed = bank.snapshot();
assert.equal(fixed.targets_hz[0], 40);
assert.equal(fixed.targets_hz[23], 40);
assert(Math.abs(fixed.counts[0] - 200) <= 1);
assert(Math.abs(fixed.counts[23] - 200) <= 1);
assert(Math.abs(fixed.maps.reduce((sum, row) => sum + row[1], 0) - 5) < 1e-9);

// Fixed simulation steps make results independent of display batching. The
// 90 s run includes random exploration after the two compulsory arm visits.
const whole = new Engine(7, 90), chunked = new Engine(7, 90), otherSeed = new Engine(8, 90);
whole.running = chunked.running = otherSeed.running = true;
whole.advance(90);
for (let part = 0; part < 180; part++) chunked.advance(.5);
otherSeed.advance(90);
assert.deepEqual(whole.snapshot(), chunked.snapshot());
assert.equal(whole.armEndsVisited, 2);
assert.notDeepEqual(whole.snapshot().trajectory, otherSeed.snapshot().trajectory);

// Population/source changes start a whole new paused experiment, preserve the
// requested seed/duration, and never leave a partially applied invalid choice.
const changing = new Engine(17, 120);
run(changing, 3.2);
changing.setGridCount(24);
assertFresh(changing, 24, 'pattern');
assert.equal(changing.seed, 17);
assert.equal(changing.duration, 120);
let reset = changing.snapshot().session.reset_history.at(-1);
assert.equal(reset.reason, 'grid_population_changed');
assert.equal(reset.previous_session.time_s, 3.2);
assert.equal(reset.previous_session.grid_neurons, 12);
const beforeInvalid = changing.snapshot();
assert.throws(() => changing.setPlaceMode('mapped'), /Expanded grid/);
assert.deepEqual(changing.snapshot(), beforeInvalid);
assert.throws(() => changing.setGridCount(18), /Grid population/);
assert.deepEqual(changing.snapshot(), beforeInvalid);

run(changing, 1);
changing.setGridCount(36);
assertFresh(changing, 36, 'pattern');
changing.reset();
assertFresh(changing, 36, 'pattern');
assert.equal(changing.seed, 17);
assert.equal(changing.duration, 120);
assert.equal(changing.snapshot().session.reset_history.at(-1).reason, 'manual_reset');
changing.setGridCount(12);
for (const mode of ['reference', 'mapped', 'coincidence', 'pattern']) {
  run(changing, .1);
  changing.setPlaceMode(mode);
  assertFresh(changing, 12, mode);
  assert.equal(changing.snapshot().session.reset_history.at(-1).reason, 'place_source_changed');
}

// Exercise the exact pure builder used by Save experiment, including the
// legacy fields and the common envelope, for every supported configuration.
const configurations = [[12, 'reference'], [12, 'mapped'], [12, 'coincidence'], [12, 'pattern'], [24, 'pattern'], [36, 'pattern']];
globalThis.NEAI_BUILD = {source_commit: 'tmaze-test-revision', built_at: '2026-12-11T00:00:00Z', dirty: false};
for (const [count, mode] of configurations) {
  const engine = new Engine(23, 10);
  engine.setGridCount(count);
  engine.setPlaceMode(mode);
  const state = run(engine, 5.2);
  const record = makeRecord(state, {map_view: 'observed'});
  const expectedTrace = mode === 'reference' ? null : mode === 'pattern' ? .6 : .15;
  assert.equal(record.schema, 'neai.experiment.v1');
  assert.equal(record.experiment.id, 'tmaze-neural-lab');
  assert.equal(record.provenance.source_commit, 'tmaze-test-revision');
  assert.equal(record.configuration.seed, 23);
  assert.equal(record.configuration.duration_s, 10);
  assert.equal(record.configuration.model.grid_neurons, count);
  assert.equal(record.model.grid_neurons, count);
  assert.equal(record.model.spatial_neurons, count + 18);
  assert.equal(record.model.total_neurons, count + 18 + 36);
  assert.equal(record.model.grid_trace_tau_s, expectedTrace);
  assert.deepEqual(record.configuration.model, record.model);
  assert.equal(record.configuration.spatial.grid.length, count);
  assert.equal(record.configuration.spatial.place_mode, mode);
  assert.equal(record.configuration.spatial.neural_parameters.presynaptic_trace_tau_s, expectedTrace);
  assert.equal(record.results.spatial.counts.length, count + 18);
  assert.equal(record.state.time_s, record.state.spatial_time_s);
  assert.equal(record.protocol.raster_window_s, 4);
  assert(record.limitations.some(text => /most recent 4/.test(text)));
  assert.deepEqual(record.results.trajectory, record.trajectory);
  assert.deepEqual(record.results.spatial.maps, record.spatial.maps);
  assert(record.results.trajectory[0][0] === 0 && record.results.trajectory.at(-1)[0] === 5.2);
  assert(record.spikes.every(([time]) => time >= 1.2 - 1e-9));
  assert(record.spatial.spikes.every(([time]) => time >= 1.2 - 1e-9));
  assert(record.totalSpikes > record.spikes.length);
  assert.equal(record.provenance.reset_history.at(-1).configuration.grid_neurons, count);
  if (mode !== 'reference') {
    const mapping = record.configuration.spatial.grid_to_place_mapping;
    assert.equal(mapping.weights.length, 18);
    assert(mapping.weights.every(row => row.length === count));
  }
  const saved = JSON.stringify(record);
  run(engine, .1);
  assert.equal(JSON.stringify(record), saved, 'Saved records must be snapshots, not live array references.');
}
delete globalThis.NEAI_BUILD;
console.log('T-maze passed deterministic exploration, LIF peak-rate, all population/mode combinations, complete resets, and save-record checks.');
