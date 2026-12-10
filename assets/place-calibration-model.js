"use strict";

const PlaceCalibration = (() => {
  const SIZE = PlaceCalibrationData.size;
  const DT = PlaceCalibrationData.dt;
  const SIDE = 12;
  const BIN = SIZE / SIDE;
  const MIN_DWELL = 1;
  const BIAS = 0.140;
  const parameters = {
    rest: -65, threshold: -50, resistance: 100, tau: 50, refractory: 2,
    timeToSpike: (drive, gap, tau) => drive <= gap ? Infinity : -tau * Math.log1p(-gap / drive),
  };
  const KERNEL = Array.from({length: 7}, (_, i) => Math.exp(-0.5 * ((i - 3) / 0.85) ** 2));
  const KERNEL_SUM = KERNEL.reduce((a, b) => a + b, 0);
  const clamp = BorderCellModel.clamp;
  const cmPerUnit = SIZE / (2 * BorderCellModel.R);

  function localize(x, y) {
    // Simulate two arena-aligned LiDAR rays in the known square. Each measured
    // range is an offset from the corresponding wall at coordinate zero.
    const scaledX = clamp(x, 0.0001, SIZE - 0.0001) / cmPerUnit - BorderCellModel.R;
    const scaledY = clamp(y, 0.0001, SIZE - 0.0001) / cmPerUnit - BorderCellModel.R;
    return [
      BorderCellModel.rayDistance("square", scaledX, scaledY, Math.PI) * cmPerUnit,
      BorderCellModel.rayDistance("square", scaledX, scaledY, -Math.PI / 2) * cmPerUnit,
    ];
  }

  function localizeTrack(track) {
    const estimated = { x: new Float32Array(track.x.length), y: new Float32Array(track.x.length) };
    for (let i = 0; i < track.x.length; i++) {
      const x = track.x[i], y = track.y[i];
      const location = Number.isFinite(x) ? localize(x, y) : [NaN, NaN];
      estimated.x[i] = location[0];
      estimated.y[i] = location[1];
    }
    return estimated;
  }

  function drive(x, y, field) {
    const r2 = (x - field.x) ** 2 + (y - field.y) ** 2;
    return Math.exp(-0.5 * r2 / field.width ** 2);
  }

  function current(x, y, field) {
    return BIAS + field.gain / 1000 * drive(x, y, field);
  }

  function getNeuron(time = 0) {
    return BorderNavigation.newNeuron(parameters.rest, time);
  }

  function tickLif(neuron, x, y, field, start, spikes) {
    const end = start + DT;
    BorderNavigation.advanceLif(neuron, current(x, y, field), parameters, start, end,
      time => spikes.push(Math.min(time, end - 0.00001)));
  }

  function simulate(track, field) {
    const voltage = new Float32Array(track.x.length).fill(NaN);
    const spikes = [];
    let neuron = null;
    for (let i = 0; i < track.x.length; i++) {
      if (!Number.isFinite(track.x[i])) {
        neuron = null;
        continue;
      }
      neuron ??= getNeuron(i * DT);
      tickLif(neuron, track.x[i], track.y[i], field, i * DT, spikes);
      voltage[i] = neuron.voltage;
    }
    return { voltage, spikes };
  }

  function bin(x, y) {
    return Math.min(SIDE - 1, Math.floor(y / BIN)) * SIDE + Math.min(SIDE - 1, Math.floor(x / BIN));
  }

  function blur(grid) {
    const horizontal = new Float64Array(grid.length);
    const smooth = new Float64Array(grid.length);
    for (let y = 0; y < SIDE; y++) {
      for (let x = 0; x < SIDE; x++) {
        for (let k = -3; k <= 3; k++) {
          if (x + k >= 0 && x + k < SIDE) horizontal[y * SIDE + x] += grid[y * SIDE + x + k] * KERNEL[k + 3] / KERNEL_SUM;
        }
      }
    }
    for (let y = 0; y < SIDE; y++) {
      for (let x = 0; x < SIDE; x++) {
        for (let k = -3; k <= 3; k++) {
          if (y + k >= 0 && y + k < SIDE) smooth[y * SIDE + x] += horizontal[(y + k) * SIDE + x] * KERNEL[k + 3] / KERNEL_SUM;
        }
      }
    }
    return smooth;
  }

  function makeMap(track, spikes, length = track.x.length) {
    const dwell = new Float64Array(SIDE ** 2);
    const counts = new Uint32Array(SIDE ** 2);
    for (let i = 0; i < length; i++) {
      if (Number.isFinite(track.x[i])) dwell[bin(track.x[i], track.y[i])] += DT / 1000;
    }
    for (const spike of spikes) {
      const f = Math.floor(spike / DT);
      if (f >= length) break;
      if (Number.isFinite(track.x[f])) counts[bin(track.x[f], track.y[f])]++;
    }
    const support = blur(dwell);
    const estimate = blur(counts);
    const rates = Float64Array.from(dwell, (t, i) => t + 1e-8 >= MIN_DWELL ? estimate[i] / support[i] : NaN);
    let peakIndex = -1;
    for (let i = 0; i < rates.length; i++) {
      if (Number.isFinite(rates[i]) && (peakIndex < 0 || rates[i] > rates[peakIndex])) peakIndex = i;
    }
    const peak = peakIndex < 0 || rates[peakIndex] <= 0 ? null : {
      x: (peakIndex % SIDE + 0.5) * BIN,
      y: (Math.floor(peakIndex / SIDE) + 0.5) * BIN,
      rate: rates[peakIndex],
    };
    return { dwell, counts, rates, peak };
  }

  function compare(rat, bot) {
    let squared = 0, weight = 0;
    for (let i = 0; i < rat.rates.length; i++) {
      if (!Number.isFinite(rat.rates[i]) || !Number.isFinite(bot.rates[i])) continue;
      squared += rat.dwell[i] * (rat.rates[i] - bot.rates[i]) ** 2;
      weight += rat.dwell[i];
    }
    return {
      rmse: weight ? Math.sqrt(squared / weight) : NaN,
      peakError: rat.peak && bot.peak ? Math.hypot(rat.peak.x - bot.peak.x, rat.peak.y - bot.peak.y) : NaN,
    };
  }

  function steadyRate(x, y, field) {
    const voltage = parameters.resistance * current(x, y, field);
    const delay = parameters.timeToSpike(voltage, parameters.threshold - parameters.rest, parameters.tau);
    return 1000 / (delay + parameters.refractory);
  }

  function fit(map) {
    let bestError = Infinity;
    let best;
    // Fit expected LIF firing on Arena 1 bins, then simulate timed spikes on the tracks.
    const support = [];
    for (let i = 0; i < map.dwell.length; i++) {
      const sec = map.dwell[i];
      if (sec >= MIN_DWELL) support.push({
        time: sec, rate: map.counts[i] / sec,
        x: (i % SIDE + 0.5) * BIN, y: (Math.floor(i / SIDE) + 0.5) * BIN,
      });
    }
    for (let dx = -10; dx <= 10; dx += 5) {
      for (let dy = -10; dy <= 10; dy += 5) {
        const x = clamp(map.peak.x + dx, 0, SIZE);
        const y = clamp(map.peak.y + dy, 0, SIZE);
        for (let width = 8; width <= 35; width += 3) {
          for (let gain = 18; gain <= 96; gain += 3) {
            const field = { x, y, width, gain };
            let error = 0;
            for (const sample of support) error += sample.time * (steadyRate(sample.x, sample.y, field) - sample.rate) ** 2;
            if (error < bestError) {
              bestError = error;
              best = field;
            }
          }
        }
      }
    }
    return best;
  }

  return { SIZE, DT, SIDE, BIN, localize, localizeTrack, current, getNeuron, tickLif, simulate, makeMap, compare, fit };
})();
