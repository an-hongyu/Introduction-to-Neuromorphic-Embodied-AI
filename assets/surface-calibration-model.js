/* Lab 11: remembered surface calibration for a forward-speed rate code.
 * Copyright (c) 2026 Hongyu An. Code distributed under the repository MIT license.
 * Engineering teaching model, not a learned visual classifier or a biological claim.
 * The estimator has NO access to world position, true gain, or surface identifiers.
 * Sensor errors are per-sample SDs, not continuous-time diffusion densities.
 */
(function (root) {
  'use strict';

  const DEFAULTS = Object.freeze({
    seed: 7, dt: 0.05, corridorLength: 12, corridorWidth: 2,
    startX: 1, endX: 11, carpetStart: 4, carpetEnd: 7,
    floorGain: 1, carpetGain: 0.70, wheelSpeed: 0.60,
    odoSigma: 0.025, slipSigma: 0.02, lidarSigma: 0.04, lidarHz: 4,
    initialGainSD: 0.20, fixtureSigma: 0, recallRange: false,
    cameraFootprint: 0.20, contextThreshold: 0.80, stableFrames: 3,
    unknownGainSD: 0.40, maxDuration: 60
  });
  const CONTEXTS = ['floor', 'carpet'];
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const finite = (v, fallback) => Number.isFinite(Number(v)) ? Number(v) : fallback;
  const copyMatrix = p => p.map(row => row.slice());
  const zero3 = () => [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
  const eye3 = () => [[1, 0, 0], [0, 1, 0], [0, 0, 1]];
  function mul(a, b) {
    const c = zero3();
    for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++)
      for (let k = 0; k < 3; k++) c[i][j] += a[i][k] * b[k][j];
    return c;
  }
  const transpose = a => a[0].map((_, i) => a.map(row => row[i]));
  function symmetrize(p) {
    for (let i = 0; i < 3; i++) {
      p[i][i] = Math.max(0, p[i][i]);
      for (let j = i + 1; j < 3; j++) p[i][j] = p[j][i] = (p[i][j] + p[j][i]) / 2;
    }
    return p;
  }
  function configuration(input) {
    const c = Object.assign({}, DEFAULTS, input || {});
    if (input && input.recallRange === undefined && input.recallReference !== undefined)
      c.recallRange = input.recallReference;
    for (const key of Object.keys(DEFAULTS)) if (typeof DEFAULTS[key] === 'number')
      c[key] = finite(c[key], DEFAULTS[key]);
    c.seed = c.seed >>> 0;
    c.dt = clamp(c.dt, 0.005, 0.1);
    c.floorGain = clamp(c.floorGain, 0.2, 1.5);
    c.carpetGain = clamp(c.carpetGain, 0.2, 1.5);
    c.wheelSpeed = clamp(c.wheelSpeed, 0.1, 1);
    for (const key of ['odoSigma', 'slipSigma', 'lidarSigma', 'fixtureSigma']) c[key] = Math.max(0, c[key]);
    c.initialGainSD = clamp(c.initialGainSD, 0.001, 1);
    c.lidarHz = clamp(c.lidarHz, 0.1, 1 / c.dt);
    c.cameraFootprint = clamp(c.cameraFootprint, 0.02, 1);
    c.stableFrames = Math.max(1, Math.round(c.stableFrames));
    c.recallRange = Boolean(c.recallRange);
    c.maxDuration = clamp(c.maxDuration, 5, 180);
    if (!(0 < c.startX && c.startX < c.carpetStart && c.carpetStart < c.carpetEnd &&
        c.carpetEnd < c.endX && c.endX < c.corridorLength)) throw new Error('Invalid corridor geometry.');
    return c;
  }

  // Independent deterministic random streams: switches never consume another sensor's draws.
  function randomStream(seed, channel) {
    let h = (seed ^ 0x9e3779b9) >>> 0;
    for (let i = 0; i < channel.length; i++) h = Math.imul(h ^ channel.charCodeAt(i), 16777619) >>> 0;
    let spare = null;
    function uniform() {
      h += 0x6D2B79F5;
      let z = h;
      z = Math.imul(z ^ z >>> 15, z | 1);
      z ^= z + Math.imul(z ^ z >>> 7, z | 61);
      return ((z ^ z >>> 14) >>> 0) / 4294967296;
    }
    return { uniform, normal() {
      if (spare !== null) { const z = spare; spare = null; return z; }
      const r = Math.sqrt(-2 * Math.log(Math.max(1e-15, uniform()))), a = 2 * Math.PI * uniform();
      spare = r * Math.sin(a);
      return r * Math.cos(a);
    } };
  }

  function validateTexture(texture, label) {
    if (!texture || !texture.data || !(texture.width > 0 && texture.height > 0))
      throw new Error('Photographic RGB texture required for ' + label + '.');
    const channels = texture.channels || (texture.data.length === texture.width * texture.height * 4 ? 4 : 3);
    if (![3, 4].includes(channels) || texture.data.length !== texture.width * texture.height * channels)
      throw new Error('Invalid texture dimensions for ' + label + '.');
    return { width: texture.width, height: texture.height, channels, data: texture.data };
  }

  /* Sensor-generation ONLY. x determines what is visible in a downward-looking
   * contact-centred camera. No surface label is returned. The consumer gets RGB.
   * The footprint spans the two surfaces at a boundary instead of secretly using
   * the contact point's true class. The photographed carpet is a tiled color map;
   * floor texture is explicitly synthetic in the supplied provenance.
   */
  function createPhotoSensor(textures, options) {
    const floor = validateTexture(textures && textures.floor, 'floor');
    const carpet = validateTexture(textures && textures.carpet, 'carpet');
    const o = options || {}, size = o.size || 8, tileMetres = o.tileMetres || 0.40;
    return function sampleAppearance(world) {
      const footprint = world.footprintLength || DEFAULTS.cameraFootprint;
      const data = new Array(size * size * 3);
      for (let py = 0; py < size; py++) for (let px = 0; px < size; px++) {
        const wx = world.x + ((px + 0.5) / size - 0.5) * footprint;
        const wy = ((py + 0.5) / size - 0.5) * footprint;
        const texture = wx >= world.carpetStart && wx < world.carpetEnd ? carpet : floor;
        const ix = ((Math.floor(wx / tileMetres * texture.width) % texture.width) + texture.width) % texture.width;
        const iy = ((Math.floor(wy / tileMetres * texture.height) % texture.height) + texture.height) % texture.height;
        const from = (iy * texture.width + ix) * texture.channels, to = (py * size + px) * 3;
        for (let k = 0; k < 3; k++) data[to + k] = texture.data[from + k];
      }
      return { width: size, height: size, channels: 3, data };
    };
  }

  // Hand-specified color AND texture descriptors; neither learned nor oracle labels.
  function extractAppearance(frame) {
    const f = validateTexture(frame, 'camera frame'), n = f.width * f.height;
    let r = 0, g = 0, b = 0, red = 0, lumSum = 0, lumSq = 0, edge = 0, edgeN = 0;
    const lum = new Array(n);
    for (let i = 0; i < n; i++) {
      const R = f.data[i * f.channels] / 255, G = f.data[i * f.channels + 1] / 255, B = f.data[i * f.channels + 2] / 255;
      r += R; g += G; b += B;
      red += +(R > 1.28 * G && R > 1.35 * B && R - G > 0.10);
      const l = 0.2126 * R + 0.7152 * G + 0.0722 * B;
      lum[i] = l; lumSum += l; lumSq += l * l;
    }
    for (let y = 0; y < f.height; y++) for (let x = 0; x < f.width; x++) {
      const i = y * f.width + x;
      if (x) { edge += Math.abs(lum[i] - lum[i - 1]); edgeN++; }
      if (y) { edge += Math.abs(lum[i] - lum[i - f.width]); edgeN++; }
    }
    r /= n; g /= n; b /= n;
    const redFraction = red / n, redExcess = r - (g + b) / 2;
    const luminanceStd = Math.sqrt(Math.max(0, lumSq / n - (lumSum / n) ** 2));
    const textureEdge = edge / Math.max(1, edgeN), saturation = Math.max(r, g, b) - Math.min(r, g, b);
    let context = 'unknown', confidence = 0;
    if (redFraction >= 0.875 && redExcess > 0.15 && textureEdge > 0.0003) {
      context = 'carpet'; confidence = redFraction;
    } else if (redFraction <= 0.125 && saturation < 0.10 && lumSum / n > 0.08 && lumSum / n < 0.97) {
      context = 'floor'; confidence = 1 - redFraction;
    }
    return { context, confidence, features: { meanRGB: [r, g, b], redFraction, redExcess, luminanceStd, textureEdge, saturation } };
  }

  // Twelve nonnegative speed-rate units: r[Hz] = baseline + slope*max(0,v[m/s]).
  // All slopes are positive, in the same elementary form as Lab 10. The code
  // represents forward speed, not signed velocity. It does not denoise the input.
  const SPEED_CELLS = Object.freeze(Array.from({ length: 12 }, (_, i) => {
    return Object.freeze({ slope: 22 + 4 * i, intercept: 2 + 0.25 * i });
  }));
  function encodeSpeed(speed) {
    if (!Number.isFinite(speed)) throw new Error('Speed must be finite, in m/s.');
    return SPEED_CELLS.map(cell => cell.intercept + cell.slope * Math.max(0, speed));
  }
  function decodeSpeed(rates) {
    if (!rates || rates.length !== SPEED_CELLS.length || rates.some(r => !Number.isFinite(r) || r < 0))
      throw new Error('Twelve nonnegative rates in Hz are required.');
    let numerator = 0, denominator = 0;
    for (let i = 0; i < rates.length; i++) {
      const c = SPEED_CELLS[i];
      numerator += c.slope * (rates[i] - c.intercept);
      denominator += c.slope * c.slope;
    }
    return denominator ? Math.max(0, numerator / denominator) : 0;
  }

  function freshMemory(c) {
    return { gains: [1, 1], covariance: [[c.initialGainSD ** 2, 0], [0, c.initialGainSD ** 2]] };
  }
  function checkedMemory(memory, c) {
    const m = memory || freshMemory(c);
    if (!Array.isArray(m.gains) || m.gains.length !== 2 || m.gains.some(g => !Number.isFinite(g) || g <= 0 || g > 3))
      throw new Error('Memory requires two positive finite gains.');
    const p = m.covariance;
    if (!p || p.length !== 2 || p.some(row => !row || row.length !== 2 || row.some(x => !Number.isFinite(x))))
      throw new Error('Memory requires a 2 by 2 gain covariance.');
    if (p[0][0] < 0 || p[1][1] < 0 || Math.abs(p[0][1] - p[1][0]) > 1e-8 ||
        p[0][0] * p[1][1] - p[0][1] * p[1][0] < -1e-10) throw new Error('Memory covariance must be symmetric positive semidefinite.');
    return { gains: m.gains.slice(), covariance: copyMatrix(p) };
  }

  function createEstimator(input, initialMemory) {
    const c = configuration(input), R = c.lidarSigma ** 2;
    let state, P, speedDistance, lastContext, stable, pureSpan, unknownDistance;
    function resetPose(memory) {
      const m = checkedMemory(memory || (state ? exportMemory() : null), c);
      state = [0, m.gains[0], m.gains[1]];
      P = [[c.fixtureSigma ** 2, 0, 0], [0, m.covariance[0][0], m.covariance[0][1]], [0, m.covariance[1][0], m.covariance[1][1]]];
      speedDistance = 0; lastContext = 'unknown'; stable = 0; pureSpan = false; unknownDistance = 0;
      return snapshot();
    }
    function exportMemory() {
      return { gains: state.slice(1), covariance: [[P[1][1], P[1][2]], [P[2][1], P[2][2]]] };
    }
    function snapshot(extra) {
      return Object.assign({ distance: state[0], gains: state.slice(1),
        gainSD: [Math.sqrt(P[1][1]), Math.sqrt(P[2][2])], positionSD: Math.sqrt(P[0][0]),
        covariance: copyMatrix(P), speedDistance, context: lastContext, stableFrames: stable,
        calibrationSpanPure: pureSpan }, extra || {});
    }
    function joseph(K, residual) {
      for (let i = 0; i < 3; i++) state[i] += K[i] * residual;
      const a = eye3();
      for (let i = 0; i < 3; i++) a[i][0] -= K[i];
      const next = mul(mul(a, P), transpose(a));
      for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) next[i][j] += K[i] * R * K[j];
      P = symmetrize(next);
    }
    function step(packet) {
      // Deliberately enumerate allowed sensor fields. Extra truth properties ignored.
      const dt = Number(packet.dt), u = Number(packet.u), appearance = packet.appearance || {};
      if (!(dt > 0) || !Number.isFinite(dt) || !Number.isFinite(u)) throw new Error('Packet requires positive finite dt and finite measured encoder velocity.');
      const confidence = Number(appearance.confidence);
      const context = CONTEXTS.includes(appearance.context) && confidence >= c.contextThreshold ? appearance.context : 'unknown';
      if (context === 'unknown' || context !== lastContext) { pureSpan = false; stable = context === 'unknown' ? 0 : 1; }
      else stable++;
      lastContext = context;
      const gainIndex = context === 'floor' ? 1 : context === 'carpet' ? 2 : -1;
      const predictiveGain = gainIndex < 0 ? 1 : state[gainIndex];
      const predictiveSpeed = predictiveGain * u;
      const rates = encodeSpeed(predictiveSpeed), decodedSpeed = decodeSpeed(rates);
      speedDistance += decodedSpeed * dt; // Never corrected by LiDAR, anchors, or posterior pose.
      state[0] += predictiveSpeed * dt;
      const F = eye3();
      if (gainIndex > 0) F[0][gainIndex] = u * dt;
      P = mul(mul(F, P), transpose(F));
      P[0][0] += (predictiveGain ** 2 * c.odoSigma ** 2 + c.slipSigma ** 2) * dt ** 2;
      if (gainIndex < 0) {
        const next = unknownDistance + Math.abs(u) * dt;
        // Unknown material error can persist, so accumulate a distance-squared
        // bound rather than pretending each unknown gain error is independent.
        P[0][0] += c.unknownGainSD ** 2 * (next ** 2 - unknownDistance ** 2);
        unknownDistance = next;
      } else unknownDistance = 0;
      let update = 'prediction', innovation = null, gainUpdated = false;
      const range = packet.range;
      if (Number.isFinite(range) && range >= 0 && range <= c.corridorLength) {
        const observation = c.corridorLength - c.startX - range;
        innovation = observation - state[0];
        if (!pureSpan && gainIndex > 0 && stable >= c.stableFrames) {
          // Genuine independent position reinitialization, not arbitrary deletion
          // of correlations. It prevents a boundary-spanning residual teaching gain.
          state[0] = observation; P[0][0] = R;
          P[0][1] = P[1][0] = P[0][2] = P[2][0] = 0;
          pureSpan = true; update = 'reference-anchor';
        } else {
          const S = P[0][0] + R;
          if (S > 1e-18) {
            const K = [P[0][0] / S, pureSpan ? P[1][0] / S : 0, pureSpan ? P[2][0] / S : 0];
            const proposed = [state[1] + K[1] * innovation, state[2] + K[2] * innovation];
            // A physically implausible proposal is not silently clamped into a
            // precise posterior. Keep gains/covariance and update position only.
            if (proposed.some(g => !(g > 0.2 && g < 1.8))) { K[1] = K[2] = 0; update = 'gain-quality-gate'; }
            else update = pureSpan ? 'joint-update' : 'position-only';
            gainUpdated = Math.abs(K[1]) + Math.abs(K[2]) > 0;
            joseph(K, innovation);
          } else update = 'zero-variance-consistent';
        }
      }
      return snapshot({ predictiveGain, predictiveSpeed, decodedSpeed, rates, update, innovation, gainUpdated });
    }
    resetPose(initialMemory);
    return { step, snapshot, resetPose, exportMemory };
  }

  // Known commanded wheel-speed profile. It is never a ground-speed measurement.
  function commandedWheelSpeed(t, c) {
    const multipliers = [0.75, 1, 0.85, 1.10];
    return c.wheelSpeed * multipliers[Math.floor(t / 4) % multipliers.length];
  }
  function resolveTextures(options) {
    if (options.textures) return options.textures;
    if (root.SurfaceCalibrationTextures) return root.SurfaceCalibrationTextures;
    if (typeof require === 'function') {
      try { return require('./lab11-texture-data.js'); } catch (_) { /* Explicit error below. */ }
    }
    throw new Error('Load lab11-texture-data.js or provide {textures} / {sampleAppearance}.');
  }
  function metricsFor(samples, key) {
    let seDistance = 0, seSpeedDistance = 0, seSpeed = 0;
    for (const row of samples) {
      const r = row[key];
      seDistance += (r.distance - row.distanceTrue) ** 2;
      seSpeedDistance += (r.speedDistance - row.distanceTrue) ** 2;
      seSpeed += (r.decodedSpeed - row.vTrue) ** 2;
    }
    const last = samples[samples.length - 1], n = samples.length;
    return { distanceRMSE: Math.sqrt(seDistance / n), speedDistanceRMSE: Math.sqrt(seSpeedDistance / n),
      speedRMSE: Math.sqrt(seSpeed / n), finalDistanceError: last[key].distance - last.distanceTrue,
      finalSpeedDistanceError: last[key].speedDistance - last.distanceTrue };
  }

  function simulate(input, options) {
    const c = configuration(input), opt = options || {};
    const textures = opt.sampleAppearance ? null : resolveTextures(opt);
    const camera = opt.sampleAppearance || createPhotoSensor(textures);
    const initial = checkedMemory(opt.initialMemory, c);
    function pass(name, memory, useRange) {
      const remembered = createEstimator(c, memory), reset = createEstimator(c);
      const slipRng = randomStream(c.seed, name + '/physics');
      const odoRng = randomStream(c.seed, name + '/encoder');
      const rangeRng = randomStream(c.seed, name + '/range');
      const samples = []; let x = c.startX, rawDistance = 0, endpointGuard = 0;
      const stride = Math.max(1, Math.round(1 / (c.lidarHz * c.dt)));
      for (let i = 0; i < Math.ceil(c.maxDuration / c.dt); i++) {
        const t0 = i * c.dt, t = (i + 1) * c.dt, oldX = x;
        const wheel = commandedWheelSpeed(t0, c);
        // TRUE world quantities are contained in this sensor-generation block.
        const surfaceTrue = x >= c.carpetStart && x < c.carpetEnd ? 'carpet' : 'floor';
        const gainTrue = surfaceTrue === 'carpet' ? c.carpetGain : c.floorGain;
        const physicalVelocity = Math.max(0, gainTrue * wheel + c.slipSigma * slipRng.normal());
        x += physicalVelocity * c.dt;
        let endpointIntervention = false, endpointOvershoot = 0;
        if (x >= c.endX) { endpointOvershoot = x - c.endX; x = c.endX; endpointIntervention = true; endpointGuard++; }
        if (x < 0) x = 0;
        const vTrue = (x - oldX) / c.dt;
        const u = wheel + c.odoSigma * odoRng.normal();
        const rangeNoise = rangeRng.normal(); // Draw every step even when reference disabled.
        const referenceSample = (i + 1) % stride === 0;
        const rangeGenerated = referenceSample ? c.corridorLength - x + c.lidarSigma * rangeNoise : null;
        // The endpoint fixture is not another calibration source. Do not learn
        // apparent slip from the last interval clamped by the apparatus.
        const range = useRange && !endpointIntervention ? rangeGenerated : null;
        const cameraFrame = camera({ x: oldX, t: t0, dt: c.dt, pass: name,
          carpetStart: c.carpetStart, carpetEnd: c.carpetEnd, footprintLength: c.cameraFootprint });
        const appearance = extractAppearance(cameraFrame);
        const packet = { dt: c.dt, u, range, appearance };
        const retainedRow = remembered.step(packet), resetRow = reset.step(packet);
        rawDistance += u * c.dt;
        // Evaluation/display fields are attached only AFTER both estimator calls.
        samples.push({ t, xTrue: x, distanceTrue: x - c.startX, vTrue, vUnclampedTrue: physicalVelocity, wheelSpeed: wheel,
          surfaceTrue, gainTrue, u, range, rangeGenerated, referenceSample, appearance,
          camera: { width: cameraFrame.width, height: cameraFrame.height, channels: cameraFrame.channels || 3, data: Array.from(cameraFrame.data) },
          rawDistance, retained: retainedRow, reset: resetRow, endpointIntervention, endpointOvershoot });
        if (endpointIntervention) break;
      }
      const last = samples[samples.length - 1];
      const rawRMSE = Math.sqrt(samples.reduce((s, row) => s + (row.rawDistance - row.distanceTrue) ** 2, 0) / samples.length);
      return { samples, metrics: { retained: metricsFor(samples, 'retained'), reset: metricsFor(samples, 'reset'),
        raw: { distanceRMSE: rawRMSE, finalDistanceError: last.rawDistance - last.distanceTrue },
        duration: last.t, endpointGuard, reachedEnd: endpointGuard > 0,
        referencesDelivered: samples.filter(row => row.range !== null).length,
        gainUpdates: samples.filter(row => row.retained.gainUpdated).length,
        contextUnknownFraction: samples.filter(row => row.appearance.context === 'unknown').length / samples.length },
        finalMemory: remembered.exportMemory(), resetMemory: reset.exportMemory() };
    }
    const learning = pass('learning', initial, true);
    const learned = checkedMemory(learning.finalMemory, c);
    const recall = pass('recall', learned, c.recallRange);
    return { config: c, trials: { learning, recall },
      memory: { initial, learned, final: recall.finalMemory },
      metadata: {
        title: 'Lab 11: surface-conditioned calibration memory',
        estimator: 'Augmented EKF [distance from known start, floor gain, carpet gain]; fixed assumed noise variances.',
        gainConvention: 'Ground velocity / commanded wheel velocity; predictive velocity = remembered gain × measured encoder velocity.',
        estimatorInput: ['dt', 'u', 'range', 'appearance.context', 'appearance.confidence'],
        rates: 'Twelve positive-slope rate units r=b+k*max(0,v); rates Hz, speed m/s; least-squares decoding; no spikes, no synaptic learning, no noise reduction. Raw odometry and EKF retain signed u; speed cells encode its corrected positive part.',
        camera: '8×8 contact-centred camera patch sampled from RGB textures. Fixed color/texture thresholds; mixed/unknown patches abstain. No true surface label enters the estimator.',
        provenance: textures && textures.provenance || null,
        memory: 'Retains gain means AND full 2×2 gain covariance. Known independent start fixture resets only distance and its cross-covariances.',
        boundaryGate: 'Mixed/changed context freezes gain updates. After 3 stable confident frames, an independent range sample reanchors position without learning gain. Only subsequent pure-context intervals update gain.',
        noise: 'Velocity SDs are per 50 ms sample by default: Qxx=(g²σencoder²+σslip²)dt²; range SD is per 4 Hz sample. Independent deterministic streams. Assumed variances are supplied, not learned.',
        causalSpeed: 'Predictive rate-code speed is calculated before the current range update; its distance integral is never reset or corrected by range.',
        evaluation: 'xTrue, gainTrue, surfaceTrue, vTrue and undelivered rangeGenerated are world/evaluation fields only, appended after estimator calls.',
        endpoint: 'A physical end fixture at x=11 m terminates each pass; its final clamp and overshoot are recorded, and final-step range is withheld to avoid learning the fixture stop. This is not obstacle avoidance.',
        limitations: ['Known start position, fixed +X heading, one-dimensional nonnegative physical motion; extreme negative Gaussian velocity draws are clipped at zero.', 'The carpet is a real photographic color-map sample; the neutral floor is synthetic.',
          'A fixed camera classifier and externally referenced calibration are engineering choices, not associative learning.',
          'Posterior covariance describes the assumed EKF model; it is not a guarantee under unknown surface, model mismatch, or correlated measurement error.',
          'Learning and recall are separate random streams; remembered/reset/raw methods within recall use the identical recorded sensors.']
      }
    };
  }

  const api = { DEFAULTS, CONTEXTS, SPEED_CELLS, simulate, createPhotoSensor, extractAppearance,
    createEstimator, encodeSpeed, decodeSpeed, freshMemory: input => freshMemory(configuration(input)),
    commandedWheelSpeed: (t, input) => commandedWheelSpeed(t, configuration(input)),
    _internals: { configuration, randomStream, checkedMemory } };
  root.SurfaceCalibrationModel = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
