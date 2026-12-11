const byId = id => document.getElementById(id);
const chart = byId("chart");
const trace = byId("trace");
const baseline = byId("baseline");
const gain = byId("gain");
const tau = byId("tau");
const threshold = byId("threshold");
const isBorder = document.body.dataset.calibration === "border";
const probe = byId(isBorder ? "probe-distance" : "probe-speed");
const yaw = byId("probe-yaw");
const fieldWidth = byId("field-width");
const wallBand = isBorder && new URLSearchParams(window.location.search).get("recording") === "wall";
const recording = isBorder ? (wallBand ? borderWallRecording : borderCellRecording) : speedCellRecording;
const edges = isBorder ? recording.distance_edges_cm : recording.speed_edges_cm_s;
const inputMax = edges.at(-1);
const inputUnit = isBorder ? "cm" : "cm/s";
const feature = isBorder ? "wall distance estimated from LiDAR" : "running speed";
const chartLabel = isBorder ? "LiDAR distance to south wall (cm)" : "Running speed (cm/s)";
const resistance = 100; // MΩ, equivalent to mV/nA
const rest = -65; // mV; also the reset voltage
const refractory = 2; // ms
const { min_occupancy_s: minTime, calibration, validation } = recording;
const bins = edges.slice(0, -1).map((low, i) => ({
  low,
  high: edges[i + 1],
  input: (low + edges[i + 1]) / 2,
  aTime: calibration.occupancy_s[i],
  bTime: validation.occupancy_s[i],
  aSpikes: calibration.spikes[i],
  bSpikes: validation.spikes[i],
}));
for (const bin of bins) {
  bin.aRate = bin.aTime >= minTime ? bin.aSpikes / bin.aTime : null;
  bin.bRate = bin.bTime >= minTime ? bin.bSpikes / bin.bTime : null;
}
const shared = bins.filter(bin => bin.aRate !== null && bin.bRate !== null);
const colors = { a: "#0b6371", b: "#6740a1", model: "#a63d25", grid: "#d9e3eb", axis: "#748699" };
let downloadUrl;
let probeReading;
let robot = null;
let navigationTimer = null;

function timeToSpike(drive, gap, timeConstant) {
  return drive <= gap ? Infinity : -timeConstant * Math.log1p(-gap / drive);
}

function inputCurrent(input, bias = baseline.valueAsNumber, strength = gain.valueAsNumber) {
  const drive = isBorder ? Math.exp(-0.5 * (input / fieldWidth.valueAsNumber) ** 2) : input / 100;
  return bias + strength * drive;
}

function modelRate(input, bias, strength) {
  const drive = resistance * inputCurrent(input, bias, strength);
  return 1000 / (refractory + timeToSpike(drive, threshold.valueAsNumber - rest, tau.valueAsNumber));
}

function weightedError(rateKey, timeKey) {
  const numerator = shared.reduce((sum, bin) => sum + bin[timeKey] * (modelRate(bin.input) - bin[rateKey]) ** 2, 0);
  const time = shared.reduce((sum, bin) => sum + bin[timeKey], 0);
  return Math.sqrt(numerator / time);
}

function fitCalibration() {
  const samples = bins.filter(bin => bin.aRate !== null);
  let best = { bias: baseline.valueAsNumber, gain: gain.valueAsNumber, loss: Infinity };
  function search(biasMin, biasMax, gainMin, gainMax, step) {
    for (let b = biasMin; b <= biasMax; b += step) {
      for (let g = gainMin; g <= gainMax; g += step) {
        const loss = samples.reduce((sum, bin) => sum + bin.aTime * (modelRate(bin.input, b / 10000, g / 10000) - bin.aRate) ** 2, 0);
        if (loss < best.loss) best = { bias: b / 10000, gain: g / 10000, loss };
      }
    }
  }
  // Fit the current parameters at the displayed threshold and time constant.
  search(0, 3500, 0, 6000, 50);
  for (const step of [10, 2, 1]) {
    const b = Math.round(best.bias * 10000), g = Math.round(best.gain * 10000);
    search(Math.max(0, b - 5 * step), Math.min(3500, b + 5 * step),
           Math.max(0, g - 5 * step), Math.min(6000, g + 5 * step), step);
  }
  baseline.value = best.bias.toFixed(4);
  gain.value = best.gain.toFixed(4);
  update();
  spatial?.update();
}

