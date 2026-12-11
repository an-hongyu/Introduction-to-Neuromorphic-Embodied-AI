/* Current-run export utilities for the five recorded-animal calibration labs. */
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  root.NEAICalibrationExport = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const sources = {
    place: {
      dataset_doi: "10.5522/04/9926477.v1", dataset_version: "1", license: "CC0",
      subject: "rat 852", session: "852_11082017", unit: "r852_11082017_t7_c2", region: "CA1",
      source_member: "Summary data.zip/852_11082017.mat",
      source_member_sha256: "72753d24b69c4c49f459dde56cd6137b7028a805207043d22bc03f3adc885cb7",
      teaching_extract: "grieves-ca1-place-cell.zip",
      selection: "Teaching cell selected for a clear, repeatable field in both arena visits; this is not blind cell selection.",
    },
    grid: {
      dataset_doi: "10.6084/m9.figshare.16764508.v6", dataset_version: "6", license: "CC0",
      subject: "Rat R", session: "day 1 open field", unit: "spikes_mod1/81", region: "MEC–parasubiculum",
      source_member: "rat_r_day1_grid_modules_1_2_3.npz",
      source_member_sha256: "c7e5acbdcf1f7ec9c43dd1032b2a57cda2d69fdc7d0c904a237b2dceac65e5be",
      teaching_extract: "gardner-rat-r-grid-cell.zip",
      selection: "Teaching cell selected for stable visible fields across both blocks; this is not blind cell selection.",
    },
    hd: {
      dataset_doi: "10.6084/m9.figshare.22802861.v1", dataset_version: "1", license: "CC-BY-4.0",
      subject: "rat R762", session: "R762_190219_T2_sdata.mat/light1", unit: "rR762_19022019_t2_c1", region: "anteroventral thalamus",
      source_member: "DATA r762/R762_190219_T2_sdata.mat", source_archive: "DATA r762.zip",
      source_archive_sha256: "98cd1d65aecd1c6c6b8b9331e24761fd1aab1f9b8d78581547eb34e3801eecd4",
      teaching_extract: "lomi-r762-head-direction.zip", classification: "Author-labelled HDC; two halves of the same light trial.",
    },
    border: {
      dataset_doi: "10.5522/04/24864732", dataset_version: "unversioned DOI in the teaching extract", license: "CC-BY-4.0",
      subject: "adult rat 17051", session: "r17051_Adult_03", unit: "t6c1", region: "MEC",
      source_members: ["Results.mat", "Position_data.mat", "Results_shuffled.mat"], source_archive_sha256: null,
      teaching_extract: "rat-border-cell-bjerknes-data.zip",
      teaching_extract_sha256: "5afc9ae9d72d0354fe965038c545adbefcc0c03680f40216cca76c704aa310c6",
      classification: "Both baseline trials pass the archive's age-matched border-score and spatial-information cutoffs.",
    },
  };

  function clone(value) {
    return JSON.parse(JSON.stringify(value, (_, item) => ArrayBuffer.isView(item) ? Array.from(item) : item));
  }

  function createHistory(now = () => new Date().toISOString(), limit = 1000) {
    let initial = null, previous = null, firstExposure = null, firstExposureReason = null;
    let changesAfterExposure = 0, actions = 0;
    const events = [];
    function observe(action, state, exposure = {}) {
      const timestamp = now(), copy = clone(state);
      const parameters = JSON.stringify([copy.parameters, copy.model_options]);
      const changed = previous !== null && previous !== parameters;
      const afterExposure = firstExposure !== null;
      if (changed && afterExposure) changesAfterExposure++;
      if (exposure.exposed && firstExposure === null) {
        firstExposure = timestamp;
        firstExposureReason = exposure.reason;
      }
      initial ??= copy;
      previous = parameters;
      events.push({ sequence: ++actions, timestamp, action, parameter_changed: changed,
        after_validation_exposure: afterExposure, validation_available: Boolean(exposure.exposed), state: copy });
      if (events.length > limit) events.shift();
    }
    function snapshot() {
      return clone({ initial_state: initial, validation_exposed: firstExposure !== null,
        first_validation_exposure_at: firstExposure, first_validation_exposure_reason: firstExposureReason,
        parameter_changes_after_validation_exposure: changesAfterExposure,
        history_scope: "Actions in this loaded page only; exposure means validation plots were made available, not proof that they were read.",
        total_actions: actions, omitted_earlier_actions: actions - events.length, actions: events });
    }
    return { observe, snapshot };
  }

  function series(values, length = values?.length ?? 0) {
    return Array.from({ length }, (_, i) => Number.isFinite(values[i]) ? values[i] : null);
  }

  function xyTrack(track, dt, length = track.x.length) {
    return {
      clock: { unit: "ms", first_sample: 0, step: dt, sample_count: length },
      x_cm: series(track.x, length), y_cm: series(track.y, length),
      valid: Array.from({ length }, (_, i) => Number.isFinite(track.x[i]) && Number.isFinite(track.y[i])),
    };
  }

  function map(values) {
    return { dwell_s: series(values.dwell), spike_counts: series(values.counts), rates_hz: series(values.rates), peak: values.peak ?? null };
  }

  function tuning(values) {
    return { ...map(values), preferred_deg: values.preferred, concentration: values.concentration, peak_hz: values.peak };
  }

  function mount({ experiment, readState, capture, exposure, actions, filename }) {
    const history = createHistory();
    const observe = action => history.observe(action, readState(), exposure());
    for (const [element, event, action] of actions) element?.addEventListener(event, () => observe(action));
    observe("initial_display");
    function snapshot() {
      const payload = capture(); // Flush pending parameter updates before collecting their results.
      observe("save_experiment");
      return globalThis.NEAIExperimentExport.makeRecord({
        ...payload, experiment,
        state: { ...readState(), ...payload.state, interaction_history: history.snapshot() },
      });
    }
    const button = document.getElementById("save-experiment"), status = document.getElementById("export-status");
    button.addEventListener("click", () => {
      try {
        globalThis.NEAIExperimentExport.download(snapshot(), filename);
        status.textContent = "Saved current parameters, results and interaction history as JSON.";
      } catch (error) {
        status.textContent = `Could not save this experiment: ${error.message}`;
      }
    });
    // A read-only snapshot hook supports state smoke tests without changing the model.
    globalThis.NEAIAnimalExperiment = { snapshot };
    return history;
  }

  return { sources, clone, createHistory, series, xyTrack, map, tuning, mount };
});
