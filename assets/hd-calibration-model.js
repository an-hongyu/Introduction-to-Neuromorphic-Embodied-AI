"use strict";

const HdCalibration = (() => {
  const SIZE = HdCalibrationData.size;
  const DT = HdCalibrationData.dt;
  const BINS = 36;
  const DEG = Math.PI / 180;
  const MIN_DWELL = 1;
  const BIAS = 0.145;
  const p = {
    rest: -65, threshold: -50, resistance: 100, tau: 30, refractory: 2,
    timeToSpike: (drive, gap, tau) => drive <= gap ? Infinity : -tau * Math.log1p(-gap / drive),
  };
  const kernel = Array.from({length: 7}, (_, k) => Math.exp(-0.5 * (k - 3) ** 2));
  const mass = kernel.reduce((a, b) => a + b, 0);
  const wrap = angle => (angle % 360 + 360) % 360;
  const error = (a, b) => ((a - b + 540) % 360) - 180;
  const angleOf = bin => (bin + 0.5) * 360 / BINS;
  const binOf = theta => Math.floor(wrap(theta) * BINS / 360);

  function decode(trial) {
    const track = CalibrationTrack.decode(trial, HdCalibrationData.scale);
    const bytes = atob(trial.theta);
    if (bytes.length !== trial.frames * 2) throw Error("Incomplete heading series");
    const theta = Float32Array.from(track.x, (_, i) => {
      const code = bytes.charCodeAt(i * 2) + bytes.charCodeAt(i * 2 + 1) * 256;
      return code === 65535 ? NaN : code / 100;
    });
    return { ...track, theta };
  }

  function current(yaw, field) {
    const offset = error(yaw, field.angle);
    return BIAS + field.gain / 1000 * Math.exp(-0.5 * (offset / field.width) ** 2);
  }

  function steadyRate(yaw, field) {
    const drive = p.resistance * current(yaw, field);
    const ms = p.timeToSpike(drive, p.threshold - p.rest, p.tau);
    return 1000 / (ms + p.refractory);
  }

  function simulate(theta, field) {
    const spikes = [];
    const voltage = new Float32Array(theta.length).fill(NaN);
    let neuron = null;
    for (let i = 0; i < theta.length; i++) {
      const heading = theta[i];
      const start = i * DT;
      if (!Number.isFinite(heading)) {
        neuron = null;
        continue;
      }
      neuron ??= BorderNavigation.newNeuron(p.rest, start);
      BorderNavigation.advanceLif(neuron, current(heading, field), p, start, start + DT,
        t => spikes.push(Math.min(t, start + DT - 0.00001)));
      voltage[i] = neuron.voltage;
    }
    return { spikes, voltage };
  }

  function smooth(values) {
    return Float64Array.from(values, (_, i) => kernel.reduce((a, weight, k) =>
      a + values[(i + k - 3 + BINS) % BINS] * weight / mass, 0));
  }

  function tuning(theta, spikes, length = theta.length) {
    const dwell = new Float64Array(BINS);
    const counts = new Uint32Array(BINS);
    for (let f = 0; f < length; f++) {
      if (Number.isFinite(theta[f])) dwell[binOf(theta[f])] += DT / 1000;
    }
    for (const t of spikes) {
      const f = Math.floor(t / DT);
      if (f >= length) break;
      if (Number.isFinite(theta[f])) counts[binOf(theta[f])]++;
    }
    const time = smooth(dwell), events = smooth(counts);
    const rates = Float64Array.from(dwell, (t, i) => t + 1e-8 >= MIN_DWELL ? events[i] / time[i] : NaN);
    let x = 0, y = 0, mass = 0, peak = 0;
    for (let i = 0; i < rates.length; i++) {
      if (!Number.isFinite(rates[i])) continue;
      x += rates[i] * Math.cos(angleOf(i) * DEG);
      y += rates[i] * Math.sin(angleOf(i) * DEG);
      mass += rates[i];
      peak = Math.max(peak, rates[i]);
    }
    const resultant = Math.hypot(x, y);
    return {dwell, counts, rates, peak: mass ? peak : NaN,
      preferred: resultant > 1e-9 ? wrap(Math.atan2(y, x) / DEG) : NaN,
      concentration: mass ? resultant / mass : NaN};
  }

  function compare(rat, model) {
    let squared = 0, seconds = 0;
    for (let i = 0; i < rat.rates.length; i++) {
      if (!Number.isFinite(rat.rates[i]) || !Number.isFinite(model.rates[i])) continue;
      squared += rat.dwell[i] * (rat.rates[i] - model.rates[i]) ** 2;
      seconds += rat.dwell[i];
    }
    return { rmse: seconds ? Math.sqrt(squared / seconds) : NaN,
      angleError: Math.abs(error(rat.preferred, model.preferred)) };
  }

  function fit(rat) {
    let best, score = Infinity;
    // Search steady-state LIF rates against only the first block's raw counts and dwell.
    for (let angle = 0; angle < 360; angle += 3) {
      for (let width = 12; width <= 87; width += 3) {
        for (let gain = 6; gain <= 90; gain += 2) {
          const field = { angle, width, gain };
          let squared = 0;
          for (let i = 0; i < rat.dwell.length; i++) {
            const time = rat.dwell[i];
            if (time < MIN_DWELL) continue;
            squared += time * (steadyRate(angleOf(i), field) - rat.counts[i] / time) ** 2;
          }
          if (squared < score) {
            score = squared;
            best = field;
          }
        }
      }
    }
    return best;
  }

  return { SIZE, DT, BINS, DEG, angleOf, wrap, error, decode, current, simulate, tuning, compare, fit };
})();
