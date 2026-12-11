"use strict";

(() => {
  const isGrid = document.body.dataset.cell === "grid";
  const model = isGrid ? GridCalibration : PlaceCalibration;
  const source = isGrid ? GridCalibrationData : PlaceCalibrationData;
  const grid = isGrid ? GridCalibrationMetrics : null;
  const byId = id => document.getElementById(id);
  const trial = byId("trial"), motion = byId("motion");
  const time = byId("time"), play = byId("play"), lock = byId("lock");
  const knobs = [...document.querySelectorAll(".knobs input")];
  const mapView = byId("map-view");
  const showAutocorrelation = () => mapView?.value === "autocorrelation";
  const plots = ["rat-track", "robot-track", "rat-map", "robot-map"].map(byId);
  const bases = plots.slice(0, 2).map(() => document.createElement("canvas"));
  const trials = source.trials.map(data => {
    const track = CalibrationTrack.decode(data, source.scale);
    return { track, estimated: model.localizeTrack(track), rat: model.makeMap(track, track.spikes) };
  });
  const data = () => trials[Number(trial.value)];
  const driving = () => motion.value === "drive";
  const settings = () => Object.fromEntries(knobs.map(input => [input.id, input.valueAsNumber]));
  const origin = 32, floor = 322, span = 306, size = model.SIZE;
  const px = x => origin + x / size * span;
  const py = y => floor - y / size * span;
  const palette = [[23,20,62], [37,78,147], [20,137,160], [69,182,144], [213,214,91], [246,161,61], [207,60,54]];
  let clock = 0, robot, prediction, robotMap, field, fit, partial = false;
  let raf = 0, previous = 0, lastDraw = 0, pending = 0, drawnSpikes = 0;
  const frames = () => data().track.x.length;
  const endTime = () => (frames() - 1) * model.DT;
  const full = () => !partial || clock >= endTime();
  const number = (value, suffix = "") => Number.isFinite(value) ? value.toFixed(2) + suffix : "—";

  function canvasContext(canvas) {
    const ctx = canvas.getContext("2d");
    ctx.setTransform(canvas.width / 360, 0, 0, canvas.height / 360, 0, 0);
    ctx.clearRect(0, 0, 360, 360);
    return ctx;
  }

  function arena(ctx) {
    ctx.strokeStyle = "#718498";
    ctx.lineWidth = 1.1;
    ctx.strokeRect(origin, floor - span, span, span);
    ctx.fillStyle = "#42566b";
    ctx.font = "13px system-ui";
    ctx.textAlign = "center";
    for (const tick of [0, size / 2, size]) {
      ctx.fillText(tick, px(tick), 338);
      ctx.fillText(tick, 17, py(tick) + 4);
    }
    ctx.fillText("x (cm)", 185, 356);
    ctx.save();
    ctx.translate(8, 167);
    ctx.rotate(-Math.PI / 2);
    ctx.fillText("y (cm)", 0, 0);
    ctx.restore();
  }

  function rateColor(value) {
    if (!Number.isFinite(value)) return "#e4ebef";
    const position = Math.min(1, value / (source.maxRate ?? 12)) * (palette.length - 1);
    const low = Math.min(palette.length - 2, Math.floor(position));
    const rgb = palette[low].map((v, i) => Math.round(v + (palette[low + 1][i] - v) * (position - low)));
    return `rgb(${rgb.join(",")})`;
  }

  function map(canvas, rates) {
    if (showAutocorrelation()) {
      drawAutocorrelation(canvas, rates);
      return;
    }
    canvas.setAttribute("aria-label", "Dwell-normalized firing-rate map");
    const ctx = canvasContext(canvas);
    const tile = span / model.SIDE;
    rates.forEach((rate, i) => {
      ctx.fillStyle = rateColor(rate);
      ctx.fillRect(px(i % model.SIDE * model.BIN), py((Math.floor(i / model.SIDE) + 1) * model.BIN), tile + 0.2, tile + 0.2);
    });
    arena(ctx);
  }

  function drawAutocorrelation(canvas, rates) {
    const ctx = canvasContext(canvas);
    const tile = span / grid.side;
    canvas.setAttribute("aria-label", "Spatial autocorrelation of the firing-rate map");
    grid.autocorrelation(rates).forEach((value, i) => {
      const strength = Math.abs(value);
      const end = value < 0 ? [32, 81, 157] : [177, 33, 45];
      ctx.fillStyle = Number.isFinite(value) ?
        `rgb(${end.map(v => Math.round(250 + (v - 250) * strength)).join(",")})` : "#e4ebef";
      ctx.fillRect(origin + i % grid.side * tile, floor - (Math.floor(i / grid.side) + 1) * tile, tile + .2, tile + .2);
    });
    ctx.strokeStyle = "#718498";
    ctx.strokeRect(origin, floor - span, span, span);
    ctx.fillStyle = "#42566b";
    ctx.font = "13px system-ui";
    ctx.textAlign = "center";
    const lag = grid.reach * model.BIN;
    for (const [i, tick] of [-lag, 0, lag].entries()) {
      const offset = (i * grid.reach + .5) * tile;
      ctx.fillText(tick, origin + offset, 338);
      ctx.fillText(tick, 17, floor - offset + 4);
    }
    ctx.fillText("Δx (cm)", 185, 356);
    ctx.save();
    ctx.translate(8, 167);
    ctx.rotate(-Math.PI / 2);
    ctx.fillText("Δy (cm)", 0, 0);
    ctx.restore();
  }

  function dot(ctx, x, y, radius, color) {
    ctx.beginPath();
    ctx.arc(px(x), py(y), radius, 0, 2 * Math.PI);
    ctx.fillStyle = color;
    ctx.fill();
  }

  function path(canvas, track, spikes, length = track.x.length) {
    const ctx = canvasContext(canvas);
    ctx.fillStyle = "#f9fbfd";
    ctx.fillRect(origin, floor - span, span, span);
    ctx.beginPath();
    ctx.strokeStyle = "rgba(88,113,134,.28)";
    ctx.lineWidth = 0.55;
    let contiguous = false;
    for (let i = 0; i < length; i++) {
      if (!Number.isFinite(track.x[i])) {
        contiguous = false;
        continue;
      }
      if (contiguous) ctx.lineTo(px(track.x[i]), py(track.y[i]));
      else ctx.moveTo(px(track.x[i]), py(track.y[i]));
      contiguous = true;
    }
    ctx.stroke();
    let count = 0;
    for (const spike of spikes) {
      const f = Math.floor(spike / model.DT);
      if (f >= length) break;
      dot(ctx, track.x[f], track.y[f], 1.65, "rgba(155,52,29,.68)");
      count++;
    }
    arena(ctx);
    return count;
  }

  function flash(ctx, track, spikes, t) {
    for (let i = spikes.length - 1; i >= 0; i--) {
      if (spikes[i] > t) continue;
      if (spikes[i] < t - 1000) break;
      const j = Math.floor(spikes[i] / model.DT);
      dot(ctx, track.x[j], track.y[j], 3.4, "#e54a21");
    }
  }

  function pose(ctx, x, y, heading) {
    ctx.strokeStyle = "rgba(18,130,144,.48)";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(origin, py(y));
    ctx.lineTo(px(x), py(y));
    ctx.lineTo(px(x), floor);
    ctx.stroke();
    CalibrationMarkers.draw(ctx, px(x), py(y), heading);
  }

  function stamp(ms) {
    const seconds = Math.floor(ms / 1000);
    return `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`;
  }

  function reading(x, y, voltage) {
    const [west, south] = model.localize(x, y);
    return `LiDAR position (${west.toFixed(1)}, ${south.toFixed(1)}) cm · LIF ${voltage.toFixed(1)} mV · ${drawnSpikes} simulated spikes`;
  }

  function overlay() {
    const { track } = data();
    const [rat, bot] = plots.slice(0, 2).map((canvas, i) => {
      const ctx = canvasContext(canvas);
      ctx.drawImage(bases[i], 0, 0, 360, 360);
      return ctx;
    });
    if (driving()) {
      if (robot.goal) dot(bot, robot.goal.x, robot.goal.y, 4, "#27805f");
      if (robot.path.x.length) pose(bot, robot.x, robot.y, robot.heading);
      byId("readout").textContent = robot.goal ? reading(robot.x, robot.y, robot.neuron.voltage) :
        robot.path.x.length ? "Target reached · " + reading(robot.x, robot.y, robot.neuron.voltage) : "Choose a target in the robot arena.";
      return;
    }
    const i = Math.floor(clock / model.DT);
    const x = track.x[i], y = track.y[i];
    time.value = i;
    const duration = endTime() + (isGrid ? model.DT : 0);
    byId("clock").textContent = `${stamp(clock >= endTime() ? duration : clock)} / ${stamp(duration)}`;
    const valid = Number.isFinite(x);
    if (valid) {
      flash(rat, track, track.spikes, clock);
      CalibrationMarkers.draw(rat, px(x), py(y));
    }
    if (partial && !clock) byId("readout").textContent = "Robot reset · 0 simulated spikes. Play replay to start collecting.";
    else if (!valid) {
      byId("readout").textContent = isGrid ? "Position excluded by the tracking and speed filters." :
        "Tracking gap. Playback resumes with the next valid position.";
    }
    else {
      flash(bot, track, prediction.spikes, clock);
      pose(bot, x, y, track.heading[i]);
      byId("readout").textContent = reading(x, y, prediction.voltage[i]) + (full() ? " in whole replay" : " so far");
    }
  }

  function metrics() {
    if (driving()) {
      byId("comparison-note").textContent = "Robot rates use its own route and dwell times.";
      return;
    }
    const rat = data().rat, bot = full() ? robotMap : null;
    const compare = bot ? model.compare(rat, bot) : {};
    byId("rmse").textContent = number(compare.rmse, " Hz");
    if (grid) {
      byId("map-correlation").textContent = number(bot ? grid.correlation(rat, bot) : NaN);
      byId("rat-gridness").textContent = number(grid.gridness(rat.rates));
      byId("robot-gridness").textContent = number(bot ? grid.gridness(bot.rates) : NaN);
    } else {
      byId("peak-error").textContent = number(compare.peakError, " cm");
      for (const [key, peak] of [["rat", rat.peak], ["robot", bot?.peak]]) {
        byId(`${key}-center`).textContent = peak ? `(${peak.x}, ${peak.y})` : "—";
      }
    }
    byId("rat-rate").textContent = number(rat.peak?.rate);
    byId("robot-rate").textContent = number(bot?.peak?.rate);
    byId("comparison-note").textContent = full() ?
      `Both maps use ${model.BIN} cm bins. Spike counts and dwell time are smoothed separately before division.` :
      "Whole-trial comparison returns at the end of the replay. The rat map shows the full recording.";
  }

  function drawRobot() {
    const mapName = showAutocorrelation() ? "Spatial autocorrelation" : "2D firing rate";
    let rates, scope;
    if (driving()) {
      drawnSpikes = path(bases[1], robot.path, robot.spikes);
      rates = model.makeMap(robot.path, robot.spikes).rates;
      scope = "own navigation";
    } else {
      const length = full() ? frames() : Math.floor(clock / model.DT);
      drawnSpikes = path(bases[1], data().track, prediction.spikes, length);
      rates = full() ? robotMap.rates : model.makeMap(data().track, prediction.spikes, length).rates;
      scope = full() ? "whole replay" : "replay so far";
    }
    map(plots[3], rates);
    byId("robot-map-title").textContent = `${mapName} · ${scope}`;
    overlay();
  }

  function resetDriver() {
    robot = {x: isGrid ? 110 : 85, y: 25, heading: 0, time: 0, pending: 0, goal: null,
      path: {x: [], y: []}, spikes: [], neuron: model.getNeuron()};
  }

  function updateModel() {
    field = settings();
    for (const input of knobs) byId(input.id + "-value").textContent = input.value + (input.dataset.unit ?? (input.id === "gain" ? " pA" : " cm"));
    if (!driving()) {
      prediction = model.simulate(data().estimated, field);
      robotMap = model.makeMap(data().track, prediction.spikes);
    }
    drawRobot();
    metrics();
  }

  function stop() {
    cancelAnimationFrame(raf);
    raf = previous = 0;
    play.textContent = "Play replay";
  }

  function reset() {
    stop();
    if (driving()) resetDriver();
    else {
      partial = true;
      clock = 0;
    }
    drawRobot();
    metrics();
  }

  function move() {
    const dx = robot.goal.x - robot.x, dy = robot.goal.y - robot.y;
    const distance = Math.hypot(dx, dy);
    const step = 0.4; // 20 cm/s on a 20 ms clock
    if (distance > 0) robot.heading = Math.atan2(dy, dx);
    if (distance <= step) {
      robot.x = robot.goal.x;
      robot.y = robot.goal.y;
      robot.goal = null;
    } else {
      robot.x += step * dx / distance;
      robot.y += step * dy / distance;
    }
    robot.path.x.push(robot.x);
    robot.path.y.push(robot.y);
    model.tickLif(robot.neuron, ...model.localize(robot.x, robot.y), field, robot.time, robot.spikes);
    robot.time += model.DT;
  }

  function tick(now) {
    const elapsed = previous ? Math.min(100, now - previous) : 0;
    previous = now;
    if (driving()) {
      robot.pending += elapsed * 4;
      while (robot.goal && robot.pending >= model.DT) {
        move();
        robot.pending -= model.DT;
      }
      drawRobot();
      if (!robot.goal) { stop(); return; }
    } else {
      clock = Math.min(endTime(), clock + elapsed * parseFloat(byId("speed").value));
      if (partial && (now - lastDraw >= 100 || clock >= endTime())) {
        lastDraw = now;
        drawRobot();
      } else overlay();
      if (clock >= endTime()) { stop(); metrics(); return; }
    }
    raf = requestAnimationFrame(tick);
  }

  function redrawRat() {
    const { track, rat } = data();
    path(bases[0], track, track.spikes);
    map(plots[2], rat.rates);
    if (grid) {
      byId("rat-map-title").textContent = (showAutocorrelation() ? "Spatial autocorrelation" : "2D firing rate") + " · whole recording";
      byId("rate-scale").hidden = showAutocorrelation();
      byId("correlation-scale").hidden = !showAutocorrelation();
    }
  }

  function selectTrial() {
    stop();
    resetDriver();
    clock = 0;
    partial = false;
    time.max = frames() - 1;
    redrawRat();
    updateModel();
  }

  function setFit() {
    fit ??= model.fit(trials[0].rat);
    for (const input of knobs) input.value = fit[input.id];
    if (driving()) { stop(); resetDriver(); }
    updateModel();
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
  byId("drive-reset").addEventListener("click", reset);
  trial.addEventListener("change", selectTrial);
  mapView?.addEventListener("change", () => {
    redrawRat();
    drawRobot();
  });
  motion.addEventListener("change", () => {
    const nav = driving();
    byId("replay-controls").hidden = nav;
    byId("drive-controls").hidden = !nav;
    byId("metrics").hidden = nav;
    plots[1].classList.toggle("navigable", nav);
    selectTrial();
  });
  function navigate(x, y) {
    robot.goal = {x, y};
    robot.pending = 0;
    if (!raf) raf = requestAnimationFrame(tick);
  }

  byId("drive-controls").addEventListener("submit", event => {
    event.preventDefault();
    navigate(byId("target-x").valueAsNumber, byId("target-y").valueAsNumber);
  });
  plots[1].addEventListener("click", event => {
    if (!driving()) return;
    const rect = plots[1].getBoundingClientRect();
    const coord = value => Math.max(1, Math.min(size - 1, Math.round(value * size / span)));
    const x = coord((event.clientX - rect.left) / rect.width * 360 - origin);
    const y = coord(floor - (event.clientY - rect.top) / rect.height * 360);
    byId("target-x").value = x;
    byId("target-y").value = y;
    navigate(x, y);
  });
  byId("fit").addEventListener("click", () => {
    byId("fit-status").textContent = isGrid ?
      "Loaded the fit from Block A. Switch to Block B to check it." :
      "Loaded the fit from Arena 1. Switch to Arena 2 to check it.";
    setFit();
  });
  lock.addEventListener("change", () => {
    knobs.forEach(input => { input.disabled = lock.checked; });
    byId("fit").disabled = lock.checked;
  });
  for (const input of knobs) input.addEventListener("input", () => {
    byId("fit-status").textContent = isGrid ?
      "Manual settings. Use Load Block A fit to restore the baseline." :
      "Manual settings. Use Fit on Arena 1 to restore the baseline.";
    cancelAnimationFrame(pending);
    pending = requestAnimationFrame(() => {
      pending = 0;
      if (driving()) { stop(); resetDriver(); }
      updateModel();
    });
  });

  function resize() {
    for (const [i, canvas] of plots.entries()) {
      const resolution = Math.max(1, Math.round(canvas.clientWidth * Math.min(2, devicePixelRatio)));
      canvas.width = canvas.height = resolution;
      if (bases[i]) bases[i].width = bases[i].height = resolution;
    }
    redrawRat();
    drawRobot();
  }

  resetDriver();
  time.max = frames() - 1;
  setFit();
  resize();
  new ResizeObserver(resize).observe(plots[0]);
  const frame = window.frameElement;
  if (frame?.closest(".place-calibration-lab, .grid-calibration-lab")) {
    const main = document.querySelector("main");
    new ResizeObserver(() => {
      frame.parentElement.style.height = `${Math.ceil(main.getBoundingClientRect().height) + 3}px`;
    }).observe(main);
  }

  const exporter = NEAICalibrationExport;
  const exportState = () => ({
    parameters: settings(), model_options: { encoder: isGrid ? "three-axis cosine grid" : "Gaussian place field" },
    selected_recording_index: Number(trial.value), mode: motion.value, parameters_locked: lock.checked,
    replay_cursor_ms: clock, replay_playing: Boolean(raf) && !driving(), map_view: mapView?.value ?? "rate",
    robot_target_cm: driving() ? robot.goal : null,
  });
  exporter.mount({
    experiment: { id: isGrid ? "animal-grid-calibration" : "animal-place-calibration",
      title: isGrid ? "Recorded grid cell and LiDAR–LIF robot" : "Recorded place cell and LiDAR–LIF robot", kind: "animal-calibration" },
    filename: isGrid ? "grid-cell-experiment.json" : "place-cell-experiment.json",
    readState: exportState,
    exposure: () => ({ exposed: Number(trial.value) > 0, reason: "The second recording's rat map and model comparison were displayed." }),
    actions: [
      [trial, "change", "select_recording"], [motion, "change", "select_motion_mode"],
      [lock, "change", "change_parameter_lock"], [byId("fit"), "click", "restore_training_fit"],
      ...knobs.map(input => [input, "input", `change_parameter:${input.id}`]),
      [time, "input", "scrub_replay"], [play, "click", "play_or_pause"],
      [byId("replay-reset"), "click", "reset_replay"], [byId("drive-reset"), "click", "reset_navigation"],
      [byId("drive-controls"), "submit", "navigate_to_target"], [plots[1], "click", "select_arena_target"],
      [mapView, "change", "select_map_view"],
    ],
    capture: () => {
      if (pending) {
        cancelAnimationFrame(pending); pending = 0;
        if (driving()) { stop(); resetDriver(); }
        updateModel();
      }
      const index = Number(trial.value), selected = data(), matched = !driving() && full();
      const length = driving() ? robot.path.x.length : full() ? frames() : Math.floor(clock / model.DT);
      const activeTrack = driving() ? robot.path : selected.track;
      const spikes = (driving() ? robot.spikes : prediction.spikes).filter(t => t < length * model.DT);
      const activeMap = matched ? robotMap : model.makeMap(activeTrack, spikes, length);
      const comparison = matched ? model.compare(selected.rat, activeMap) : null;
      if (comparison && grid) Object.assign(comparison, {
        map_correlation: grid.correlation(selected.rat, activeMap),
        rat_gridness: grid.gridness(selected.rat.rates), robot_gridness: grid.gridness(activeMap.rates),
      });
      return {
        provenance: exporter.sources[isGrid ? "grid" : "place"],
        configuration: { parameters: settings(), parameter_units: isGrid ?
          { spacing: "cm", angle: "degrees", x: "cm", y: "cm", gain: "pA", cutoff: "dimensionless" } :
          { x: "cm", y: "cm", width: "cm", gain: "pA" },
          seed: null, randomness: "Deterministic replay and navigation", offline_fit_seed: isGrid ? 142 : null,
          lif: { rest_mV: -65, reset_mV: -65, threshold_mV: -50, resistance_Mohm: 100,
            tau_ms: isGrid ? 30 : 50, refractory_ms: 2, bias_pA: 140 },
          sensor: "Ideal west/south wall ranges in the known square", arena_size_cm: model.SIZE },
        protocol: {
          selected_recording: { index, label: isGrid ? `Block ${index ? "B" : "A"}` : `Arena ${index + 1}`,
            role: index ? "validation" : "calibration", samples: frames(),
            source_sample_range_s: isGrid ? [7577 + index * 720, 8296.98 + index * 720] :
              index ? [4299.02001953, 5505.97998047] : [0.02, 1581.97998047] },
          fit: isGrid ? "Stored Block A steady-state fit; no fitting occurs on Block B." :
            "Steady-state LIF fit to Arena 1 raw bin counts/dwell only; timed spikes are simulated independently.",
          analysis: { map_side_bins: model.SIDE, bin_cm: model.BIN, minimum_raw_dwell_s: isGrid ? 0.5 : 1,
            smoothing: { counts_and_dwell_separately: true, Gaussian_sigma_bins: isGrid ? 1 : 0.85, radius_bins: 3, boundary: "zero padding" },
            invalid_samples: "Nonfinite/out-of-arena samples excluded; grid also excludes speeds outside 2.5–200 cm/s. Final sample is masked.",
            spike_alignment: "Preceding valid 20 ms tracking interval; within-interval offsets retained.",
            rmse: "Dwell-weighted Hz error across shared finite bins, using rat dwell as weights.",
            peak_error: "Euclidean distance in cm between peak-bin centers.",
            gridness: isGrid ? { annulus_cm: [0.55 * source.fit.spacing, 1.35 * source.fit.spacing],
              definition: "min(c60,c120)-max(c30,c90,c150); fixed Block A annulus; at least 30 overlapping map bins and 35 ring pairs" } : null },
        },
        state: { model_sample_count: length, whole_recording_comparison: matched,
          navigation: driving() ? { time_ms: robot.time, x_cm: robot.x, y_cm: robot.y, heading_rad: robot.heading,
            neuron: robot.neuron, target_cm: robot.goal } : null },
        results: {
          recorded_track: exporter.xyTrack(selected.track, model.DT),
          animal: { scope: "whole selected recording", spike_times_ms: selected.track.spikes, map: exporter.map(selected.rat) },
          model: { scope: driving() ? "own navigation since last reset" : matched ? "whole selected replay" : "replay prefix since reset",
            sample_count: length, track: driving() ? exporter.xyTrack(activeTrack, model.DT) : { shared_recorded_track: true, sample_count: length },
            spike_times_ms: spikes, map: exporter.map(activeMap) },
          comparison: { available: matched, reason: matched ? "Matched whole-recording occupancy" :
            "Whole-recording comparison is hidden during partial replay or independent navigation.", metrics: comparison },
        },
        limitations: ["Single selected teaching cell; validation is within the same session/environment.",
          "Only the selected recording and the current model run are included; original archive and other recordings remain in the source downloads.",
          "Null samples/bins are missing or masked. Model spikes are simulated, never copied from recorded spikes.",
          "Current-run export does not imply blind validation; consult interaction_history and cell-selection provenance."],
      };
    },
  });
})();
