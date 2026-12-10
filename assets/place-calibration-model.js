"use strict";

const PlaceCalibration = (() => {
  const BIAS = 0.140;
  function drive(x, y, field) {
    const r2 = (x - field.x) ** 2 + (y - field.y) ** 2;
    return Math.exp(-0.5 * r2 / field.width ** 2);
  }

  function current(x, y, field) {
    return BIAS + field.gain / 1000 * drive(x, y, field);
  }

  const core = createSpatialCalibration({
    size: PlaceCalibrationData.size, dt: PlaceCalibrationData.dt, side: 12,
    minDwell: 1, sigma: 0.85, tau: 50, current,
  });
  const { SIZE, SIDE, BIN, steadyRate } = core;
  const MIN_DWELL = 1;
  const clamp = BorderCellModel.clamp;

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

  return { ...core, fit };
})();
