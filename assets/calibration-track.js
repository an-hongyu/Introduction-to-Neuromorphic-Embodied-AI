"use strict";

const CalibrationTrack = (() => {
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

  return { decode };
})();
