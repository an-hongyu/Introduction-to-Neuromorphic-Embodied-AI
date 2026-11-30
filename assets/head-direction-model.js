/* Three-ring teaching model for angular path integration. Angles are radians. */
const HeadDirectionModel = (() => {
  const dt = 0.001;
  const tauTrace = 0.100;
  const traceDecay = Math.exp(-dt / tauTrace);
  const referenceSpeed = Math.PI / 3;
  const headings = Array.from({length: 36}, (_, i) => i * Math.PI / 18);
  const cos = headings.map(Math.cos);
  const sin = headings.map(Math.sin);
  const HD = 0;
  const CCW = 1;
  const CW = 2;
  const populations = [HD, CCW, CW];
  const rateLimit = 80;
  const nominalMembraneTau = 0.015;
  const nominalRefractory = 0.002;
  const membraneTaus = [0.012, 0.014, 0.016, 0.018];
  const refractoryTimes = [0.0015, 0.0018333333333333333, 0.002166666666666667, 0.0025];
  const copies = membraneTaus.length;
  const channel = () => new Float64Array(headings.length);
  const neurons = () => new Float64Array(headings.length * copies);

  function moment(rates) {
    let mean = 0, x = 0, y = 0;
    for (let i = 0; i < headings.length; i++) {
      mean += rates[i];
      x += rates[i] * cos[i];
      y += rates[i] * sin[i];
    }
    return {mean: mean / headings.length, x: x / headings.length, y: y / headings.length};
  }

  function createRing(mode) {
    const rates = populations.map(channel);
    const voltage = populations.map(neurons);
    const refractory = populations.map(neurons);
    const shiftGain = mode === 'lif' ? 0.33 : 4 * tauTrace * referenceSpeed;
    let time = 0;

    // The drive is in equivalent tonic Hz. Invert the constant-current LIF
    // interval to express it as V-infinity, with reset/rest 0 and threshold 1.
    function stepSpikes(group, i, drive, onSpike) {
      const vInf = drive >= 0.5
        ? -1 / Math.expm1(-(1 / drive - nominalRefractory) / nominalMembraneTau)
        : 0;
      rates[group][i] *= traceDecay;
      for (let copy = 0; copy < copies; copy++) {
        const index = i * copies + copy;
        const freeTime = Math.max(0, dt - refractory[group][index]);
        refractory[group][index] = Math.max(0, refractory[group][index] - dt);
        const tau = membraneTaus[copy];
        const before = voltage[group][index];
        const after = vInf + (before - vInf) * Math.exp(-freeTime / tau);
        if (after < 1 || vInf <= 1) {
          voltage[group][index] = after;
          continue;
        }
        const crossing = tau * Math.log1p((1 - before) / (vInf - 1));
        const spikeAge = Math.max(0, freeTime - crossing);
        voltage[group][index] = 0;
        refractory[group][index] = refractoryTimes[copy] - spikeAge;
        rates[group][i] += Math.exp(-spikeAge / tauTrace) / (copies * tauTrace);
        if (onSpike) onSpike(time + dt - spikeAge, group, i, copy);
      }
    }

    function step(gyro, cue = null, onSpike) {
      const hd = moment(rates[HD]);
      const ccw = moment(rates[CCW]);
      const cw = moment(rates[CW]);
      // Circular cosine kernels, shifted by +90° (CCW) or -90° (CW).
      // Using their Fourier components avoids constructing dense matrices.
      let x = 4 * hd.x + shiftGain * (cw.y - ccw.y);
      let y = 4 * hd.y + shiftGain * (ccw.x - cw.x);
      if (cue !== null) {
        x += 6 * Math.cos(cue);
        y += 6 * Math.sin(cue);
      }
      const tonic = 8 - 0.8 * hd.mean;
      const ccwDrive = Math.max(0, gyro) / referenceSpeed;
      const cwDrive = Math.max(0, -gyro) / referenceSpeed;
      for (let i = 0; i < headings.length; i++) {
        // All three drives use the previous step's activity.
        const drives = [tonic + x * cos[i] + y * sin[i],
          ccwDrive * rates[HD][i], cwDrive * rates[HD][i]];
        for (const group of populations) {
          const drive = Math.max(0, Math.min(rateLimit, drives[group]));
          if (mode === 'lif') {
            stepSpikes(group, i, drive, onSpike);
          } else {
            rates[group][i] = traceDecay * rates[group][i] + (1 - traceDecay) * drive;
          }
        }
      }
      time += dt;
    }

    function reset() {
      for (const group of populations) {
        rates[group].fill(0);
        refractory[group].fill(0);
        voltage[group].forEach((_, i, values) => { values[i] = (i % copies) / copies; });
      }
      // Both trials start facing a sighted east cue, then can run in darkness.
      rates[HD].set(cos.map(value => 30 * Math.max(0, value)));
      for (let i = 0; i < 750; i++) step(0, 0);
      time = 0;
    }

    function decode() {
      const hd = moment(rates[HD]);
      return Math.atan2(hd.y, hd.x);
    }

    reset();
    return {rates, step, reset, decode, get time() { return time; }};
  }

  return {dt, headings, createRing};
})();

if (typeof module !== 'undefined' && module.exports) module.exports = HeadDirectionModel;
