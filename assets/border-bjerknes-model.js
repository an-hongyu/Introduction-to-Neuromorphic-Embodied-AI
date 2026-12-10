"use strict";

const BjerknesModel = (() => {
  const SIZE = 70;
  const BIN = 5;
  const SIDE = SIZE / BIN;
  const DT = 20;
  const MIN_DWELL = 1;
  const WALL = { left: 34, right: 35, top: 36 };
  const RAYS = 36;
  const EAST_APERTURE = Math.cos(Math.PI / 4);
  const NO_RETURN = Infinity;
  const CLOSE_BAND = 10;
  const defaults = { width: 6, gain: 0.038, tau: 240 };
  const lif = {
    rest: -65, threshold: -50, resistance: 100, refractory: 2,
    timeToSpike: (drive, gap, tau) => drive <= gap ? Infinity : -tau * Math.log1p(-gap / drive),
  };

  function decode(trial, scale) {
    const x = new Float32Array(trial.frames).fill(NaN);
    const y = x.slice();
    const heading = x.slice();
    const binary = atob(trial.track);
    let cursor = 0;
    function next() {
      let value = 0;
      for (let factor = 1; cursor < binary.length; factor *= 128) {
        const byte = binary.charCodeAt(cursor++);
        value += (byte & 127) * factor;
        if (byte < 128) return value;
      }
      throw new Error("Incomplete position data");
    }
    const delta = value => value % 2 ? -(value + 1) / 2 : value / 2;
    let px = 0, py = 0;
    for (let frame = 0; frame < trial.frames; frame++) {
      const code = next();
      if (!code) continue;
      px += delta(code - 1);
      py += delta(next());
      x[frame] = px / scale;
      y[frame] = py / scale;
    }
    if (cursor !== binary.length) throw new Error("Unexpected position data");
    let direction = 0;
    for (let f = 0; f < x.length; f++) {
      if (!Number.isFinite(x[f])) {
        direction = 0;
        continue;
      }
      const before = Math.max(0, f - 2), after = Math.min(x.length - 1, f + 2);
      const dx = x[after] - x[before], dy = y[after] - y[before];
      if (Math.hypot(dx, dy) > 0.08) direction = Math.atan2(dy, dx);
      heading[f] = direction;
    }
    const spikes = trial.spikeUs.map(time => time / 1000);
    return { x, y, heading, spikes };
  }

  function cast(x, y, dx, dy, barrier, surfaces) {
    const tx = dx > 0 ? (SIZE - x) / dx : dx < 0 ? -x / dx : Infinity;
    const ty = dy > 0 ? (SIZE - y) / dy : dy < 0 ? -y / dy : Infinity;
    let range = Math.min(tx, ty);
    let normal = tx <= ty && dx >= EAST_APERTURE ? range * dx : NO_RETURN;
    if (barrier) {
      if (dx !== 0) {
        const face = dx > 0 ? WALL.left : WALL.right;
        const t = (face - x) / dx;
        const hitY = y + t * dy;
        if (t >= 0 && t < range && hitY >= 0 && hitY <= WALL.top) {
          range = t;
          normal = dx >= EAST_APERTURE && surfaces === "aligned" ? t * dx : NO_RETURN;
        }
      }
      if (dy < 0) {
        const t = (WALL.top - y) / dy;
        const hitX = x + t * dx;
        if (t >= 0 && t < range && hitX >= WALL.left && hitX <= WALL.right) {
          range = t;
          normal = NO_RETURN;
        }
      }
    }
    return { x: x + range * dx, y: y + range * dy, normal };
  }

  function scan(x, y, heading, barrier, surfaces, collect) {
    let distance = NO_RETURN;
    for (let i = 0; i < RAYS; i++) {
      const angle = heading + i * Math.PI * 2 / RAYS;
      const ray = cast(x, y, Math.cos(angle), Math.sin(angle), barrier, surfaces);
      distance = Math.min(distance, ray.normal);
      collect?.(ray);
    }
    return distance;
  }

  function cell(x, y) {
    return Math.max(0, Math.min(SIDE - 1, Math.floor(y / BIN))) * SIDE
      + Math.max(0, Math.min(SIDE - 1, Math.floor(x / BIN)));
  }

  function tally(track, barrier) {
    const { x, y } = track;
    const dwell = new Float64Array(SIDE ** 2);
    const regions = new Int8Array(x.length).fill(-1);
    const boxes = new Int16Array(x.length).fill(-1);
    const regionDwell = [0, 0, 0];
    for (let f = 0; f < x.length; f++) {
      if (!Number.isFinite(x[f])) continue;
      const box = cell(x[f], y[f]);
      dwell[box] += DT / 1000;
      boxes[f] = box;
      // South-attached barrier, with equally wide strips on its two sides.
      const strip = y[f] <= WALL.top && barrier;
      const region = x[f] >= SIZE - CLOSE_BAND ? 0 :
        strip && x[f] >= WALL.left - CLOSE_BAND && x[f] < WALL.left ? 1 :
        strip && x[f] > WALL.right && x[f] <= WALL.right + CLOSE_BAND ? 2 : -1;
      regions[f] = region;
      if (region >= 0) regionDwell[region] += DT / 1000;
    }
    return { dwell, boxes, regions, regionDwell };
  }

  function accumulate(spikes, occupancy) {
    const counts = new Uint32Array(SIDE ** 2);
    const regionCounts = [0, 0, 0];
    for (const spike of spikes) {
      const f = Math.floor(spike / DT);
      const box = occupancy.boxes[f];
      if (box == null || box < 0) continue;
      counts[box]++;
      const region = occupancy.regions[f];
      if (region >= 0) regionCounts[region]++;
    }
    return {
      rates: Float64Array.from(counts, (count, i) =>
        occupancy.dwell[i] + 1e-8 >= MIN_DWELL ? count / occupancy.dwell[i] : NaN),
      regionalRates: regionCounts.map((count, i) =>
        occupancy.regionDwell[i] >= MIN_DWELL ? count / occupancy.regionDwell[i] : NaN),
    };
  }

  function senseTrack(track, barrier, surfaces) {
    return Float32Array.from(track.x, (x, f) => Number.isFinite(x)
      ? scan(x, track.y[f], track.heading[f], barrier, surfaces) : NaN);
  }

  function currentFor(distance, p) {
    return 0.145 + p.gain * Math.exp(-0.5 * (distance / p.width) ** 2);
  }

  function simulate(distances, settings, keepVoltage = false) {
    const p = { ...lif, tau: settings.tau };
    const spikes = [];
    const voltage = keepVoltage ? new Float32Array(distances.length).fill(NaN) : null;
    let neuron = null;
    for (let f = 0; f < distances.length; f++) {
      const d = distances[f];
      if (Number.isNaN(d)) {
        neuron = null;
        continue;
      }
      const start = f * DT;
      neuron ??= BorderNavigation.newNeuron(p.rest, start);
      BorderNavigation.advanceLif(neuron, currentFor(d, settings), p, start, start + DT,
        t => spikes.push(Math.min(t, start + DT - 0.00001)));
      if (voltage) voltage[f] = neuron.voltage;
    }
    return { spikes, voltage };
  }

  function rmse(recorded, predicted, dwell) {
    let squared = 0, weight = 0;
    for (let i = 0; i < dwell.length; i++) {
      if (!Number.isFinite(recorded[i]) || !Number.isFinite(predicted[i])) continue;
      squared += dwell[i] * (recorded[i] - predicted[i]) ** 2;
      weight += dwell[i];
    }
    return weight > 0 ? Math.sqrt(squared / weight) : NaN;
  }

  function fit(distances, occupancy, recorded) {
    let best = { error: Infinity, settings: defaults };
    for (const width of [2, 3, 4, 5, 6, 8, 10, 12, 16]) {
      for (const gain of [0.008, 0.012, 0.018, 0.026, 0.038, 0.055, 0.08]) {
        const settings = { width, gain, tau: defaults.tau };
        const prediction = simulate(distances, settings);
        const error = rmse(recorded, accumulate(prediction.spikes, occupancy).rates, occupancy.dwell);
        if (error < best.error) best = { error, settings };
      }
    }
    return best;
  }

  function route(start, destination, barrier) {
    if (!barrier) return [destination];
    const west = { x: WALL.left - 2, y: WALL.top + 3 };
    const east = { x: WALL.right + 2, y: WALL.top + 3 };
    if (start.y > WALL.top + 2 && destination.y > WALL.top + 2) return [destination];
    if (start.x < west.x && destination.x < west.x) return [destination];
    if (start.x > east.x && destination.x > east.x) return [destination];
    const entry = start.x <= WALL.left ? west : east;
    const exit = destination.x <= WALL.left ? west : east;
    return [entry, exit, destination];
  }

  return {
    SIZE, BIN, SIDE, DT, WALL, CLOSE_BAND, defaults, lif,
    decode, scan, tally, accumulate, senseTrack, currentFor, simulate, rmse, fit, route,
  };
})();
