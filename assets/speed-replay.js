/* Exact LIF replay: measured spikes are never input to the model. */
(() => {
  "use strict";
  const REST = -65, RESISTANCE = 100, REFRACTORY_MS = 2;

  function upperBound(values, target) {
    let lo = 0, hi = values.length;
    while (lo < hi) {
      const mid = (lo + hi) >>> 1;
      if (values[mid] <= target) lo = mid + 1;
      else hi = mid;
    }
    return lo;
  }

  function simulate(block, parameters) {
    const { bias, gain, tau, threshold } = parameters;
    if (![bias, gain, tau, threshold].every(Number.isFinite) || tau <= 0 || threshold <= REST) {
      throw new Error("LIF parameters must be finite, with positive tau and threshold above reset.");
    }
    let voltage = REST, refractoryLeft = 0;
    const spikes = [], voltages = new Float64Array(block.times.length);
    voltages[0] = REST;
    for (let i = 0; i < block.times.length - 1; i++) {
      let remaining = (block.times[i + 1] - block.times[i]) * 1000;
      if (!block.valid[i] || !Number.isFinite(block.speed_cm_s[i]) || !(remaining > 0)) {
        voltage = REST;
        refractoryLeft = 0;
        voltages[i + 1] = REST;
        continue;
      }
      const equilibrium = REST + RESISTANCE * (bias + gain * block.speed_cm_s[i] / 100);
      let elapsed = 0;
      while (remaining > 1e-9) {
        if (refractoryLeft > 0) {
          const held = Math.min(remaining, refractoryLeft);
          remaining -= held;
          elapsed += held;
          refractoryLeft -= held;
          voltage = REST;
          continue;
        }
        const crossing = equilibrium > threshold
          ? Math.max(0, tau * Math.log((equilibrium - voltage) / (equilibrium - threshold)))
          : Infinity;
        if (crossing <= remaining) {
          elapsed += crossing;
          remaining -= crossing;
          spikes.push(block.times[i] + elapsed / 1000);
          voltage = REST;
          refractoryLeft = REFRACTORY_MS;
        } else {
          voltage = equilibrium + (voltage - equilibrium) * Math.exp(-remaining / tau);
          elapsed += remaining;
          remaining = 0;
        }
      }
      voltages[i + 1] = voltage;
    }
    return { spikes, voltages };
  }

  const api = { simulate, upperBound, rest: REST, resistance: RESISTANCE, refractoryMs: REFRACTORY_MS };
  globalThis.SpeedReplayModel = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (typeof document === "undefined") return;
  if (typeof SpeedReplayData === "undefined") return;

  const data = SpeedReplayData;
  const id = value => document.getElementById(value);
  const inputs = ["baseline", "gain", "tau", "threshold"].map(id);
  const canvases = [id("speed-rat-track"), id("speed-robot-track"), id("speed-replay-signals")];
  const colors = { rat: "#0b6371", model: "#a63d25", speed: "#4b698a", faint: "#e1e8ee", line: "#d9e3eb", text: "#465a6f", path: "#71879a" };
  const bounds = data.bounds_cm;
  let blockIndex = 0, time = 0, playing = false, lastTimestamp = null, lastDraw = 0;
  let block, result, duration, validPrefix, rates, backgrounds;
  let modelRevision = 0;
  let speedAxisMax = 50;

  const parameters = () => ({ bias: id("baseline").valueAsNumber, gain: id("gain").valueAsNumber,
    tau: id("tau").valueAsNumber, threshold: id("threshold").valueAsNumber });
  const number = (value, digits = 1) => Number.isFinite(value) ? value.toFixed(digits) : "—";
  const sampleAt = instant => Math.max(0, Math.min(block.times.length - 2, upperBound(block.times, instant) - 1));
  const spikeCount = (spikes, instant) => upperBound(spikes, instant);

  function validTimeAt(instant) {
    const t = Math.min(duration, Math.max(0, instant)), index = sampleAt(t);
    return validPrefix[index] + (block.valid[index] ? t - block.times[index] : 0);
  }

  function rateAt(spikes, instant) {
    if (instant < 2 || validTimeAt(instant) - validTimeAt(instant - 2) < 1.999) return null;
    return (upperBound(spikes, instant) - upperBound(spikes, instant - 2)) / 2;
  }

  function setStatus(message) { id("replay-status").textContent = message; }

  function pause() {
    playing = false;
    lastTimestamp = null;
    id("replay-play").textContent = "Play replay";
  }

  function rebuild() {
    pause();
    result = simulate(block, parameters());
    modelRevision++;
    rates = [];
    for (let t = 0; t <= duration; t += 0.1) rates.push([t, rateAt(block.spikes_s, t), rateAt(result.spikes, t)]);
    render();
  }

  function selectBlock(index) {
    blockIndex = index;
    block = data.blocks[index];
    duration = block.times.at(-1);
    time = 0;
    validPrefix = new Float64Array(block.times.length);
    for (let i = 0; i < block.times.length - 1; i++) {
      validPrefix[i + 1] = validPrefix[i] + (block.valid[i] ? block.times[i + 1] - block.times[i] : 0);
    }
    speedAxisMax = Math.max(50, 10 * Math.ceil(data.blocks.reduce((max, item) => item.speed_cm_s.reduce((peak, speed, i) => item.valid[i] ? Math.max(peak, speed || 0) : peak, max), 0) / 10));
    id("replay-time").max = duration;
    id("replay-time").value = "0";
    backgrounds = null;
    rebuild();
    setStatus(index === 0
      ? "Block A calibrates the speed tuning. Change the model parameters below, then replay their effect."
      : "Block B is held out. The model keeps the same parameters; no fitting is performed when the block changes.");
  }

  function prepare(canvas) {
    const width = Math.max(160, Math.round(canvas.clientWidth));
    const height = Math.max(150, Math.round(canvas.clientHeight));
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    const changed = canvas.width !== Math.round(width * dpr) || canvas.height !== Math.round(height * dpr);
    if (changed) { canvas.width = Math.round(width * dpr); canvas.height = Math.round(height * dpr); }
    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, width, height);
    ctx.font = "11px system-ui, sans-serif";
    ctx.lineJoin = "round";
    return { ctx, width, height, changed };
  }

  function geometry(width, height) {
    const margin = width < 250 ? 28 : 34;
    const rangeX = bounds.xmax - bounds.xmin, rangeY = bounds.ymax - bounds.ymin;
    const scale = Math.min((width - margin - 12) / rangeX, (height - margin - 12) / rangeY);
    const left = margin + (width - margin - 12 - rangeX * scale) / 2;
    const top = 7 + (height - margin - 12 - rangeY * scale) / 2;
    return { x: value => left + (value - bounds.xmin) * scale,
      y: value => top + (bounds.ymax - value) * scale,
      left, top, right: left + rangeX * scale, bottom: top + rangeY * scale };
  }

  function text(ctx, content, x, y, align = "left") {
    ctx.fillStyle = colors.text;
    ctx.textAlign = align;
    ctx.fillText(content, x, y);
  }

  function line(ctx, x1, y1, x2, y2, color, width = 1) {
    ctx.strokeStyle = color; ctx.lineWidth = width;
    ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
  }

  function drawPath(ctx, geometry, startIndex, endIndex, color, width) {
    ctx.beginPath();
    let pen = false;
    for (let i = startIndex; i <= endIndex; i++) {
      if (block.x_cm[i] === null || block.y_cm[i] === null || !Number.isFinite(block.x_cm[i]) || !Number.isFinite(block.y_cm[i])) {
        pen = false; continue;
      }
      const x = geometry.x(block.x_cm[i]), y = geometry.y(block.y_cm[i]);
      if (!pen || (i > 0 && !block.valid[i - 1])) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
      pen = true;
    }
    ctx.strokeStyle = color; ctx.lineWidth = width; ctx.stroke();
  }

  function makeBackground(width, height, geometry) {
    const canvas = document.createElement("canvas");
    canvas.width = width; canvas.height = height;
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "#fff";
    ctx.fillRect(geometry.left, geometry.top, geometry.right - geometry.left, geometry.bottom - geometry.top);
    for (const axis of ["x", "y"]) {
      const minimum = axis === "x" ? bounds.xmin : bounds.ymin;
      const maximum = axis === "x" ? bounds.xmax : bounds.ymax;
      for (let step = 0; step <= 4; step++) {
        const value = minimum + (maximum - minimum) * step / 4;
        if (axis === "x") line(ctx, geometry.x(value), geometry.top, geometry.x(value), geometry.bottom, "#edf1f4");
        else line(ctx, geometry.left, geometry.y(value), geometry.right, geometry.y(value), "#edf1f4");
      }
    }
    drawPath(ctx, geometry, 0, block.times.length - 1, colors.faint, 0.65);
    ctx.strokeStyle = "#9babb8"; ctx.lineWidth = 1;
    ctx.strokeRect(geometry.left, geometry.top, geometry.right - geometry.left, geometry.bottom - geometry.top);
    return canvas;
  }

  function drawArena(canvas, kind, cacheIndex) {
    const { ctx, width, height, changed } = prepare(canvas);
    const geo = geometry(width, height);
    backgrounds ??= [];
    if (!backgrounds[cacheIndex] || changed) backgrounds[cacheIndex] = makeBackground(width, height, geo);
    ctx.drawImage(backgrounds[cacheIndex], 0, 0);
    for (const value of [bounds.xmin, (bounds.xmin + bounds.xmax) / 2, bounds.xmax]) text(ctx, number(value, 0), geo.x(value), geo.bottom + 15, "center");
    for (const value of [bounds.ymin, (bounds.ymin + bounds.ymax) / 2, bounds.ymax]) text(ctx, number(value, 0), geo.left - 5, geo.y(value) + 3, "right");
    text(ctx, "x (cm)", (geo.left + geo.right) / 2, height - 2, "center");
    ctx.save(); ctx.translate(9, (geo.top + geo.bottom) / 2); ctx.rotate(-Math.PI / 2);
    text(ctx, "y (cm)", 0, 0, "center"); ctx.restore();

    ctx.save(); ctx.beginPath(); ctx.rect(geo.left, geo.top, geo.right - geo.left, geo.bottom - geo.top); ctx.clip();
    const current = sampleAt(time), recent = sampleAt(Math.max(0, time - 12));
    drawPath(ctx, geo, recent, current, colors.path, 1.35);
    const spikes = kind === "rat" ? block.spikes_s : result.spikes;
    const spikeEnd = upperBound(spikes, time), spikeStart = upperBound(spikes, time - 12);
    ctx.fillStyle = colors[kind];
    ctx.globalAlpha = .7;
    ctx.beginPath();
    for (let j = spikeStart; j < spikeEnd; j++) {
      const i = sampleAt(spikes[j]);
      if (!block.valid[i] || !Number.isFinite(block.x_cm[i]) || !Number.isFinite(block.y_cm[i])) continue;
      const x = geo.x(block.x_cm[i]), y = geo.y(block.y_cm[i]);
      ctx.moveTo(x + 1.75, y); ctx.arc(x, y, 1.75, 0, 2 * Math.PI);
    }
    ctx.fill(); ctx.globalAlpha = 1;
    ctx.restore();

    if (block.valid[current] && Number.isFinite(block.x_cm[current]) && Number.isFinite(block.y_cm[current])) {
      const fraction = Math.max(0, Math.min(1, (time - block.times[current]) / (block.times[current + 1] - block.times[current])));
      const x = block.x_cm[current] + fraction * (block.x_cm[current + 1] - block.x_cm[current]);
      const y = block.y_cm[current] + fraction * (block.y_cm[current + 1] - block.y_cm[current]);
      const heading = Math.atan2(block.y_cm[current + 1] - block.y_cm[current], block.x_cm[current + 1] - block.x_cm[current]);
      if (typeof CalibrationMarkers !== "undefined") {
        CalibrationMarkers.draw(ctx, geo.x(x), geo.y(y), kind === "model" ? heading : null);
      }
    } else {
      text(ctx, "Tracking unavailable", (geo.left + geo.right) / 2, (geo.top + geo.bottom) / 2, "center");
    }
  }

  function drawSignals() {
    const { ctx, width, height } = prepare(canvases[2]);
    const left = width < 400 ? 45 : 57, right = width - 12;
    const start = Math.max(0, Math.min(time - 10, duration - 12)), end = Math.min(duration, start + 12);
    const x = value => left + (value - start) / (end - start) * (right - left);
    const speedTop = 17, speedBottom = 91, ratRaster = 119, modelRaster = 143;
    const rateTop = 179, rateBottom = height - 32;
    const speedY = value => speedBottom - value / speedAxisMax * (speedBottom - speedTop);
    const firstRate = Math.max(0, Math.floor(start * 10)), lastRate = Math.min(rates.length - 1, Math.ceil(end * 10));
    let maximumRate = 5;
    for (let i = firstRate; i <= lastRate; i++) maximumRate = Math.max(maximumRate, rates[i][1] || 0, rates[i][2] || 0);
    const rateMax = Math.ceil(maximumRate / 10) * 10;
    const rateY = value => rateBottom - value / rateMax * (rateBottom - rateTop);
    ctx.fillStyle = "#f4f7f9"; ctx.fillRect(Math.max(left, x(time)), speedTop - 3, Math.max(0, right - x(time)), rateBottom - speedTop + 3);
    for (const value of [0, speedAxisMax / 2, speedAxisMax]) {
      line(ctx, left, speedY(value), right, speedY(value), colors.line);
      text(ctx, number(value, 0), left - 6, speedY(value) + 4, "right");
    }
    for (const value of [0, rateMax / 2, rateMax]) {
      line(ctx, left, rateY(value), right, rateY(value), colors.line);
      text(ctx, number(value, 0), left - 6, rateY(value) + 4, "right");
    }
    text(ctx, "cm/s", left, 11);
    text(ctx, "Hz · trailing 2 s", left, rateTop - 7);
    text(ctx, "Rat", left - 7, ratRaster + 4, "right");
    text(ctx, "LIF", left - 7, modelRaster + 4, "right");
    line(ctx, left, ratRaster, right, ratRaster, "#e8edf1");
    line(ctx, left, modelRaster, right, modelRaster, "#e8edf1");

    ctx.save(); ctx.beginPath(); ctx.rect(left, speedTop - 3, right - left, rateBottom - speedTop + 5); ctx.clip();
    const begin = sampleAt(start), finish = Math.min(block.times.length - 2, sampleAt(end) + 1);
    ctx.beginPath(); let pen = false;
    for (let i = begin; i <= finish; i++) {
      if (!block.valid[i] || !Number.isFinite(block.speed_cm_s[i])) { pen = false; continue; }
      if (pen) ctx.lineTo(x(block.times[i]), speedY(block.speed_cm_s[i]));
      else ctx.moveTo(x(block.times[i]), speedY(block.speed_cm_s[i]));
      pen = true;
    }
    ctx.strokeStyle = colors.speed; ctx.lineWidth = 1.7; ctx.stroke();
    for (const [spikes, row, color] of [[block.spikes_s, ratRaster, colors.rat], [result.spikes, modelRaster, colors.model]]) {
      const a = upperBound(spikes, start - 1e-9), b = upperBound(spikes, end);
      ctx.beginPath();
      for (let i = a; i < b; i++) { ctx.moveTo(x(spikes[i]), row - 7); ctx.lineTo(x(spikes[i]), row + 7); }
      ctx.strokeStyle = color; ctx.lineWidth = .8; ctx.stroke();
    }
    for (const [column, color] of [[1, colors.rat], [2, colors.model]]) {
      ctx.beginPath(); pen = false;
      for (let i = firstRate; i <= lastRate; i++) {
        const [t] = rates[i], rate = rates[i][column];
        if (rate === null) { pen = false; continue; }
        if (pen) ctx.lineTo(x(t), rateY(rate)); else ctx.moveTo(x(t), rateY(rate));
        pen = true;
      }
      ctx.strokeStyle = color; ctx.lineWidth = 1.8; ctx.stroke();
    }
    line(ctx, x(time), speedTop - 3, x(time), rateBottom, "#263f55", 1.2);
    ctx.restore();
    for (let tick = Math.ceil(start / 2) * 2; tick <= end; tick += 2) text(ctx, number(tick, 0), x(tick), rateBottom + 15, "center");
    text(ctx, "Time in selected block (s)", (left + right) / 2, height - 1, "center");
  }

  function render() {
    const interval = sampleAt(time);
    id("replay-clock").value = `${time.toFixed(2)} / ${duration.toFixed(2)} s`;
    id("replay-time").value = String(time);
    id("replay-rat-count").value = spikeCount(block.spikes_s, time);
    id("replay-model-count").value = spikeCount(result.spikes, time);
    id("replay-current-speed").value = block.valid[interval] ? `${number(block.speed_cm_s[interval])} cm/s` : "Tracking gap";
    const extrapolating = block.valid[interval] && block.speed_cm_s[interval] > 50;
    id("replay-current-speed").classList.toggle("extrapolated", extrapolating);
    id("replay-range-note").classList.toggle("extrapolated", extrapolating);
    id("replay-range-note").textContent = extrapolating
      ? "Current speed exceeds 50 cm/s: the model is extrapolating beyond the tuning-fit range."
      : "The tuning fit covers 0–50 cm/s. Higher recorded speeds remain in this replay and test extrapolation.";
    const ratRate = rateAt(block.spikes_s, time), modelRate = rateAt(result.spikes, time);
    id("replay-rat-rate").value = ratRate === null ? "—" : `${number(ratRate)} Hz`;
    id("replay-model-rate").value = modelRate === null ? "—" : `${number(modelRate)} Hz`;
    drawArena(canvases[0], "rat", 0);
    drawArena(canvases[1], "model", 1);
    drawSignals();
  }

  function tick(timestamp) {
    if (playing) {
      if (lastTimestamp !== null) time = Math.min(duration, time + Math.min(.25, (timestamp - lastTimestamp) / 1000) * Number(id("replay-speed").value));
      lastTimestamp = timestamp;
      if (timestamp - lastDraw > 30 || time >= duration) { render(); lastDraw = timestamp; }
      if (time >= duration) { pause(); setStatus("Replay complete. The tuning fit and both spike trains remain available for comparison."); }
    }
    requestAnimationFrame(tick);
  }

  id("replay-play").addEventListener("click", () => {
    if (playing) { pause(); setStatus("Replay paused. Scrub the timeline to inspect speed and spikes."); return; }
    if (time >= duration) time = 0;
    playing = true; lastTimestamp = null;
    id("replay-play").textContent = "Pause replay";
    setStatus("Rat and model share the same replay clock and speed. Their spikes are independent.");
  });
  id("replay-reset").addEventListener("click", () => {
    pause(); time = 0; render(); setStatus("Replay reset to the start. Model parameters are retained.");
  });
  id("replay-time").addEventListener("input", () => {
    pause(); time = id("replay-time").valueAsNumber; render();
  });
  id("replay-block").addEventListener("change", () => selectBlock(Number(id("replay-block").value)));
  for (const input of inputs) input.addEventListener("input", () => {
    rebuild(); setStatus("The LIF spike train was recalculated with the current parameters. Recorded spikes are unchanged.");
  });
  for (const name of ["fit", "reset"]) id(name).addEventListener("click", () => {
    rebuild(); setStatus(name === "fit"
      ? "Bias and gain were fitted using Block A only. The replay now uses those parameters in the continuous LIF neuron."
      : "Model parameters returned to their defaults. Replay time is retained.");
  });
  id("replay-lock").addEventListener("change", () => {
    const locked = id("replay-lock").checked;
    for (const input of [...inputs, id("fit"), id("reset")]) input.disabled = locked;
    setStatus(locked ? "Parameters locked. Switch to Block B to evaluate the same model on held-out movement."
      : "Parameters unlocked. Fit uses Block A only; sliders change model parameters directly.");
  });
  document.addEventListener("visibilitychange", () => { if (document.hidden) pause(); });
  new ResizeObserver(() => { backgrounds = null; if (result) render(); }).observe(id("speed-replay"));
  id("speed-unit-label").textContent = `MEC unit ${data.unit} · ${data.session}`;
  id("replay-source").textContent = `Source: Sargolini et al., DANDI 000582, session ${data.session}, MEC unit ${data.unit}.`;
  selectBlock(0);
  requestAnimationFrame(tick);
  globalThis.SpeedReplayLab = {
    state: () => ({ blockIndex, time, duration, playing, modelRevision,
      modelSpikes: result.spikes.length, ratSpikes: block.spikes_s.length,
      speed: block.speed_cm_s[sampleAt(time)], parameters: parameters() }),
  };

  const exporter = NEAICalibrationExport;
  exporter.mount({
    experiment: { id: "animal-speed-calibration", title: "Recorded MEC unit and speed-driven LIF replay", kind: "animal-calibration" },
    filename: "speed-cell-experiment.json",
    readState: () => ({ parameters: parameters(), model_options: { input: "offline smoothed recorded speed" },
      selected_recording_index: blockIndex, mode: "recorded_path_replay", parameters_locked: id("replay-lock").checked,
      replay_cursor_s: time, replay_duration_s: duration, replay_playing: playing, model_revision: modelRevision,
      constant_speed_probe_cm_s: id("probe-speed").valueAsNumber }),
    exposure: () => ({ exposed: true,
      reason: "Both validation tuning and Validation RMSE are displayed from initial load, including when replay Block A is selected." }),
    actions: [
      [id("replay-block"), "change", "select_recording"], [id("replay-lock"), "change", "change_parameter_lock"],
      [id("fit"), "click", "fit_on_block_a"], [id("reset"), "click", "reset_parameters"],
      ...inputs.map(input => [input, "input", `change_parameter:${input.id}`]),
      [id("replay-time"), "input", "scrub_replay"], [id("replay-play"), "click", "play_or_pause"],
      [id("replay-reset"), "click", "reset_replay"], [id("probe-speed"), "input", "change_constant_speed_probe"],
    ],
    capture: () => ({
      provenance: { dataset_doi: "10.48324/dandi.000582/0.251111.2151", dataset_version: "0.251111.2151",
        subject: "rat 10073", session: data.session, unit: data.unit, unit_name: data.unit_name, region: "MEC",
        source: data.source, license: data.license, classification: data.classification,
        teaching_extract: "sargolini-speed-replay.zip" },
      configuration: { parameters: parameters(), parameter_units: { bias: "nA", gain: "nA/(m/s)", tau: "ms", threshold: "mV" },
        seed: null, randomness: "Deterministic LIF integration", lif: { rest_mV: REST, reset_mV: REST,
          resistance_Mohm: RESISTANCE, refractory_ms: REFRACTORY_MS },
        constant_speed_probe_cm_s: id("probe-speed").valueAsNumber, arena_bounds_cm: data.bounds_cm },
      protocol: {
        selected_recording: { index: blockIndex, label: blockIndex ? "Block B" : "Block A",
          role: blockIndex ? "validation" : "calibration", source_start_s: block.sourceStartS,
          source_last_sample_s: block.sourceStartS + duration, samples: block.times.length, summary: block.summary },
        preprocessing: data.preprocessing,
        fit: "Bias and gain fitted to Block A valid speed bins at the selected tau and threshold; B values do not enter the fit.",
        analysis: { speed_bin_edges_cm_s: speedCellRecording.speed_edges_cm_s, minimum_bin_dwell_s: speedCellRecording.min_occupancy_s,
          static_score: "Dwell-weighted RMSE of the steady-state rate at speed-bin centers; both blocks must have at least 5 s in scored bins.",
          dynamic_replay: "Continuously integrate the LIF with piecewise-constant interval speed; reset on invalid tracking intervals.",
          displayed_trailing_rate: "Spike count over the preceding 2 s, requiring 2 complete seconds of valid tracking.",
          dynamic_error_score: null, dynamic_error_note: "No RMSE for the dynamically generated spike train is computed by this interface." },
      },
      state: { current_input_speed_cm_s: block.valid[sampleAt(time)] ? block.speed_cm_s[sampleAt(time)] : null,
        extrapolating_above_fit_range: Boolean(block.valid[sampleAt(time)] && block.speed_cm_s[sampleAt(time)] > 50) },
      results: {
        static_tuning: SpeedTuningExperiment.snapshot(),
        dynamic_replay: {
          scope: "Computed whole selected block; screen plots show a 12 s moving window and the cursor's elapsed counts.",
          track: { replay_time_s: block.times, x_cm: block.x_cm, y_cm: block.y_cm,
            interval_speed_cm_s: block.speed_cm_s, interval_valid: block.valid },
          animal: { spike_times_s: block.spikes_s, whole_block_spike_count: block.spikes_s.length },
          model: { spike_times_s: result.spikes, membrane_voltage_mV: result.voltages, whole_block_spike_count: result.spikes.length },
          displayed: { cursor_s: time, rat_spikes_so_far: spikeCount(block.spikes_s, time), model_spikes_so_far: spikeCount(result.spikes, time),
            rat_trailing_rate_hz: rateAt(block.spikes_s, time), model_trailing_rate_hz: rateAt(result.spikes, time) },
          comparison_metrics: null,
        },
      },
      limitations: [data.classification, "This is recorded-data reconstruction, not original camera footage or closed-loop navigation.",
        "The static tuning RMSE is not a score of dynamic replay spikes; transient rates may differ.",
        "The selected block is included, not the full source NWB. Speeds above 50 cm/s are retained as extrapolation beyond the fit range.",
        "Validation tuning is visible from the first display; parameter changes after that display are logged."],
    }),
  });
})();