function draw() {
  const width = Math.max(240, Math.round(chart.clientWidth));
  const height = chart.clientHeight;
  const left = 46;
  const right = width - 14;
  const rateTop = 13;
  const rateBottom = height - 128;
  const timeTop = height - 90;
  const timeBottom = height - 37;
  const tick = Math.max(1, Math.ceil(Math.max(modelRate(0), modelRate(inputMax), ...bins.flatMap(b => [b.aRate, b.bRate])) / 4));
  const topTime = Math.ceil(Math.max(...bins.flatMap(b => [b.aTime, b.bTime])) / 20) * 20;
  const x = input => left + input / inputMax * (right - left);
  const y = hz => rateBottom - hz / (4 * tick) * (rateBottom - rateTop);
  const ty = seconds => timeBottom - seconds / topTime * (timeBottom - timeTop);
  const line = (x1, y1, x2, y2, color) => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${color}"/>`;
  const label = (px, py, value, anchor = "middle") => `<text x="${px}" y="${py}" text-anchor="${anchor}">${value}</text>`;
  const parts = [
    `<title id="chart-title">Rat firing rate by ${feature}</title>`,
    `<desc id="chart-description">Firing rate against ${feature}, with the LIF prediction and two recorded blocks. Paired bars show tracked time in each bin.</desc>`,
  ];
  for (let i = 0; i <= 4; i++) {
    parts.push(line(left, y(i * tick), right, y(i * tick), colors.grid), label(left - 6, y(i * tick) + 4, i * tick, "end"));
  }
  for (const seconds of [0, topTime / 2, topTime]) {
    parts.push(line(left, ty(seconds), right, ty(seconds), colors.grid), label(left - 6, ty(seconds) + 4, seconds, "end"));
  }
  parts.push(line(left, rateTop, left, rateBottom, colors.axis), line(left, timeTop, left, timeBottom, colors.axis));
  parts.push('<text class="axis-label" transform="rotate(-90)" x="' + -(rateTop + rateBottom) / 2 + '" y="13" text-anchor="middle">Firing rate (Hz)</text>');
  parts.push('<text class="axis-label" transform="rotate(-90)" x="' + -(timeTop + timeBottom) / 2 + '" y="13" text-anchor="middle">Time (s)</text>');
  for (let v = 0; v <= inputMax; v += inputMax / 5) {
    parts.push(label(x(v), timeBottom + 16, v));
  }
  parts.push(`<text class="axis-label" x="${(left + right) / 2}" y="${height - 4}" text-anchor="middle">${chartLabel}</text>`);

  const model = Array.from({ length: 101 }, (_, i) => `${x(i * inputMax / 100)},${y(modelRate(i * inputMax / 100))}`).join(" ");
  parts.push(`<polyline data-series="model" points="${model}" fill="none" stroke="${colors.model}" stroke-width="2.4"/>`);
  if (!robot || BorderNavigation.WALLS[robot.wallIndex] === recording.wall) {
    parts.push(`<circle cx="${x(probeReading)}" cy="${y(modelRate(probeReading))}" r="4.3" fill="white" stroke="${colors.model}" stroke-width="2"><title>Test ${feature}</title></circle>`);
  }
  const barWidth = (right - left) / 27;
  for (const bin of bins) {
    const pos = x(bin.input);
    parts.push(`<rect x="${pos - barWidth - 1}" y="${ty(bin.aTime)}" width="${barWidth}" height="${timeBottom - ty(bin.aTime)}" fill="${colors.a}" opacity=".78"/>`);
    parts.push(`<rect x="${pos + 1}" y="${ty(bin.bTime)}" width="${barWidth}" height="${timeBottom - ty(bin.bTime)}" fill="${colors.b}" opacity=".6"/>`);
    const binLabel = `${bin.low}–${bin.high} ${inputUnit}`;
    if (bin.aRate !== null) {
      parts.push(`<circle data-series="calibration" cx="${pos}" cy="${y(bin.aRate)}" r="4.3" fill="${colors.a}"><title>Calibration, ${binLabel}: ${bin.aRate.toFixed(2)} Hz in ${bin.aTime.toFixed(1)} s</title></circle>`);
    }
    if (bin.bRate !== null) {
      const row = y(bin.bRate);
      parts.push(`<path data-series="validation" d="M${pos},${row - 5} L${pos + 5},${row} L${pos},${row + 5} L${pos - 5},${row} Z" fill="white" stroke="${colors.b}" stroke-width="1.75"><title>Validation, ${binLabel}: ${bin.bRate.toFixed(2)} Hz in ${bin.bTime.toFixed(1)} s</title></path>`);
    }
  }
  chart.setAttribute("viewBox", `0 0 ${width} ${height}`);
  chart.innerHTML = parts.join("");
}

