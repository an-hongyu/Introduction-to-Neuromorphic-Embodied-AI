"use strict";

(() => {
  const model = BjerknesModel;
  const byId = id => document.getElementById(id);
  const trial = byId("trial"), motion = byId("motion"), surfaces = byId("surfaces");
  const time = byId("time"), play = byId("play"), lock = byId("lock");
  const knobs = ["width", "gain", "tau"].map(byId);
  const plots = ["rat-track", "rat-map", "robot-track", "robot-map"].map(byId);
  const bases = plots.map(() => document.createElement("canvas"));
  const trials = BjerknesData.trials.map((data, i) => {
    const track = model.decode(data, BjerknesData.scale);
    const barrier = i === 1;
    const occupancy = model.tally(track, barrier);
    return { track, barrier, occupancy, rat: model.accumulate(track.spikes, occupancy), scan: {} };
  });
  const palette = [
    [23, 20, 62], [37, 78, 147], [20, 137, 160], [69, 182, 144],
    [213, 214, 91], [246, 161, 61], [207, 60, 54],
  ];
  const ratBody = new Path2D(
    "M-7,0 C-7,-4 -2,-5 2,-3.5 C2,-7 6,-6.5 6,-3 L9,-1 Q11,0 9,1 L5,3 C1,5 -7,5 -7,0 Z"
  );
  const ratTail = new Path2D("M-6,1 C-10,0 -9,6 -14,4");
  const robotWheels = new Path2D();
  robotWheels.roundRect(-5.5, -7, 10, 3.5, 1);
  robotWheels.roundRect(-5.5, 3.5, 10, 3.5, 1);
  const robotBody = new Path2D();
  robotBody.roundRect(-7, -5, 15, 10, 2.5);
  const span = 306;
  const origin = 32;
  const floor = 322;
  const px = cm => origin + cm * span / model.SIZE;
  const py = cm => floor - cm * span / model.SIZE;
  const rateLabel = value => Number.isFinite(value) ? value.toFixed(2) : "—";
  const data = () => trials[Number(trial.value)];
  const driving = () => motion.value === "drive";
  const settings = () => ({ width: knobs[0].valueAsNumber, gain: knobs[1].valueAsNumber / 1000, tau: knobs[2].valueAsNumber });
  let result, driver, fit, clock = 0, previousTick = 0, playing = false;
  let raf = 0, pending = 0;
  let collectReplay = false, replaySpikes = [], lastReplayDraw = 0;
  const replayEnd = () => Number(time.max) * model.DT;
  const wholeReplay = () => !collectReplay || clock >= replayEnd();

  function distances(selected, mode = surfaces.value) {
    return selected.scan[mode] ??= model.senseTrack(selected.track, selected.barrier, mode);
  }

  function background(ctx, barrier) {
    ctx.strokeStyle = "#718498";
    ctx.lineWidth = 1.2;
    ctx.strokeRect(px(0), py(70), span, span);
    ctx.fillStyle = "#42566b";
    ctx.font = "13px system-ui";
    ctx.textAlign = "center";
    for (const mark of [0, 35, 70]) {
      ctx.fillText(mark, px(mark), 338);
      ctx.fillText(mark, 18, py(mark) + 4);
    }
    ctx.fillText("x (cm)", 185, 356);
    ctx.save();
    ctx.translate(9, 166);
    ctx.rotate(-Math.PI / 2);
    ctx.fillText("y (cm)", 0, 0);
    ctx.restore();
    ctx.strokeStyle = "#076778";
    ctx.lineWidth = 2.8;
    ctx.beginPath();
    ctx.moveTo(px(70), py(0));
    ctx.lineTo(px(70), py(70));
    ctx.stroke();
    if (barrier) {
      const { left, right, top } = model.WALL;
      ctx.fillStyle = "#c4862c";
      ctx.fillRect(px(left), py(top), px(right) - px(left), py(0) - py(top));
    }
  }

  function canvasContext(canvas) {
    const ctx = canvas.getContext("2d");
    ctx.setTransform(canvas.width / 360, 0, 0, canvas.height / 360, 0, 0);
    return ctx;
  }

  function color(rate) {
    if (!Number.isFinite(rate)) return "#e4ebef";
    const scaled = Math.min(1, rate / 4) * (palette.length - 1);
    const i = Math.min(palette.length - 2, Math.floor(scaled));
    const rgb = palette[i].map((v, c) => Math.round(v + (palette[i + 1][c] - v) * (scaled - i)));
    return `rgb(${rgb.join(",")})`;
  }

  function drawMap(canvas, rates) {
    const ctx = canvasContext(canvas);
    ctx.clearRect(0, 0, 360, 360);
    const tile = span / model.SIDE;
    for (let i = 0; i < rates.length; i++) {
      ctx.fillStyle = color(rates[i]);
      ctx.fillRect(px(i % model.SIDE * model.BIN), py((Math.floor(i / model.SIDE) + 1) * model.BIN), tile + 0.2, tile + 0.2);
    }
    background(ctx, data().barrier);
  }

  function dot(ctx, x, y, radius, color) {
    ctx.beginPath();
    ctx.arc(px(x), py(y), radius, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
  }

  function drawPath(canvas, track, spikes) {
    const ctx = canvasContext(canvas);
    ctx.clearRect(0, 0, 360, 360);
    ctx.fillStyle = "#f9fbfd";
    ctx.fillRect(px(0), py(70), span, span);
    ctx.strokeStyle = "rgba(88, 113, 134, 0.31)";
    ctx.lineWidth = 0.55;
    ctx.beginPath();
    let lastValid = false;
    for (let f = 0; f < track.x.length; f++) {
      const x = track.x[f], y = track.y[f];
      if (!Number.isFinite(x)) {
        lastValid = false;
        continue;
      }
      if (lastValid) ctx.lineTo(px(x), py(y));
      else ctx.moveTo(px(x), py(y));
      lastValid = true;
    }
    ctx.stroke();
    for (const t of spikes) {
      const f = Math.floor(t / model.DT);
      dot(ctx, track.x[f], track.y[f], 2, "rgba(154, 51, 28, 0.78)");
    }
    background(ctx, data().barrier);
  }

  function highlight(ctx, track, spikes, frame) {
    for (let i = spikes.length - 1; i >= 0; i--) {
      const t = spikes[i];
      if (t >= (frame + 1) * model.DT) continue;
      if (t < frame * model.DT - 1000) break;
      const f = Math.floor(t / model.DT);
      dot(ctx, track.x[f], track.y[f], 4, "#e54a21");
    }
  }

  function copy(index) {
    const canvas = plots[index];
    const ctx = canvasContext(canvas);
    ctx.clearRect(0, 0, 360, 360);
    ctx.drawImage(bases[index], 0, 0, 360, 360);
    return ctx;
  }

  function drawRatIcon(ctx) {
    ctx.lineCap = "round";
    ctx.lineWidth = 3.4;
    ctx.stroke(ratTail);
    ctx.strokeStyle = "#31445f";
    ctx.lineWidth = 1.6;
    ctx.stroke(ratTail);
    ctx.strokeStyle = "#fff";
    ctx.lineWidth = 1.8;
    ctx.stroke(ratBody);
    ctx.fillStyle = "#31445f";
    ctx.fill(ratBody);
    ctx.fillStyle = "#fff";
    ctx.beginPath();
    ctx.arc(5.6, -1, 0.85, 0, 2 * Math.PI);
    ctx.fill();
  }

  function drawRobotIcon(ctx) {
    ctx.stroke(robotWheels);
    ctx.fillStyle = "#164354";
    ctx.fill(robotWheels);
    ctx.stroke(robotBody);
    ctx.fillStyle = "#087f8e";
    ctx.fill(robotBody);
    ctx.fillStyle = "#d6f2f3";
    ctx.beginPath();
    ctx.arc(-1.5, 0, 2.15, 0, 2 * Math.PI);
    ctx.fill();
    // A chevron points in the same direction as the robot's forward LiDAR ray.
    ctx.beginPath();
    ctx.moveTo(4.3, -2.3);
    ctx.lineTo(6.5, 0);
    ctx.lineTo(4.3, 2.3);
    ctx.lineWidth = 1.35;
    ctx.stroke();
  }

  function pose(ctx, x, y, heading, robot) {
    let distance;
    if (robot) {
      ctx.lineWidth = 0.8;
      distance = model.scan(x, y, heading, data().barrier, surfaces.value, hit => {
        ctx.strokeStyle = Number.isFinite(hit.normal) ? "rgba(11,120,119,.55)" : "rgba(20,136,159,.24)";
        ctx.beginPath();
        ctx.moveTo(px(x), py(y));
        ctx.lineTo(px(hit.x), py(hit.y));
        ctx.stroke();
      });
    }
    ctx.save();
    ctx.translate(px(x), py(y));
    // Keep the markers legible on a narrow panel without covering much of the track.
    const scale = Math.min(1.65, 360 / (ctx.canvas.clientWidth || 360));
    ctx.scale(scale, scale);
    ctx.strokeStyle = "#fff";
    ctx.lineWidth = 1.8;
    if (robot) {
      ctx.rotate(-heading);
      drawRobotIcon(ctx);
    } else {
      drawRatIcon(ctx);
    }
    ctx.restore();
    return distance;
  }

  function stamp(ms) {
    const sec = Math.floor(ms / 1000);
    return `${Math.floor(sec / 60)}:${String(sec % 60).padStart(2, "0")}`;
  }

  function readout(distance, voltage, spikeCount) {
    const current = Math.round(1000 * model.currentFor(distance, settings()));
    return `LiDAR distance ${Number.isFinite(distance) ? distance.toFixed(1) + " cm" : "—"}  ·  LIF ${current} pA, ${voltage.toFixed(1)} mV  ·  ${spikeCount} simulated spikes`;
  }

  function overlay() {
    const { track } = data();
    const robotCtx = copy(2);
    if (driving()) {
      copy(0);
      const { x, y, heading, robotTime, goal, neuron, spikes } = driver;
      if (goal) {
        dot(robotCtx, goal.x, goal.y, 5, "#fff");
        dot(robotCtx, goal.x, goal.y, 3.7, "#286a56");
      }
      const distance = pose(robotCtx, x, y, heading, true);
      byId("readout").textContent = `${stamp(robotTime)}  ·  ${driver.status}  ·  ${readout(distance, neuron.voltage, spikes.length)}`;
      return;
    }
    const frame = Math.floor(clock / model.DT);
    const ratCtx = copy(0);
    time.value = frame;
    byId("clock").textContent = `${stamp(clock)} / ${stamp((track.x.length - 1) * model.DT)}`;
    const x = track.x[frame], y = track.y[frame];
    if (collectReplay && clock === 0) {
      if (Number.isFinite(x)) pose(ratCtx, x, y, track.heading[frame], false);
      byId("readout").textContent = "Robot reset · 0 simulated spikes. Play replay to start collecting.";
      return;
    }
    if (!Number.isFinite(x)) {
      byId("readout").textContent = "Tracking gap at this time. Replay will resume at the next valid sample.";
      return;
    }
    pose(ratCtx, x, y, track.heading[frame], false);
    const distance = pose(robotCtx, x, y, track.heading[frame], true);
    highlight(ratCtx, track, track.spikes, frame);
    highlight(robotCtx, track, replaySpikes, frame);
    const extent = wholeReplay() ? " in whole replay" : " so far";
    byId("readout").textContent = readout(distance, result.prediction.voltage[frame], replaySpikes.length) + extent;
  }

  function metrics() {
    const { rat, barrier, occupancy } = data();
    const bot = wholeReplay() ? result.bot : null;
    byId("error").textContent = bot
      ? rateLabel(model.rmse(rat.rates, bot.rates, occupancy.dwell)) + " Hz" : "—";
    const regions = byId("regions");
    regions.replaceChildren();
    const names = ["Right outer wall", "Left of inserted barrier", "Right of inserted barrier"];
    for (let i = 0; i < (barrier ? names.length : 1); i++) {
      const row = regions.insertRow();
      const header = document.createElement("th");
      header.scope = "row";
      header.textContent = names[i];
      row.append(header);
      row.insertCell().textContent = rateLabel(rat.regionalRates[i]);
      row.insertCell().textContent = rateLabel(bot?.regionalRates[i]);
    }
  }

  function drawRat() {
    const { track, rat } = data();
    drawPath(bases[0], track, track.spikes);
    drawMap(plots[1], rat.rates);
  }

  function drawReplay() {
    const { track, barrier } = data();
    const full = wholeReplay();
    let visited = track;
    replaySpikes = result.prediction.spikes;
    let rates = result.bot.rates;
    if (!full) {
      const frames = Math.floor(clock / model.DT);
      visited = { x: track.x.subarray(0, frames), y: track.y.subarray(0, frames) };
      replaySpikes = replaySpikes.filter(t => t < frames * model.DT);
      rates = model.accumulate(replaySpikes, model.tally(visited, barrier)).rates;
    }
    drawPath(bases[2], visited, replaySpikes);
    drawMap(plots[3], rates);
    byId("robot-map-title").textContent = full ? "2D firing rate · whole replay" : "2D firing rate · replay so far";
  }

  function drawRobot() {
    const { barrier } = data();
    if (driving()) {
      drawPath(bases[2], driver.path, driver.spikes);
      drawMap(plots[3], model.accumulate(driver.spikes, model.tally(driver.path, barrier)).rates);
    } else {
      drawReplay();
      metrics();
    }
    overlay();
  }

  function updateModel() {
    const p = settings();
    byId("width-value").textContent = `${p.width} cm`;
    byId("gain-value").textContent = `${Math.round(p.gain * 1000)} pA`;
    byId("tau-value").textContent = `${p.tau} ms`;
    if (!driving()) {
      const selected = data();
      const prediction = model.simulate(distances(selected), p, true);
      result = { prediction, bot: model.accumulate(prediction.spikes, selected.occupancy) };
    }
    drawRobot();
  }

  function resize() {
    for (const [i, canvas] of plots.entries()) {
      const resolution = Math.max(1, Math.round(canvas.clientWidth * Math.min(2, devicePixelRatio)));
      canvas.width = canvas.height = bases[i].width = bases[i].height = resolution;
    }
    drawRat();
    drawRobot();
  }

  function tick(now) {
    raf = 0;
    const elapsed = previousTick ? Math.min(100, now - previousTick) : 0;
    previousTick = now;
    if (driving()) {
      if (!driver.route.length) return;
      driver.pending += elapsed * 4;
      const p = { ...model.lif, tau: settings().tau };
      while (driver.pending >= model.DT && driver.route.length) {
        move(p);
        driver.pending -= model.DT;
      }
      drawRobot();
      if (driver.route.length) raf = requestAnimationFrame(tick);
      else previousTick = 0;
    } else if (playing) {
      const end = replayEnd();
      clock = Math.min(end, clock + elapsed * Number(byId("speed").value));
      // Update accumulated history ten times a second; keep the pose animated every frame.
      if (collectReplay && (now - lastReplayDraw >= 100 || clock >= end)) {
        lastReplayDraw = now;
        drawReplay();
        if (clock >= end) metrics();
      }
      overlay();
      if (clock >= end) stop();
      else raf = requestAnimationFrame(tick);
    }
  }

  function move(p) {
    const next = driver.route[0];
    const dx = next.x - driver.x, dy = next.y - driver.y;
    const distance = Math.hypot(dx, dy);
    const step = 14 * model.DT / 1000;
    if (distance > 0) driver.heading = Math.atan2(dy, dx);
    if (distance <= step) {
      driver.x = next.x;
      driver.y = next.y;
      driver.route.shift();
    } else {
      driver.x += dx * step / distance;
      driver.y += dy * step / distance;
    }
    driver.path.x.push(driver.x);
    driver.path.y.push(driver.y);
    const measured = model.scan(driver.x, driver.y, driver.heading, data().barrier, surfaces.value);
    const start = driver.robotTime;
    const end = start + model.DT;
    BorderNavigation.advanceLif(driver.neuron, model.currentFor(measured, settings()), p, start, end,
      t => driver.spikes.push(Math.min(t, end - 0.00001)));
    driver.robotTime = end;
    if (!driver.route.length) driver.status = "Target reached";
  }

  function stop() {
    cancelAnimationFrame(raf);
    raf = previousTick = 0;
    playing = false;
    play.textContent = "Play replay";
  }

  function resetDriver() {
    stop();
    driver = {
      x: 12, y: 12, heading: 0, robotTime: 0, pending: 0, path: { x: [], y: [] },
      route: [], goal: null, spikes: [], neuron: BorderNavigation.newNeuron(model.lif.rest, 0), status: "Select a target",
    };
  }

  function navigate(x, y) {
    if (data().barrier && x >= model.WALL.left - 1 && x <= model.WALL.right + 1 && y <= model.WALL.top + 1) {
      driver.status = "Target overlaps barrier";
      overlay();
      return;
    }
    driver.goal = { x, y };
    driver.route = model.route(driver, driver.goal, data().barrier);
    driver.status = "Navigating";
    if (!raf) raf = requestAnimationFrame(tick);
  }

  function selectTrial() {
    resetDriver();
    clock = 0;
    collectReplay = false;
    time.max = data().track.x.length - 1;
    drawRat();
    updateModel();
  }

  play.addEventListener("click", () => {
    if (playing) {
      stop();
      if (collectReplay) drawRobot();
      return;
    }
    if (time.value === time.max) {
      clock = 0;
      if (collectReplay) drawRobot();
    }
    playing = true;
    play.textContent = "Pause replay";
    raf = requestAnimationFrame(tick);
  });
  byId("restart").addEventListener("click", () => {
    stop();
    clock = 0;
    collectReplay = true;
    lastReplayDraw = 0;
    drawRobot();
  });
  time.addEventListener("input", () => {
    stop();
    clock = time.valueAsNumber * model.DT;
    if (collectReplay) drawRobot();
    else overlay();
  });
  trial.addEventListener("change", selectTrial);
  motion.addEventListener("change", () => {
    const drive = driving();
    byId("replay-controls").hidden = drive;
    byId("error-panel").hidden = drive;
    byId("drive-controls").hidden = !drive;
    byId("drive-note").hidden = !drive;
    if (drive) byId("robot-map-title").textContent = "2D firing rate · own navigation";
    plots[2].classList.toggle("navigable", drive);
    selectTrial();
  });
  function editModel() {
    if (driving()) resetDriver();
    updateModel();
  }

  surfaces.addEventListener("change", editModel);
  for (const knob of knobs) {
    knob.addEventListener("input", () => {
      byId("fit-status").textContent = "Manual values. Use trial 1 to calibrate before switching to trials 2 and 3.";
      cancelAnimationFrame(pending);
      pending = requestAnimationFrame(editModel);
    });
  }
  lock.addEventListener("change", () => {
    knobs.forEach(knob => { knob.disabled = lock.checked; });
    byId("fit").disabled = lock.checked;
  });
  byId("fit").addEventListener("click", () => {
    const baseline = trials[0];
    fit ??= model.fit(distances(baseline, "aligned"), baseline.occupancy, baseline.rat.rates);
    knobs[0].value = fit.settings.width;
    knobs[1].value = Math.round(fit.settings.gain * 1000);
    knobs[2].value = fit.settings.tau;
    byId("fit-status").textContent = `Trial 1 only · fit RMSE ${rateLabel(fit.error)} Hz with τ fixed at ${fit.settings.tau} ms.`;
    editModel();
  });
  function driveToInputs(event) {
    event.preventDefault();
    navigate(byId("target-x").valueAsNumber, byId("target-y").valueAsNumber);
  }

  byId("drive-controls").addEventListener("submit", driveToInputs);
  plots[2].addEventListener("click", event => {
    if (!driving()) return;
    const bounds = plots[2].getBoundingClientRect();
    const coord = value => Math.max(2, Math.min(68, Math.round(value * model.SIZE / span)));
    const x = coord((event.clientX - bounds.left) / bounds.width * 360 - origin);
    const y = coord(floor - (event.clientY - bounds.top) / bounds.height * 360);
    byId("target-x").value = x;
    byId("target-y").value = y;
    navigate(x, y);
  });
  byId("clear").addEventListener("click", () => {
    resetDriver();
    drawRobot();
  });

  selectTrial();
  resize();
  new ResizeObserver(resize).observe(plots[0]);
  const frame = window.frameElement;
  if (frame?.closest(".border-bjerknes-lab")) {
    const main = document.querySelector("main");
    new ResizeObserver(() => {
      frame.parentElement.style.height = `${Math.ceil(main.getBoundingClientRect().height) + 3}px`;
    }).observe(main);
  }
})();
