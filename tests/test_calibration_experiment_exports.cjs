"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const exporter = require("../assets/calibration-experiment-export.js");
const records = require("../assets/experiment-export.js");

let tick = 0;
const history = exporter.createHistory(() => `2026-01-01T00:00:${String(tick++).padStart(2, "0")}Z`, 3);
const state = gain => ({ parameters: { gain }, model_options: { surfaces: "aligned" }, parameters_locked: false });
history.observe("initial_display", state(10));
history.observe("fit", state(12));
history.observe("select_B", state(12), { exposed: true, reason: "B displayed" });
history.observe("slider", state(14), { exposed: true });
history.observe("return_A", state(14));
history.observe("restore_fit", state(12));
const log = history.snapshot();
assert.equal(log.validation_exposed, true);
assert.equal(log.parameter_changes_after_validation_exposure, 2);
assert.equal(log.first_validation_exposure_reason, "B displayed");
assert.equal(log.total_actions, 6);
assert.equal(log.omitted_earlier_actions, 3);
assert.equal(log.initial_state.parameters.gain, 10);
assert.equal(log.actions.at(-1).after_validation_exposure, true);

const speedHistory = exporter.createHistory();
speedHistory.observe("initial_display", state(10), { exposed: true, reason: "Both curves visible" });
speedHistory.observe("fit_A", state(12), { exposed: true });
assert.equal(speedHistory.snapshot().parameter_changes_after_validation_exposure, 1);

const track = exporter.xyTrack({ x: new Float32Array([1, NaN]), y: new Float32Array([2, NaN]) }, 20);
assert.deepEqual(track.valid, [true, false]);
assert.deepEqual(track.x_cm, [1, null]);
assert.equal(track.clock.sample_count, 2);
const blank = exporter.map({ dwell: [0], counts: [0], rates: [NaN], peak: null });
assert.deepEqual(blank.rates_hz, [null]);

for (const [key, file] of Object.entries({ place: "place-calibration.html", grid: "grid-calibration.html", hd: "hd-calibration.html", border: "border-bjerknes-interactive.html", speed: "speed-calibration.html" })) {
  const html = fs.readFileSync(path.join(__dirname, "../assets", file), "utf8");
  assert.equal((html.match(/id="save-experiment"/g) || []).length, 1, file);
  assert(html.includes('id="export-status"'), file);
  for (const helper of ["experiment-build.js", "experiment-export.js", "calibration-experiment-export.js"]) assert(html.includes(helper), `${file}: ${helper}`);
  assert(html.includes(".zip"), `${file}: original teaching download retained`);
  const record = records.makeRecord({ experiment: { id: key, title: key, kind: "animal-calibration" },
    provenance: exporter.sources[key] || { dataset_version: "0.251111.2151" },
    configuration: { seed: null }, state: { interaction_history: log }, results: { track, blank } });
  assert.equal(record.schema, "neai.experiment.v1");
  assert(record.provenance.dataset_version);
  assert.equal(record.configuration.seed, null);
  assert.deepEqual(JSON.parse(JSON.stringify(record)).results.track.valid, [true, false]);
}

console.log("Calibration export utilities passed exposure-history, finite-array and five-page wiring checks.");