function scanProbe() {
  const pose = robot ?? { x: 0, y: probe.valueAsNumber - 50, heading: yaw.valueAsNumber * Math.PI / 180 };
  const wall = robot ? BorderNavigation.WALLS[robot.wallIndex] : recording.wall;
  const { hits, distance } = BorderNavigation.sense(pose.x, pose.y, pose.heading, wall);
  const px = value => 100 + value * 40;
  const py = value => 92 - value * 40;
  const cx = px(pose.x / 25), cy = py(pose.y / 25);
  const beams = hits.filter(hit => hit.valid).map(hit => {
    const isForward = hit.sector === 18;
    return `<line data-lidar-ray="${hit.sector}" x1="${cx}" y1="${cy}" x2="${px(hit.wx)}" y2="${py(hit.wy)}" stroke="${isForward ? colors.b : colors.axis}" opacity="${isForward ? 1 : 0.55}" stroke-width="${isForward ? 2 : 1}"/>`;
  });
  const boundaries = { south: "20,172 180,172", east: "180,172 180,12", north: "180,12 20,12", west: "20,12 20,172" };
  const trajectory = robot ? `<polyline data-robot-path="true" points="${robot.path.map(([x, y]) => `${px(x / 25)},${py(y / 25)}`).join(" ")}" fill="none" stroke="${colors.model}" stroke-width="2"/>` : "";
  const svg = byId("lidar-scan");
  svg.setAttribute("viewBox", "0 0 200 192");
  svg.innerHTML = `<title id="lidar-scan-title">Simulated 36-ray scan with forward beam in purple and the selected ${wall} wall in teal</title>
    <rect x="20" y="12" width="160" height="160" fill="#f2f6fa" stroke="${colors.axis}"/>
    ${beams.join("")}${trajectory}<polyline points="${boundaries[wall]}" stroke="${colors.a}" stroke-width="3"/>
    <path d="M 7,0 L -5,-4 L -5,4 Z" transform="translate(${cx} ${cy}) rotate(${-pose.heading * 180 / Math.PI})" fill="${colors.model}" stroke="white"/>
    <text x="100" y="189" text-anchor="middle">${wall[0].toUpperCase() + wall.slice(1)} wall · 1 m arena</text>`;
  byId("forward-range").value = `${(hits[18].range * 25).toFixed(1)} cm`;
  byId("sensed-distance").value = `${distance.toFixed(1)} cm`;
  byId("wall-distance-label").textContent = `reconstructed ${wall}-wall distance`;
  byId("probe-distance-value").value = `${probe.valueAsNumber} cm`;
  byId("probe-yaw-value").value = `${yaw.valueAsNumber}°`;
  return distance;
}

