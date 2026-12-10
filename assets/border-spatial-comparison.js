/* Matched open-field comparison. Both sources are analyzed with the same bins and clock. */
window.mountBorderSpatial = function mountBorderSpatial(recording, lifParameters, loadLifExample, wallBand) {
  "use strict";
  const byId = id => document.getElementById(id);
  const step = recording.step_ms;
  const intervals = recording.sample_count - 1;
  const maps = { full: [0, intervals], train: [0, recording.split], test: [recording.split, intervals] };
  const palette = [[237, 246, 249], [131, 191, 208], [39, 105, 150], [25, 46, 88]];
  const scaleMax = 16;
  const mode = byId("spatial-mode");
  const block = byId("spatial-block");
  const offset = byId("field-offset");
  const localized = byId("field-localized");
  const center = byId("field-center");
  const span = byId("field-span");
  const secondary = byId("field-secondary");
  const offset2 = byId("field-offset-2");
  const center2 = byId("field-center-2");
  const clock = byId("spatial-clock");
  const play = byId("spatial-play");
  let replayLidar, explore, poses, modeName;
  let robotSpikes, robotMaps;
  let pending = false, animation = null, startedAt, startedFrame;

  function readDeltas(encoded, apply) {
    const bytes = atob(encoded);
    let value = 0, shift = 0, index = 0;
    for (let i = 0; i < bytes.length; i++) {
      const byte = bytes.charCodeAt(i);
      value |= (byte & 127) << shift;
      if (byte >= 128) {
        shift += 7;
      } else {
        apply(index++, (value & 1) ? -(value >> 1) - 1 : value >> 1);
        shift = 0;
        value = 0;
      }
    }
  }

  function unpack() {
    const xy = [];
    const totals = [0, 0];
    readDeltas(recording.xy, (index, delta) => {
      const axis = index % 2;
      totals[axis] += delta;
      if (axis === 1) xy.push(totals.map(value => value / 100));
    });
    const spikes = [];
    let interval = 0;
    readDeltas(recording.spikes, (_, delta) => {
      interval += delta;
      spikes.push(interval);
    });
    return { xy, spikes };
  }

  function robotRoute(xy) {
    let yaw = 0;
    return xy.map(([x, y], i) => {
      const previous = xy[Math.max(0, i - 3)];
      const next = xy[Math.min(intervals, i + 3)];
      const dx = next[0] - previous[0], dy = next[1] - previous[1];
      if (Math.hypot(dx, dy) >= .2) yaw = Math.atan2(dy, dx);
      return [x, y, yaw];
    });
  }

  function autonomousRoute() {
    const cmPerUnit = 25;
    const explorer = BorderCellModel.createExplorer("square", 23);
    const xy = [[0, 0, explorer.heading]];
    // A controller update every 100 ms at 20 cm/s. The scanner and LIF use
    // the same 20 ms sample intervals as the recorded track.
    for (let i = 0; i < intervals; i += 5) {
      const [x0, y0] = xy.at(-1);
      const { x, y, heading } = BorderCellModel.exploreStep(explorer, 2 / cmPerUnit);
      for (let j = 1; j <= 5 && xy.length <= intervals; j++) {
        const fraction = j / 5;
        xy.push([x0 + (x * cmPerUnit - x0) * fraction,
          y0 + (y * cmPerUnit - y0) * fraction, heading]);
      }
    }
    return xy;
  }

  function scanPose([x, y, heading]) {
    // Two raw samples touch the nominal arena edge. Place the ray origin
    // just inside the wall while retaining the recorded tile coordinates.
    const inward = coordinate => Math.max(-49.99, Math.min(49.99, coordinate));
    return BorderNavigation.sense(inward(x), inward(y), heading, "south");
  }

  function computeLidar(route) {
    return route.slice(0, intervals).map(pose => {
      const scan = scanPose(pose);
      return [scan.distance, 50 - scan.distanceTo("east")];
    });
  }

  function tileIndex([x, y]) {
    const bin = cm => Math.min(9, Math.max(0, Math.floor((cm + 50) / 10)));
    return bin(x) + 10 * bin(y);
  }

  function analyze(xy, spikeIndices) {
    const tiles = xy.map(tileIndex);
    return Object.fromEntries(Object.entries(maps).map(([key, [start, end]]) => {
      const occupancy = new Float64Array(100), counts = new Uint32Array(100);
      const averageStep = step / 1000;
      for (let i = start; i < end; i++) occupancy[tiles[i]]++;
      for (const i of spikeIndices) if (i >= start && i < end) counts[tiles[i]]++;
      return [key, {
        occupancy: occupancy.map(samples => samples * averageStep),
        counts,
        rates: Array.from(occupancy, (samples, i) => samples * averageStep >= 1 ?
          counts[i] / (samples * averageStep) : null),
      }];
    }));
  }

  function spatialRmse(rat, model) {
    let error = 0, seconds = 0;
    for (const [i, hz] of rat.rates.entries()) {
      if (hz === null || model.rates[i] === null) continue;
      const weight = rat.occupancy[i];
      error += weight * (hz - model.rates[i]) ** 2;
      seconds += weight;
    }
    return seconds ? `${Math.sqrt(error / seconds).toFixed(2)} Hz` : "—";
  }

  function rateColor(rate) {
    if (rate === null) return "#e1e6ec";
    const value = Math.min(scaleMax, rate) * 3 / scaleMax;
    const index = Math.min(2, Math.floor(value));
    const fraction = value - index;
    const rgb = palette[index].map((v, c) => Math.round(v + (palette[index + 1][c] - v) * fraction));
    return `rgb(${rgb.join(",")})`;
  }

  const xPx = cm => (cm + 50) * 1.6 + 26;
  const yPx = cm => (50 - cm) * 1.6 + 7;
  const points = ([x, y]) => `${xPx(x).toFixed(1)},${yPx(y).toFixed(1)}`;
  const arena = '<rect x="26" y="7" width="160" height="160" fill="none" stroke="#73849a"/><line x1="26" y1="167" x2="186" y2="167" stroke="#0b6371" stroke-width="2"/>';
  const axes = `<text x="26" y="180" text-anchor="middle">−50</text><text x="106" y="180" text-anchor="middle">0</text><text x="186" y="180" text-anchor="middle">50</text>
    <text x="22" y="13" text-anchor="end">50</text><text x="22" y="90" text-anchor="end">0</text><text x="22" y="167" text-anchor="end">−50</text>
    <text x="106" y="194" text-anchor="middle">x (cm)</text><text x="5" y="87" text-anchor="middle" transform="rotate(-90 5 87)">y (cm)</text>`;

  function plotRate(el, map) {
    const tiles = map.rates.map((hz, i) => {
      const x = (i % 10) * 16 + 26, y = 151 - Math.floor(i / 10) * 16;
      const value = hz === null ? "insufficient dwell" : `${hz.toFixed(2)} Hz`;
      return `<rect data-spatial-rate="${hz ?? ''}" x="${x}" y="${y}" width="16" height="16" fill="${rateColor(hz)}" stroke="white" stroke-width=".3"><title>${value} · ${map.counts[i]} spikes · ${map.occupancy[i].toFixed(2)} s</title></rect>`;
    }).join("");
    el.innerHTML = tiles + arena + axes;
  }

  function plotPath(el, xy, spikes, start, end, source) {
    const route = [];
    for (let i = start; i < end; i += 4) route.push(points(xy[i]));
    route.push(points(xy[end]));
    // Keep the maps exact; cap rendered markers on high-rate slider settings.
    let visible = spikes.filter(i => i >= start && i < end);
    const stride = Math.ceil(visible.length / 4500);
    if (stride > 1) visible = visible.filter((_, i) => i % stride === 0);
    const dots = visible.map(i => {
      const [x, y] = xy[i];
      return `<circle cx="${xPx(x).toFixed(1)}" cy="${yPx(y).toFixed(1)}" r=".88"/>`;
    });
    el.innerHTML = `<polyline data-spatial-track="${source}" fill="none" stroke="#74869a" stroke-opacity=".42" stroke-width=".57" points="${route.join(" ")}"/><g data-spatial-spikes="${source}" fill="#a63d25" opacity=".68">${dots.join("")}</g>${arena}${axes}<g data-spatial-cursor></g>`;
  }

  const rat = unpack();
  const ratPoses = robotRoute(rat.xy);
  const ratMap = analyze(rat.xy, rat.spikes);

  function simulate(scanSeries) {
    const { bias, gain, width, ...p } = lifParameters();
    const d0 = offset.valueAsNumber, alongCenter = center.valueAsNumber, alongSpan = span.valueAsNumber;
    const useAlong = localized.checked;
    const secondGain = useAlong ? secondary.valueAsNumber : 0;
    const secondDistance = offset2.valueAsNumber, secondCenter = center2.valueAsNumber;
    const neuron = BorderNavigation.newNeuron(p.rest, 0);
    const spikes = [];
    let interval = 0;
    const saveSpike = () => spikes.push(interval);
    for (const [distance, along] of scanSeries) {
      const normal = (distance - d0) / width;
      const tangent = useAlong ? (along - alongCenter) / alongSpan : 0;
      const firstField = Math.exp(-.5 * (normal * normal + tangent * tangent));
      const secondField = secondGain ? secondGain * Math.exp(-.5 * (
        ((distance - secondDistance) / width) ** 2 + ((along - secondCenter) / alongSpan) ** 2)) : 0;
      const current = bias + gain * (firstField + secondField);
      BorderNavigation.advanceLif(neuron, current, p, interval * step, (interval + 1) * step, saveSpike);
      interval++;
    }
    return spikes;
  }

  function refreshRat() {
    const [start, end] = maps[block.value];
    plotPath(byId("rat-spatial-path"), rat.xy, rat.spikes, start, end, "rat");
    plotRate(byId("rat-spatial-rate"), ratMap[block.value]);
    byId("rat-spatial-count").textContent = `${ratMap[block.value].counts.reduce((sum, count) => sum + count, 0)} spikes`;
  }

  function refreshRobot() {
    const [start, end] = maps[block.value];
    byId("field-offset-value").value = `${offset.value} cm`;
    byId("field-center-value").value = `${center.value} cm`;
    byId("field-span-value").value = `${span.value} cm`;
    byId("field-secondary-value").value = `${Math.round(100 * secondary.valueAsNumber)}%`;
    byId("field-offset-2-value").value = `${offset2.value} cm`;
    byId("field-center-2-value").value = `${center2.value} cm`;
    byId("along-settings").hidden = !localized.checked;
    byId("secondary-settings").hidden = !secondary.valueAsNumber;
    if (modeName === "matched") {
      poses = ratPoses;
      replayLidar ??= computeLidar(poses);
    } else {
      if (!explore) {
        poses = autonomousRoute();
        explore = { poses, lidar: computeLidar(poses) };
      }
      poses = explore.poses;
    }
    robotSpikes = simulate(modeName === "matched" ? replayLidar : explore.lidar);
    robotMaps = analyze(poses, robotSpikes);
    const robotMap = robotMaps[block.value];
    plotPath(byId("robot-spatial-path"), poses, robotSpikes, start, end, "robot");
    plotRate(byId("robot-spatial-rate"), robotMap);
    byId("robot-spatial-count").textContent = `${robotMap.counts.reduce((sum, count) => sum + count, 0)} spikes`;
    byId("spatial-train-error").value = modeName === "matched" ? spatialRmse(ratMap.train, robotMaps.train) : "—";
    byId("spatial-test-error").value = modeName === "matched" ? spatialRmse(ratMap.test, robotMaps.test) : "—";
    drawCursor();
  }

  function drawCursor() {
    const frame = clock.valueAsNumber;
    const [x, y, yaw] = poses[frame];
    const { hits, distance } = scanPose(poses[frame]);
    byId("spatial-time").value = `${(frame * step / 1000).toFixed(1)} s`;
    byId("spatial-lidar-distance").value = `${distance.toFixed(1)} cm`;
    const beams = hits.filter(hit => hit.valid).map(hit => {
      const forward = hit.sector === 18;
      return `<line x1="${xPx(x)}" y1="${yPx(y)}" x2="${xPx(hit.wx * 25)}" y2="${yPx(hit.wy * 25)}" stroke="${forward ? '#6740a1' : '#198194'}" opacity="${forward ? .95 : .25}" stroke-width="${forward ? 1.2 : .7}"/>`;
    });
    byId("robot-spatial-path").querySelector("[data-spatial-cursor]").innerHTML = beams.join("") +
      `<path d="M5,0 -3,-3 -3,3Z" transform="translate(${xPx(x)} ${yPx(y)}) rotate(${-yaw * 180 / Math.PI})" fill="#0b6371" stroke="white" stroke-width=".6"/>`;
    const [rx, ry] = rat.xy[frame];
    byId("rat-spatial-path").querySelector("[data-spatial-cursor]").innerHTML =
      `<circle cx="${xPx(rx)}" cy="${yPx(ry)}" r="3" fill="#0b6371" stroke="white" stroke-width=".8"/>`;
  }

  function stop() {
    if (animation !== null) cancelAnimationFrame(animation);
    animation = null;
    play.textContent = "Play robot (20×)";
  }

  function tick(now) {
    const i = Math.min(Number(clock.max), startedFrame + Math.floor((now - startedAt) * 20 / step));
    clock.value = i;
    drawCursor();
    if (i < Number(clock.max)) animation = requestAnimationFrame(tick);
    else stop();
  }

  function selectData() {
    stop();
    modeName = mode.value;
    const [start, end] = maps[block.value];
    clock.min = start;
    clock.max = end;
    clock.value = start;
    byId("spatial-mode-note").textContent = modeName === "matched" ?
      "Both paths share the same positions and 20 ms intervals. Robot heading follows the path tangent." :
      "The robot chooses its own exploration targets. The same arena, session length and map settings apply; dwell differs.";
    refreshRat();
    refreshRobot();
  }

  function schedule() {
    if (pending) return;
    pending = true;
    requestAnimationFrame(() => {
      pending = false;
      refreshRobot();
    });
  }

  play.addEventListener("click", () => {
    if (animation !== null) {
      stop();
      return;
    }
    if (clock.value === clock.max) clock.value = clock.min;
    startedFrame = clock.valueAsNumber;
    startedAt = performance.now();
    play.textContent = "Pause replay";
    animation = requestAnimationFrame(tick);
  });
  clock.addEventListener("input", () => { stop(); drawCursor(); });
  const spatialSliders = [offset, center, span, secondary, offset2, center2];
  for (const input of [localized, ...spatialSliders]) input.addEventListener("input", schedule);
  for (const input of [mode, block]) input.addEventListener("change", selectData);
  const exampleButton = byId("spatial-example");
  if (wallBand) exampleButton.textContent = "Load fitted wall band";
  exampleButton.addEventListener("click", () => {
    const example = wallBand ? { bias: .0101, gain: .2603, width: 16, tau: 120, threshold: -50 } :
      { bias: .15, gain: .1761, width: 10, tau: 120, threshold: -50 };
    const values = wallBand ? spatialSliders.map(input => input.defaultValue) : [16, -39, 10, .72, 34, 9];
    for (const [index, value] of values.entries()) spatialSliders[index].value = value;
    localized.checked = !wallBand;
    loadLifExample(example);
    schedule();
  });
  selectData();
  return {
    update: schedule,
    // The book figure uses these same simulated spikes, spatial bins and errors.
    snapshot() {
      return {
        duration: intervals * step / 1000,
        scaleMax,
        rat: { poses: rat.xy, spikes: rat.spikes, rates: ratMap.full.rates },
        robot: { poses, spikes: robotSpikes, rates: robotMaps.full.rates },
        rmse: modeName === "matched" ? [spatialRmse(ratMap.train, robotMaps.train),
          spatialRmse(ratMap.test, robotMaps.test)] : null,
      };
    },
    reset() {
      for (const input of spatialSliders) input.value = input.defaultValue;
      localized.checked = localized.defaultChecked;
      mode.value = "matched";
      block.value = "full";
      selectData();
    },
  };
};
