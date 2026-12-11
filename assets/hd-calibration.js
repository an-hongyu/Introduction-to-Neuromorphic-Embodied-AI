"use strict";

(() => {
  const model = HdCalibration;
  const byId = id => document.getElementById(id);
  const trial = byId("trial"), motion = byId("motion"), time = byId("time"), play = byId("play");
  const lock = byId("lock"), yaw = byId("yaw");
  const knobs = ["angle", "width", "gain"].map(byId);
  const plots = ["rat-track", "robot-track", "rat-tuning", "robot-tuning"].map(byId);
  const bases = plots.slice(0, 2).map(() => document.createElement("canvas"));
  const blocks = HdCalibrationData.trials.map(raw => {
    const track = model.decode(raw);
    return { track, rat: model.tuning(track.theta, track.spikes) };
  });
  const data = () => blocks[Number(trial.value)];
  const turning = () => motion.value === "turn";
  const knobsValue = () => Object.fromEntries(knobs.map(input => [input.id, input.valueAsNumber]));
  const span = 306, origin = 32, floor = 322, size = model.SIZE;
  const px = x => origin + x * span / size;
  const py = y => floor - y * span / size;
  const format = (n, suffix = "") => Number.isFinite(n) ? n.toFixed(2) + suffix : "—";
  const endTime = () => turning() ? (probe?.theta.length ?? 1) * model.DT : data().track.x.length * model.DT;
  const whole = () => !partial || clock >= endTime();
  let field, fitted, prediction, predicted, probe;
  let clock = 0, partial = false, raf = 0, last = 0, lastDraw = 0, pending = 0;

  function context(canvas) {
    const ctx = canvas.getContext("2d");
    ctx.setTransform(canvas.width / 360, 0, 0, canvas.height / 360, 0, 0);
    ctx.clearRect(0, 0, 360, 360);
    return ctx;
  }

  function dot(ctx, x, y, radius, color) {
    ctx.beginPath();
    ctx.arc(x, y, radius, 0, 2 * Math.PI);
    ctx.fillStyle = color;
    ctx.fill();
  }

  function arena(ctx) {
    ctx.strokeStyle = "#718498";
    ctx.lineWidth = 1.15;
    ctx.strokeRect(origin, floor - span, span, span);
    ctx.fillStyle = "#42566b";
    ctx.font = "13px system-ui";
    ctx.textAlign = "center";
    for (const mark of [0, size / 2, size]) {
      ctx.fillText(mark, px(mark), 338);
      ctx.fillText(mark, 18, py(mark) + 4);
    }
    ctx.fillText("x (cm)", 185, 355);
    ctx.save();
    ctx.translate(8, 166);
    ctx.rotate(-Math.PI / 2);
    ctx.fillText("y (cm)", 0, 0);
    ctx.restore();
  }

  function path(canvas, track, spikes, length = track.x.length) {
    const ctx = context(canvas);
    ctx.fillStyle = "#f9fbfd";
    ctx.fillRect(origin, floor - span, span, span);
    ctx.lineWidth = 0.55;
    ctx.strokeStyle = "rgba(88,113,134,.29)";
    ctx.beginPath();
    let contiguous = false;
    for (let i = 0; i < length; i++) {
      if (!Number.isFinite(track.theta[i])) {
        contiguous = false;
        continue;
      }
      if (contiguous) ctx.lineTo(px(track.x[i]), py(track.y[i]));
      else ctx.moveTo(px(track.x[i]), py(track.y[i]));
      contiguous = true;
    }
    ctx.stroke();
    for (const t of spikes) {
      const j = Math.floor(t / model.DT);
      if (j >= length) break;
      dot(ctx, px(track.x[j]), py(track.y[j]), 1.7, "rgba(157,55,34,.67)");
    }
    arena(ctx);
  }

  function polar(canvas, result, color) {
    const ctx = context(canvas);
    const center = 180, radius = 129, maxRate = 16;
    ctx.fillStyle = "#42566b";
    ctx.font = "14px system-ui";
    ctx.textAlign = "center";
    ctx.lineWidth = 1.1;
    ctx.strokeStyle = "#d3dfe8";
    for (const ring of [4, 8, 12, 16]) {
      const r = radius * ring / maxRate;
      ctx.beginPath();
      ctx.arc(center, center, r, 0, 2 * Math.PI);
      ctx.stroke();
      ctx.fillText(ring, center + r * .8, center - r * .63);
    }
    ctx.beginPath();
    ctx.moveTo(center - radius, center);
    ctx.lineTo(center + radius, center);
    ctx.moveTo(center, center - radius);
    ctx.lineTo(center, center + radius);
    ctx.stroke();
    ctx.fillText("0°", 331, 185);
    ctx.fillText("90°", 180, 35);
    ctx.fillText("180°", 26, 185);
    ctx.fillText("270°", 180, 335);
    if (!result) return;
    const points = Array.from(result.rates, (rate, i) => {
      const r = Math.min(rate, maxRate) / maxRate * radius;
      const a = model.angleOf(i) * model.DEG;
      return [center + Math.cos(a) * r, center - Math.sin(a) * r];
    });
    ctx.strokeStyle = color;
    ctx.lineWidth = 2.6;
    ctx.beginPath();
    points.forEach(([x, y], i) => {
      const [u, v] = points[(i + 1) % points.length];
      if (Number.isFinite(x + y + u + v)) {
        ctx.moveTo(x, y);
        ctx.lineTo(u, v);
      }
    });
    ctx.stroke();
    for (const [x, y] of points) {
      if (Number.isFinite(x + y)) dot(ctx, x, y, 2, color);
    }
  }

  function angleMark(ctx, x, y, degrees) {
    const a = degrees * model.DEG;
    ctx.strokeStyle = "#127686";
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x + 19 * Math.cos(a), y - 19 * Math.sin(a));
    ctx.stroke();
  }

  function flash(ctx, track, spikes, t) {
    for (let i = spikes.length - 1; i >= 0; i--) {
      if (spikes[i] > t) continue;
      if (spikes[i] < t - 1000) break;
      const f = Math.floor(spikes[i] / model.DT);
      dot(ctx, px(track.x[f]), py(track.y[f]), 3.5, "#e54923");
    }
  }

  function stamp(t) {
    const s = Math.floor(t / 1000);
    return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
  }

  function robotReadout(theta, voltage, count) {
    return `Yaw ${theta.toFixed(1)}° · LIF ${voltage.toFixed(1)} mV · ${count} simulated spikes`;
  }

  function overlay() {
    const [rat, bot] = plots.slice(0, 2).map((canvas, i) => {
      const ctx = context(canvas);
      ctx.drawImage(bases[i], 0, 0, 360, 360);
      return ctx;
    });
    const label = byId("readout");
    if (turning()) {
      const f = probe ? Math.min(probe.theta.length - 1, Math.floor(clock / model.DT)) : 0;
      const angle = probe ? probe.theta[f] : yaw.valueAsNumber;
      const x = px(size / 2), y = py(size / 2);
      const count = probe ? probe.spikes.filter(t => t <= clock).length : 0;
      if (count && clock - probe.spikes[count - 1] < 140) dot(bot, x, y, 10, "rgba(229,73,35,.48)");
      angleMark(bot, x, y, angle);
      CalibrationMarkers.draw(bot, x, y, angle * model.DEG);
      if (!probe) {
        label.textContent = `Yaw ${angle}° · Choose Hold for 2 s or Sweep 360°.`;
      } else {
        label.textContent = robotReadout(angle, probe.voltage[f], count);
        if (clock >= endTime()) label.textContent += ` · ${format(count * 1000 / endTime(), " Hz")} mean`;
      }
      return;
    }

    const { track } = data();
    const f = Math.min(track.x.length - 1, Math.floor(clock / model.DT));
    time.value = Math.floor(clock / model.DT);
    byId("clock").textContent = `${stamp(clock)} / ${stamp(endTime())}`;
    const theta = track.theta[f];
    if (Number.isFinite(theta)) {
      const x = px(track.x[f]), y = py(track.y[f]);
      flash(rat, track, track.spikes, clock);
      angleMark(rat, x, y, theta);
      CalibrationMarkers.draw(rat, x, y);
      if (!partial || clock > 0) {
        flash(bot, track, prediction.spikes, clock);
        angleMark(bot, x, y, theta);
        CalibrationMarkers.draw(bot, x, y, theta * model.DEG);
        const count = whole() ? prediction.spikes.length : prediction.spikes.filter(t => t <= clock).length;
        label.textContent = `Rat head ${theta.toFixed(1)}° · ` + robotReadout(theta, prediction.voltage[f], count);
        return;
      }
    }
    if (partial && clock === 0) label.textContent = "Robot reset · 0 simulated spikes. Play replay to start collecting.";
    else if (clock >= endTime()) label.textContent = "Replay complete · " + prediction.spikes.length + " simulated spikes";
    else label.textContent = "Tracking gap. Playback resumes at the next valid sample.";
  }

  function drawRobot() {
    if (turning()) {
      path(bases[1], {x: [], y: [], theta: []}, []);
      const bins = probe && model.tuning(probe.theta, probe.spikes, Math.floor(clock / model.DT));
      polar(plots[3], bins, "#0a7684");
      byId("robot-title").textContent = "Polar firing rate · in-place turn";
    } else {
      const length = whole() ? data().track.x.length : Math.floor(clock / model.DT);
      path(bases[1], data().track, prediction.spikes, length);
      const bins = whole() ? predicted : model.tuning(data().track.theta, prediction.spikes, length);
      polar(plots[3], bins, "#0a7684");
      byId("robot-title").textContent = whole() ? "Polar firing rate · whole replay" : "Polar firing rate · replay so far";
    }
    overlay();
  }

  function drawRat() {
    const { track, rat } = data();
    path(bases[0], track, track.spikes);
    polar(plots[2], rat, "#34475f");
  }

  function metrics() {
    const note = byId("compare-note");
    if (turning()) {
      note.textContent = "The robot stays at the arena center. Its polar plot shows headings with at least 1 s of dwell; the radial scale clips above 16 Hz.";
      return;
    }
    const rat = data().rat, bot = whole() ? predicted : null;
    const comparison = bot ? model.compare(rat, bot) : {};
    byId("rmse").textContent = format(comparison.rmse, " Hz");
    byId("angle-error").textContent = format(comparison.angleError, "°");
    for (const [id, values] of [["rat", rat], ["robot", bot]]) {
      byId(id + "-heading").textContent = format(values?.preferred, "°");
      byId(id + "-peak").textContent = format(values?.peak);
      byId(id + "-concentration").textContent = format(values?.concentration);
    }
    note.textContent = whole()
      ? "Both curves use 10° bins and circular smoothing. The radial scale clips above 16 Hz."
      : "The recorded curve shows the whole block. Whole-block comparison returns when replay reaches the end.";
  }

  function stop() {
    cancelAnimationFrame(raf);
    raf = last = 0;
    play.textContent = "Play replay";
  }

  function regenerate() {
    field = knobsValue();
    for (const input of knobs) byId(input.id + "-value").textContent = input.value + (input.id === "gain" ? " pA" : "°");
    if (turning()) {
      stop();
      clock = 0;
      probe = null;
    } else {
      prediction = model.simulate(data().track.theta, field);
      predicted = model.tuning(data().track.theta, prediction.spikes);
    }
    drawRobot();
    metrics();
  }

  function reset() {
    stop();
    clock = 0;
    probe = null;
    partial = true;
    drawRobot();
    metrics();
  }

  function loadBlock() {
    stop();
    clock = 0;
    partial = false;
    time.max = data().track.x.length;
    drawRat();
    regenerate();
  }

  function applyFit() {
    fitted ??= model.fit(blocks[0].rat);
    for (const knob of knobs) knob.value = fitted[knob.id];
    regenerate();
  }

  function tick(now) {
    const delta = last ? Math.min(100, now - last) : 0;
    last = now;
    clock = Math.min(endTime(), clock + delta * (turning() ? 6 : parseFloat(byId("speed").value)));
    if ((partial || turning()) && (now - lastDraw >= 100 || clock >= endTime())) {
      lastDraw = now;
      drawRobot();
    } else overlay();
    if (clock >= endTime()) { stop(); metrics(); return; }
    raf = requestAnimationFrame(tick);
  }

  function runTurn(sweep) {
    stop();
    clock = 0;
    const n = (sweep ? 36000 : 2000) / model.DT;
    const theta = Float32Array.from({length: n}, (_, i) => model.wrap(yaw.valueAsNumber + (sweep ? 360 * i / n : 0)));
    probe = { theta, ...model.simulate(theta, field) };
    drawRobot();
    raf = requestAnimationFrame(tick);
  }

  play.addEventListener("click", () => {
    if (raf) { stop(); drawRobot(); return; }
    if (clock >= endTime()) reset();
    play.textContent = "Pause replay";
    raf = requestAnimationFrame(tick);
  });
  time.addEventListener("input", () => {
    stop();
    clock = time.valueAsNumber * model.DT;
    drawRobot();
    metrics();
  });
  byId("replay-reset").addEventListener("click", reset);
  byId("turn-reset").addEventListener("click", reset);
  byId("hold").addEventListener("click", () => runTurn(false));
  byId("sweep").addEventListener("click", () => runTurn(true));
  yaw.addEventListener("input", () => {
    byId("yaw-value").textContent = yaw.value + "°";
    reset();
  });
  trial.addEventListener("change", loadBlock);
  motion.addEventListener("change", () => {
    byId("replay-controls").hidden = turning();
    byId("turn-controls").hidden = !turning();
    byId("metrics").hidden = turning();
    loadBlock();
  });
  byId("fit").addEventListener("click", () => {
    byId("fit-status").textContent = "Loaded the fit on Block A. Use Block B for validation.";
    applyFit();
  });
  lock.addEventListener("change", () => {
    for (const input of knobs) input.disabled = lock.checked;
    byId("fit").disabled = lock.checked;
  });
  for (const input of knobs) input.addEventListener("input", () => {
    byId("fit-status").textContent = "Manual settings. Fit on Block A restores the calibrated neuron.";
    cancelAnimationFrame(pending);
    pending = requestAnimationFrame(() => { pending = 0; regenerate(); });
  });

  function resize() {
    plots.forEach((canvas, i) => {
      const pixels = Math.max(1, Math.round(canvas.clientWidth * Math.min(2, devicePixelRatio)));
      canvas.width = canvas.height = pixels;
      if (bases[i]) bases[i].width = bases[i].height = pixels;
    });
    drawRat();
    drawRobot();
  }

  time.max = data().track.x.length;
  applyFit();
  resize();
  new ResizeObserver(resize).observe(plots[0]);
  const frame = window.frameElement;
  if (frame?.closest(".hd-calibration-lab")) {
    const main = document.querySelector("main");
    new ResizeObserver(() => {
      frame.parentElement.style.height = `${Math.ceil(main.getBoundingClientRect().height) + 3}px`;
    }).observe(main);
  }

  const exporter = NEAICalibrationExport;
  exporter.mount({
    experiment: { id: "animal-head-direction-calibration", title: "Recorded head-direction cell and yaw-driven LIF robot", kind: "animal-calibration" },
    filename: "head-direction-experiment.json",
    readState: () => ({ parameters: knobsValue(), model_options: { probe_yaw_deg: yaw.valueAsNumber },
      selected_recording_index: Number(trial.value), mode: motion.value, parameters_locked: lock.checked,
      replay_cursor_ms: clock, playing: Boolean(raf) }),
    exposure: () => ({ exposed: Number(trial.value) > 0, reason: "Block B's recorded tuning and model comparison were made available." }),
    actions: [
      [trial, "change", "select_recording"], [motion, "change", "select_motion_mode"],
      [lock, "change", "change_parameter_lock"], [byId("fit"), "click", "restore_training_fit"],
      ...knobs.map(input => [input, "input", `change_parameter:${input.id}`]),
      [time, "input", "scrub_replay"], [play, "click", "play_or_pause"],
      [byId("replay-reset"), "click", "reset_replay"], [byId("turn-reset"), "click", "reset_turn"],
      [yaw, "input", "change_probe_yaw"], [byId("hold"), "click", "hold_heading"], [byId("sweep"), "click", "sweep_heading"],
    ],
    capture: () => {
      if (pending) { cancelAnimationFrame(pending); pending = 0; regenerate(); }
      const selected = data(), index = Number(trial.value), matched = !turning() && whole();
      const theta = turning() ? (probe?.theta ?? []) : selected.track.theta;
      const length = turning() ? Math.min(theta.length, Math.floor(clock / model.DT)) :
        matched ? theta.length : Math.floor(clock / model.DT);
      const spikes = (turning() ? (probe?.spikes ?? []) : prediction.spikes).filter(t => t < length * model.DT);
      const activeTuning = matched ? predicted : model.tuning(theta, spikes, length);
      return {
        provenance: exporter.sources.hd,
        configuration: { parameters: knobsValue(), parameter_units: { angle: "degrees", width: "degrees", gain: "pA" },
          seed: null, randomness: "Deterministic replay and in-place turn",
          lif: { rest_mV: -65, reset_mV: -65, threshold_mV: -50, resistance_Mohm: 100, tau_ms: 30, refractory_ms: 2, bias_pA: 145 },
          sensor: "Recorded measured head angle is supplied as known robot yaw", probe_start_yaw_deg: yaw.valueAsNumber },
        protocol: {
          selected_recording: { index, label: index ? "Block B" : "Block A", role: index ? "validation" : "calibration",
            source_trial: "light1", slice: index ? "second half" : "first half", samples: selected.track.theta.length,
            source_first_sample_s: index ? 263 : 0.02 },
          fit: "Steady-state LIF rates fitted to Block A raw counts/dwell only; one fixed fit is reused for Block B.",
          analysis: { angle_bin_degrees: 10, minimum_raw_dwell_s: 1,
            smoothing: "Counts and dwell separately, circular Gaussian sigma=1 bin, radius=3 bins, then divide.",
            coordinates: "0 degrees points right; counterclockwise positive; camera y and recorded azimuth negated.",
            invalid_samples: "Nonfinite, missing and out-of-arena observations and the final incomplete interval are masked.",
            spike_alignment: "Preceding valid 20 ms tracking sample; within-frame offsets retained.",
            preferred_direction: "Circular mean weighted by angle-bin rates, excluding masked bins.",
            concentration: "Resultant length divided by the sum of angle-bin rates.",
            rmse: "Rat-dwell-weighted error across shared finite angular bins, in Hz.",
            angle_error: "Absolute shortest angular difference in degrees." },
          turn: { hold_duration_ms: 2000, sweep_duration_ms: 36000, sweep_degrees: 360 },
        },
        state: { model_sample_count: length, whole_recording_comparison: matched, planned_turn_samples: turning() ? theta.length : null },
        results: {
          recorded_track: { ...exporter.xyTrack(selected.track, model.DT), measured_heading_deg: exporter.series(selected.track.theta) },
          animal: { scope: "whole selected recording", spike_times_ms: selected.track.spikes, tuning: exporter.tuning(selected.rat) },
          model: { scope: turning() ? "in-place turn elapsed so far" : matched ? "whole selected replay" : "replay prefix since reset",
            sample_count: length, heading_deg: exporter.series(theta, length), spike_times_ms: spikes, tuning: exporter.tuning(activeTuning),
            position: turning() ? { x_cm: size / 2, y_cm: size / 2 } : { shared_recorded_track: true } },
          comparison: { available: matched, metrics: matched ? model.compare(selected.rat, activeTuning) : null,
            reason: matched ? "Matched whole-block heading exposure" : "Whole-block metrics are hidden during partial replay or in-place turning." },
        },
        limitations: ["Single author-classified cell; both recorded blocks belong to the same lit trial.",
          "A known yaw input tests tuning, not gyroscope integration or landmark correction.",
          "Only the selected recording and elapsed current turn/replay are exported; original files remain available separately.",
          "Null means missing/masked or undefined. Validation exposure and subsequent parameter changes are recorded in interaction_history."],
      };
    },
  });
})();