function drawTrace() {
  const current = inputCurrent(probeReading);
  const timeConstant = tau.valueAsNumber, spikeThreshold = threshold.valueAsNumber;
  const drive = resistance * current;
  const crossing = timeToSpike(drive, spikeThreshold - rest, timeConstant);
  const width = Math.max(240, Math.round(trace.clientWidth));
  const height = trace.clientHeight;
  const left = 52, right = width - 14, top = 32, bottom = height - 34;
  const duration = 1000;
  const x = ms => left + ms / duration * (right - left);
  const y = voltage => bottom - (voltage - rest) / (spikeThreshold + 3 - rest) * (bottom - top);
  const points = [], spikeTimes = [];
  if (robot) {
    const start = Math.max(0, robot.time - duration);
    for (const sample of robot.trace) points.push(`${x(sample.t - start)},${y(sample.voltage)}`);
    for (const time of robot.spikes) spikeTimes.push(time - start);
  } else {
    const voltageAt = ms => rest - drive * Math.expm1(-ms / timeConstant);
    for (let start = 0; start < duration; start += crossing + refractory) {
      const end = Math.min(start + crossing, duration);
      for (let t = start; t < end; t += 4) points.push(`${x(t)},${y(voltageAt(t - start))}`);
      points.push(`${x(end)},${y(voltageAt(end - start))}`);
      if (start + crossing <= duration) {
        spikeTimes.push(end);
        points.push(`${x(end)},${y(rest)}`, `${x(Math.min(end + refractory, duration))},${y(rest)}`);
      }
    }
  }
  const spikeMarkers = spikeTimes.map(t => `<line data-spike="true" x1="${x(t)}" x2="${x(t)}" y1="7" y2="21" stroke="${colors.model}" stroke-width="1.5"/>`);
  const labels = [0, 250, 500, 750, 1000].map(ms => `<text x="${x(ms)}" y="${bottom + 16}" text-anchor="middle">${ms}</text>`);
  trace.setAttribute("viewBox", `0 0 ${width} ${height}`);
  trace.innerHTML = `<title id="trace-chart-title">LIF membrane voltage at ${probeReading.toFixed(1)} ${inputUnit}</title>
    <desc id="trace-chart-description">Each threshold crossing produces a spike tick at the top and resets the membrane voltage.</desc>
    <text x="${left - 6}" y="17" text-anchor="end">Spikes</text>
    <line x1="${left}" x2="${right}" y1="${y(spikeThreshold)}" y2="${y(spikeThreshold)}" stroke="${colors.axis}" stroke-dasharray="4 4"/>
    <line x1="${left}" x2="${right}" y1="${y(rest)}" y2="${y(rest)}" stroke="${colors.grid}"/>
    <text x="${left - 5}" y="${y(spikeThreshold) + 4}" text-anchor="end">${spikeThreshold} mV</text>
    <text x="${left - 5}" y="${y(rest) + 4}" text-anchor="end">${rest} mV</text>
    <polyline data-series="voltage" points="${points.join(" ")}" fill="none" stroke="${colors.model}" stroke-width="2"/>
    ${spikeMarkers.join("")}${labels.join("")}
    <text class="axis-label" x="${(left + right) / 2}" y="${height - 3}" text-anchor="middle">Time (ms)</text>`;
  byId("probe-current").value = `${current.toFixed(3)} nA`;
  const rate = robot ? robot.rate : modelRate(probeReading);
  byId("probe-rate").value = rate === null ? "—" : `${rate.toFixed(2)} Hz`;
  if (isBorder) byId("probe-rate-label").textContent = robot ? "decoded spike rate" : "steady-state firing";
  byId("probe-spikes").value = `${spikeMarkers.length} spikes`;
}

function stopTimer() {
  clearInterval(navigationTimer);
  navigationTimer = null;
}

function updateNavigationControls() {
  const run = byId("run-navigation");
  run.textContent = navigationTimer !== null ? "Pause robot" : robot ? "Resume robot" : "Run robot";
  run.disabled = Boolean(robot?.stop);
  byId("step-navigation").disabled = navigationTimer !== null || Boolean(robot?.stop);
  byId("reset-navigation").hidden = !robot;
  byId("manual-probe").hidden = !robot;
  byId("probe-controls").hidden = Boolean(robot);
  byId("navigation-settings").hidden = !robot;
}

function updateNavigation() {
  const clearance = byId("wall-clearance").valueAsNumber;
  byId("wall-clearance-value").value = `${clearance} cm`;
  byId("navigation-target").value = `${modelRate(clearance).toFixed(2)} Hz`;
  byId("navigation-error").value = `${(probeReading - clearance).toFixed(1)} cm`;
  byId("navigation-time").textContent = `Time ${(robot.time / 1000).toFixed(2)} s`;
  const wall = BorderNavigation.WALLS[robot.wallIndex];
  const description = robot.stop ?? `${robot.phase} · ${wall} wall`;
  const state = byId("navigation-state");
  if (state.textContent !== description) state.textContent = description;
}

function navigationStep() {
  const clearance = byId("wall-clearance").valueAsNumber;
  robot ??= BorderNavigation.create(clearance, rest);
  BorderNavigation.step(robot, clearance, {
    rest, refractory, resistance, timeToSpike, current: inputCurrent,
    threshold: threshold.valueAsNumber, tau: tau.valueAsNumber, targetRate: modelRate(clearance),
  });
  if (robot.stop) stopTimer();
  updateNavigationControls();
  update();
}

function update() {
  probeReading = isBorder ? scanProbe() : probe.valueAsNumber;
  byId("baseline-value").value = `${baseline.valueAsNumber.toFixed(4)} nA`;
  byId("gain-value").value = `${gain.valueAsNumber.toFixed(4)} ${isBorder ? "nA" : "nA/(m/s)"}`;
  byId("tau-value").value = `${tau.valueAsNumber} ms`;
  byId("threshold-value").value = `${threshold.valueAsNumber} mV`;
  if (isBorder) byId("field-width-value").value = `${fieldWidth.valueAsNumber} cm`;
  else byId("probe-speed-value").value = `${probe.valueAsNumber} cm/s`;
  if (robot) updateNavigation();
  byId("calibration-error").value = `${weightedError("aRate", "aTime").toFixed(2)} Hz`;
  byId("validation-error").value = `${weightedError("bRate", "bTime").toFixed(2)} Hz`;
  draw();
  drawTrace();
}

