"use strict";

(() => {
  const model = PlaceCalibration;
  const byId = id => document.getElementById(id);
  const trial = byId("trial"), motion = byId("motion");
  const time = byId("time"), play = byId("play"), lock = byId("lock");
  const knobs = ["x", "y", "width", "gain"].map(byId);
  const plots = ["rat-track", "robot-track", "rat-map", "robot-map"].map(byId);
  const bases = plots.slice(0, 2).map(() => document.createElement("canvas"));
  const trials = PlaceCalibrationData.trials.map(data => {
    const track = CalibrationTrack.decode(data, PlaceCalibrationData.scale);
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
    const position = Math.min(1, value / 12) * (palette.length - 1);
    const low = Math.min(palette.length - 2, Math.floor(position));
    const rgb = palette[low].map((v, i) => Math.round(v + (palette[low + 1][i] - v) * (position - low)));
    return `rgb(${rgb.join(",")})`;
  }

  function map(canvas, rates) {
    const ctx = canvasContext(canvas);
    const tile = span / model.SIDE;
    rates.forEach((rate, i) => {
      ctx.fillStyle = rateColor(rate);
      ctx.fillRect(px(i % model.SIDE * model.BIN), py((Math.floor(i / model.SIDE) + 1) * model.BIN), tile + 0.2, tile + 0.2);
    });
    arena(ctx);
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
    byId("clock").textContent = `${stamp(clock)} / ${stamp(endTime())}`;
    const valid = Number.isFinite(x);
    if (valid) {
      flash(rat, track, track.spikes, clock);
      CalibrationMarkers.draw(rat, px(x), py(y));
    }
    if (partial && !clock) byId("readout").textContent = "Robot reset · 0 simulated spikes. Play replay to start collecting.";
    else if (!valid) byId("readout").textContent = "Tracking gap. Playback resumes with the next valid position.";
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
    byId("peak-error").textContent = number(compare.peakError, " cm");
    for (const [key, peak] of [["rat", rat.peak], ["robot", bot?.peak]]) {
      byId(`${key}-center`).textContent = peak ? `(${peak.x}, ${peak.y})` : "—";
      byId(`${key}-rate`).textContent = number(peak?.rate);
    }
    byId("comparison-note").textContent = full() ? "Both maps use 10 cm bins. Spike counts and dwell time are smoothed separately before division." :
        "Whole-trial comparison returns at the end of the replay. The rat map shows the full recording.";
  }

  function drawRobot() {
    if (driving()) {
      drawnSpikes = path(bases[1], robot.path, robot.spikes);
      map(plots[3], model.makeMap(robot.path, robot.spikes).rates);
      byId("robot-map-title").textContent = "2D firing rate · own navigation";
    } else {
      const length = full() ? frames() : Math.floor(clock / model.DT);
      drawnSpikes = path(bases[1], data().track, prediction.spikes, length);
      const rates = full() ? robotMap.rates : model.makeMap(data().track, prediction.spikes, length).rates;
      map(plots[3], rates);
      byId("robot-map-title").textContent = full() ? "2D firing rate · whole replay" : "2D firing rate · replay so far";
    }
    overlay();
  }

  function resetDriver() {
    robot = {x: 85, y: 25, heading: 0, time: 0, pending: 0, goal: null,
      path: {x: [], y: []}, spikes: [], neuron: model.getNeuron()};
  }

  function updateModel() {
    field = settings();
    for (const input of knobs) byId(input.id + "-value").textContent = input.value + (input.id === "gain" ? " pA" : " cm");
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
    byId("fit-status").textContent = "Loaded the fit from Arena 1. Switch to Arena 2 to check it.";
    setFit();
  });
  lock.addEventListener("change", () => {
    knobs.forEach(input => { input.disabled = lock.checked; });
    byId("fit").disabled = lock.checked;
  });
  for (const input of knobs) input.addEventListener("input", () => {
    byId("fit-status").textContent = "Manual settings. Use Fit on Arena 1 to restore the baseline.";
    cancelAnimationFrame(pending);
    pending = requestAnimationFrame(() => {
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
  if (frame?.closest(".place-calibration-lab")) {
    const main = document.querySelector("main");
    new ResizeObserver(() => {
      frame.parentElement.style.height = `${Math.ceil(main.getBoundingClientRect().height) + 3}px`;
    }).observe(main);
  }
})();