if (wallBand) {
  for (const label of document.querySelectorAll("[data-rat-unit]")) {
    label.textContent = `Rat MEC unit ${recording.unit} · session ${recording.session}`;
  }
}
const spatial = isBorder ? mountBorderSpatial(wallBand ? borderWallReplay : borderCellReplay, () => ({
  rest, refractory, resistance, timeToSpike, tau: tau.valueAsNumber,
  threshold: threshold.valueAsNumber, bias: baseline.valueAsNumber,
  gain: gain.valueAsNumber, width: fieldWidth.valueAsNumber,
}), example => {
  baseline.value = example.bias;
  gain.value = example.gain;
  fieldWidth.value = example.width;
  tau.value = example.tau;
  threshold.value = example.threshold;
  update();
}, wallBand) : null;
const controls = [baseline, gain, tau, threshold, probe, yaw, fieldWidth].filter(Boolean);
for (const input of controls) input.addEventListener("input", update);
if (isBorder) {
  for (const input of [baseline, gain, tau, threshold, fieldWidth]) input.addEventListener("input", spatial.update);
  byId("wall-clearance").addEventListener("input", update);
  byId("step-navigation").addEventListener("click", navigationStep);
  byId("run-navigation").addEventListener("click", () => {
    if (navigationTimer !== null) {
      stopTimer();
      updateNavigationControls();
      return;
    }
    navigationTimer = setInterval(navigationStep, BorderNavigation.STEP_MS);
    navigationStep();
  });
  byId("reset-navigation").addEventListener("click", () => {
    stopTimer();
    robot = BorderNavigation.create(byId("wall-clearance").valueAsNumber, rest);
    updateNavigationControls();
    update();
  });
  byId("manual-probe").addEventListener("click", () => {
    stopTimer();
    robot = null;
    updateNavigationControls();
    update();
  });
}
byId("fit").addEventListener("click", fitCalibration);
byId("reset").addEventListener("click", () => {
  for (const input of controls) input.value = input.defaultValue;
  if (isBorder) {
    byId("wall-clearance").value = byId("wall-clearance").defaultValue;
    stopTimer();
    robot = null;
    updateNavigationControls();
    spatial.reset();
  }
  update();
});
byId("csv").addEventListener("click", event => {
  const binsHeader = isBorder ? "lidar_distance_low_cm,lidar_distance_high_cm" : "speed_low_cm_s,speed_high_cm_s";
  const rows = [`${binsHeader},calibration_s,calibration_spikes,calibration_hz,validation_s,validation_spikes,validation_hz,model_hz`];
  for (const b of bins) rows.push([b.low, b.high, b.aTime, b.aSpikes, b.aRate, b.bTime, b.bSpikes, b.bRate, modelRate(b.input)].join(","));
  if (downloadUrl) URL.revokeObjectURL(downloadUrl);
  downloadUrl = URL.createObjectURL(new Blob([rows.join("\n") + "\n"], { type: "text/csv" }));
  event.currentTarget.href = downloadUrl;
});
new ResizeObserver(draw).observe(chart);
new ResizeObserver(drawTrace).observe(trace);
const frame = window.frameElement;
if (frame?.closest(".speed-calibration-lab, .border-calibration-lab")) {
  const main = document.querySelector("main");
  new ResizeObserver(() => {
    frame.parentElement.style.height = `${Math.ceil(main.getBoundingClientRect().height) + 3}px`;
  }).observe(main);
}
update();

// Reuse the displayed steady-state scores when the speed replay saves a run.
// These are not scores of its dynamically integrated spike train.
if (!isBorder) globalThis.SpeedTuningExperiment = {
  snapshot: () => ({
    speed_edges_cm_s: edges,
    calibration: { dwell_s: bins.map(b => b.aTime), spike_counts: bins.map(b => b.aSpikes), rates_hz: bins.map(b => b.aRate) },
    validation: { dwell_s: bins.map(b => b.bTime), spike_counts: bins.map(b => b.bSpikes), rates_hz: bins.map(b => b.bRate) },
    model_steady_state_rates_hz: bins.map(b => modelRate(b.input)),
    shared_scoring_bins: bins.map(b => b.aRate !== null && b.bRate !== null),
    calibration_rmse_hz: weightedError("aRate", "aTime"), validation_rmse_hz: weightedError("bRate", "bTime"),
    definition: "Constant-speed LIF rate at each bin center; RMSE weights shared valid bins by that block's dwell time.",
  }),
};
