/* Lab 11 interface. All estimates, rates, and metrics come from the model. */
(function () {
  'use strict';
  const $ = id => document.getElementById(id);
  const M = window.SurfaceCalibrationModel;
  const T = window.SurfaceCalibrationTextures;
  const COLORS = { truth: '#243c4b', raw: '#ba4d1c', retained: '#107e78', reset: '#79579c', grid: '#e0e8ed', muted: '#526b7b' };
  const STORAGE = 'neuromorphic-ai-lab11-surface-memory-v1';
  const FIELD = { 'carpet-gain': 'carpetGain', 'odo-sigma': 'odoSigma', 'slip-sigma': 'slipSigma', 'lidar-sigma': 'lidarSigma' };
  const state = { result: null, trial: 'learning', time: 0, playing: false, busy: false, dirty: false, memory: null, seenSeeds: [], historyKnown: true, storage: true, lastFrame: 0 };
  const photo = new Image();
  photo.src = 'lab11-carpet.jpg';
  photo.addEventListener('load', () => { if (state.result) drawWorld(currentRow()); });
  photo.addEventListener('error', () => { if (state.result) drawWorld(currentRow()); });

  function status(message, error) { $('status').textContent = message; $('status').classList.toggle('error', Boolean(error)); }
  function number(value, digits = 2, unit = '') { return Number.isFinite(value) ? value.toFixed(digits) + unit : '—'; }
  function signed(value, digits = 2, unit = ' m') { return Number.isFinite(value) ? (value > 0 ? '+' : '') + value.toFixed(digits) + unit : '—'; }
  function copy(value) { return JSON.parse(JSON.stringify(value)); }
  function activeTrial() { return state.result && state.result.trials[state.trial]; }
  function rows() { return activeTrial() ? activeTrial().samples : []; }
  function currentRow() {
    const list = rows();
    if (!list.length) return null;
    let lo = 0, hi = list.length - 1;
    while (lo < hi) { const mid = Math.ceil((lo + hi) / 2); if (list[mid].t <= state.time + 1e-8) lo = mid; else hi = mid - 1; }
    return list[lo];
  }
  function readConfig() {
    const c = Object.assign({}, M.DEFAULTS);
    for (const [id, key] of Object.entries(FIELD)) c[key] = Number($(id).value);
    c.seed = Math.max(1, Math.min(999999, Math.round(Number($('seed').value) || M.DEFAULTS.seed)));
    c.recallRange = $('recall-range').checked;
    return c;
  }
  function updateControlLabels() {
    $('carpet-gain-value').textContent = number(Number($('carpet-gain').value));
    for (const id of ['odo-sigma', 'slip-sigma']) $(id + '-value').textContent = number(Number($(id).value), 3, ' m/s');
    $('lidar-sigma-value').textContent = number(Number($('lidar-sigma').value), 3, ' m');
  }
  function markDirty(message) {
    state.dirty = true; $('pending').hidden = false;
    pause();
    status(message || 'Settings changed. Run learning + recall to apply them; the displayed result is from the previous run.');
  }
  function updateNextMemory() {
    $('next-memory').textContent = state.memory ? 'Next run: saved posterior · fresh seed' : 'Next run: fresh priors';
    if (state.memory && !state.historyKnown) $('next-memory').textContent += ' · earlier history unknown';
    if (!state.storage) $('next-memory').textContent += ' · tab only';
  }
  function seedHistory(value) {
    if (!Array.isArray(value)) return [];
    if (value.length > 100000 || value.some(seed => !Number.isInteger(seed) || seed < 0 || seed > 4294967295)) throw new Error('Invalid memory seed history.');
    return Array.from(new Set(value));
  }
  function memoryDocument() {
    return { schema: 'surface-calibration-memory/2', memory: state.memory, seenSeeds: state.seenSeeds, historyKnown: state.historyKnown, gainConvention: 'ground velocity / wheel velocity', provenance: T.provenance };
  }
  function saveMemory() {
    try { if (state.memory) sessionStorage.setItem(STORAGE, JSON.stringify(memoryDocument())); else sessionStorage.removeItem(STORAGE); }
    catch (_) { state.storage = false; }
    updateNextMemory();
  }
  function loadMemory() {
    try {
      const data = sessionStorage.getItem(STORAGE);
      if (data) {
        const document = JSON.parse(data);
        state.memory = M.createEstimator(M.DEFAULTS, document.memory || document).exportMemory();
        state.seenSeeds = seedHistory(document.seenSeeds);
        state.historyKnown = Array.isArray(document.seenSeeds) && document.historyKnown !== false;
      }
    } catch (_) { state.memory = null; state.storage = false; }
    updateNextMemory();
  }
  function setBusy(value) {
    state.busy = value;
    for (const id of ['run', 'clear-memory', 'seed', 'recall-range', ...Object.keys(FIELD)]) $(id).disabled = value;
    $('run').textContent = value ? 'Running experiment…' : 'Run learning + recall';
    $('run').setAttribute('aria-busy', String(value));
  }
  function pause() { state.playing = false; state.lastFrame = 0; $('play').textContent = 'Play traversal'; $('play').setAttribute('aria-pressed', 'false'); }
  async function run() {
    if (state.busy) return;
    pause(); setBusy(true); status('Computing learning, then paired recall comparisons from shared sensor observations…');
    await new Promise(resolve => requestAnimationFrame(resolve));
    try {
      const fromMemory = Boolean(state.memory);
      const config = readConfig(), requestedSeed = config.seed, initialSeenSeeds = state.seenSeeds.slice();
      if (fromMemory) {
        const used = new Set(state.seenSeeds), nextSeed = seed => seed >= 999999 ? 1 : seed + 1;
        if (!state.historyKnown) config.seed = nextSeed(config.seed);
        while (used.has(config.seed)) config.seed = nextSeed(config.seed);
        $('seed').value = String(config.seed);
      } else { state.seenSeeds = []; state.historyKnown = true; }
      const result = M.simulate(config, { textures: T, initialMemory: state.memory ? copy(state.memory) : undefined });
      if (!result.trials.learning.samples.length || !result.trials.recall.samples.length) throw new Error('The model returned no samples.');
      state.seenSeeds.push(result.config.seed);
      result.metadata.memorySampling = { requestedSeed, appliedSeed: result.config.seed, seedAdvanced: requestedSeed !== result.config.seed, initialSeenSeeds, seenSeeds: state.seenSeeds.slice(), historyKnown: state.historyKnown, note: 'Continuing training avoids seeds already recorded in this memory chain. Imported memory without history cannot establish independence from earlier unseen observations. Exact replay uses playback, not another training run.' };
      state.result = result; state.memory = copy(result.memory.final); saveMemory();
      state.dirty = false; $('pending').hidden = true;
      $('memory-state').textContent = fromMemory ? 'Started with stored posterior' : 'Started with fresh priors';
      $('model-version').textContent = 'Sensor step: ' + number(result.config.dt * 1000, 0, ' ms') + ' · LiDAR: ' + number(result.config.lidarHz, 1, ' Hz') + ' · seed ' + result.config.seed + ' · camera: 8 × 8 RGB pixels · rate units: Hz.';
      renderMemory(); selectTrial(state.trial);
      let message = 'Ready. Two traversals computed with seed ' + result.config.seed + '; recall methods share the same observations. ';
      if (requestedSeed !== result.config.seed) message += 'Seed advanced from ' + requestedSeed + ' to avoid reusing training observations. ';
      if (!state.historyKnown) message += 'Imported memory had no complete seed history; only recorded seeds can be excluded. ';
      status(message + 'The retained posterior and seed history are saved for the next run.');
      for (const id of ['csv', 'json', 'export-memory', 'play', 'restart', 'timeline']) $(id).disabled = false;
    } catch (error) {
      status('Could not run the experiment: ' + error.message, true);
    } finally { setBusy(false); sizeFrame(); }
  }
  function selectTrial(name) {
    if (!state.result) return;
    pause(); state.trial = name;
    for (const id of ['learning', 'recall']) { const selected = name === id; $('trial-' + id).setAttribute('aria-selected', String(selected)); $('trial-' + id).tabIndex = selected ? 0 : -1; }
    $('trial-content').setAttribute('aria-labelledby', 'trial-' + name);
    const list = rows(); state.time = list[0].t;
    $('timeline').min = String(list[0].t); $('timeline').max = String(list[list.length - 1].t); $('timeline').step = String(state.result.config.dt);
    const hasReference = name === 'learning' || state.result.config.recallRange;
    $('phase-status').textContent = (name === 'learning' ? 'Learning' : 'Recall') + (hasReference ? ': LiDAR references delivered' : ': LiDAR withheld; memory retained');
    $('raw-error').textContent = signed(activeTrial().metrics.raw.finalDistanceError);
    $('retained-error').textContent = signed(activeTrial().metrics.retained.finalSpeedDistanceError);
    $('reset-error').textContent = signed(activeTrial().metrics.reset.finalSpeedDistanceError);
    draw();
  }

  function canvas(id) {
    const el = $(id), rect = el.getBoundingClientRect(), w = Math.max(1, rect.width), h = Math.max(1, rect.height), dpr = Math.min(window.devicePixelRatio || 1, 2);
    const pw = Math.round(w * dpr), ph = Math.round(h * dpr);
    if (el.width !== pw || el.height !== ph) { el.width = pw; el.height = ph; }
    const ctx = el.getContext('2d'); ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, w, h);
    return { ctx, w, h };
  }
  function triangle(ctx, x, y, size, color, outline) {
    ctx.beginPath(); ctx.moveTo(x + size, y); ctx.lineTo(x - size * .65, y - size * .7); ctx.lineTo(x - size * .65, y + size * .7); ctx.closePath();
    if (outline) { ctx.strokeStyle = color; ctx.lineWidth = 2; ctx.stroke(); } else { ctx.fillStyle = color; ctx.fill(); }
  }
  function drawWorld(row) {
    if (!row) return;
    const { ctx: g, w, h } = canvas('world'), c = state.result.config;
    const narrow = w < 520, left = narrow ? 29 : 47, right = narrow ? 15 : 30, sx = (w - left - right) / c.corridorLength;
    const x = value => left + value * sx;
    const floorTop = 39, floorHeight = Math.max(57, Math.min(112, 2 * sx)), floorBottom = floorTop + floorHeight, mid = floorTop + floorHeight / 2;
    g.fillStyle = '#f6f9fb'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#dfe2e5'; g.fillRect(x(0), floorTop, 12 * sx, floorHeight);
    g.save(); g.beginPath(); g.rect(x(c.carpetStart), floorTop, (c.carpetEnd - c.carpetStart) * sx, floorHeight); g.clip();
    const tile = .4 * sx;
    if (photo.complete && photo.naturalWidth) {
      for (let py = floorTop; py < floorBottom; py += tile) for (let px = x(c.carpetStart); px < x(c.carpetEnd); px += tile) g.drawImage(photo, px, py, tile + .5, tile + .5);
    } else {
      const sample = T.carpet, surface = document.createElement('canvas'); surface.width = sample.width; surface.height = sample.height;
      const sc = surface.getContext('2d'), image = sc.createImageData(sample.width, sample.height);
      for (let i = 0; i < sample.width * sample.height; i++) { image.data[i * 4] = sample.data[i * 3]; image.data[i * 4 + 1] = sample.data[i * 3 + 1]; image.data[i * 4 + 2] = sample.data[i * 3 + 2]; image.data[i * 4 + 3] = 255; }
      sc.putImageData(image, 0, 0); for (let py = floorTop; py < floorBottom; py += tile) for (let px = x(c.carpetStart); px < x(c.carpetEnd); px += tile) g.drawImage(surface, px, py, tile + .5, tile + .5);
    }
    g.restore();
    g.strokeStyle = '#516b7d'; g.lineWidth = 3; g.strokeRect(x(0), floorTop, 12 * sx, floorHeight);
    g.font = '600 14px system-ui'; g.textAlign = 'center'; g.fillStyle = COLORS.muted;
    g.fillText(narrow ? 'Carpet' : 'Photographed carpet · 4–7 m', x(5.5), 23);
    g.font = '13px system-ui'; g.textAlign = 'left'; g.fillText('0 m', x(0), floorBottom + 19); g.textAlign = 'right'; g.fillText('12 m', x(12), floorBottom + 19);
    g.textAlign = 'center'; for (const value of [1, 4, 7, 11]) { g.strokeStyle = '#6a8190'; g.lineWidth = 1; g.beginPath(); g.moveTo(x(value), floorBottom); g.lineTo(x(value), floorBottom + 5); g.stroke(); g.fillText(String(value), x(value), floorBottom + 19); }
    g.strokeStyle = '#607786'; g.setLineDash([4, 4]); g.lineWidth = 1;
    for (const value of [1, 11]) { g.beginPath(); g.moveTo(x(value), floorTop + 3); g.lineTo(x(value), floorBottom - 3); g.stroke(); }
    g.setLineDash([]);
    if (row.range !== null) { g.strokeStyle = '#cb9559'; g.lineWidth = 2; g.beginPath(); g.moveTo(x(row.xTrue), mid); g.lineTo(x(12), mid); g.stroke(); }
    g.strokeStyle = '#809aa9'; g.lineWidth = 2; g.beginPath(); g.moveTo(x(1), mid); g.lineTo(x(row.xTrue), mid); g.stroke();
    const robotSize = narrow ? 8 : 11;
    g.save(); g.translate(x(row.xTrue), mid); g.fillStyle = '#203847'; g.fillRect(-robotSize, -robotSize * .9, robotSize * 1.6, 4); g.fillRect(-robotSize, robotSize * .55, robotSize * 1.6, 4); triangle(g, 0, 0, robotSize, '#176a99'); g.restore();
    const trackY = floorBottom + 45, gap = Math.max(25, Math.min(30, (h - trackY - 10) / 3));
    const tracks = [{ key: 'raw', label: narrow ? 'Raw' : 'Raw odometry', distance: row.rawDistance }, { key: 'retained', label: narrow ? 'Memory' : 'Memory · speed cells', distance: row.retained.speedDistance }, { key: 'reset', label: narrow ? 'Reset' : 'Reset · speed cells', distance: row.reset.speedDistance }];
    g.font = '13px system-ui';
    tracks.forEach((track, i) => {
      const y = trackY + i * gap, clipped = Math.max(0, Math.min(12, 1 + track.distance));
      g.strokeStyle = '#d8e3e9'; g.lineWidth = 1; g.beginPath(); g.moveTo(x(0), y); g.lineTo(x(12), y); g.stroke();
      g.strokeStyle = COLORS[track.key]; g.lineWidth = 2; if (track.key === 'reset') g.setLineDash([4, 3]); g.beginPath(); g.moveTo(x(1), y); g.lineTo(x(clipped), y); g.stroke(); g.setLineDash([]);
      triangle(g, x(clipped), y, 5, COLORS[track.key]);
      g.fillStyle = COLORS[track.key]; g.textAlign = 'left'; g.fillText(track.label, x(0) + 3, y - 6);
      g.textAlign = 'right'; g.fillText(number(track.distance, 2, ' m'), x(12) - 3, y - 6);
    });
    $('world').setAttribute('aria-label', 'At ' + number(row.t, 2) + ' seconds, robot position is ' + number(row.xTrue, 2) + ' metres; true distance ' + number(row.distanceTrue, 2) + ', raw odometry ' + number(row.rawDistance, 2) + ', memory speed-cell distance ' + number(row.retained.speedDistance, 2) + ', reset distance ' + number(row.reset.speedDistance, 2) + ' metres.');
  }
  function drawCamera(row) {
    const frame = row.camera, c = $('camera'), g = c.getContext('2d');
    if (c.width !== frame.width || c.height !== frame.height) { c.width = frame.width; c.height = frame.height; }
    const image = g.createImageData(frame.width, frame.height), channels = frame.channels || 3;
    for (let i = 0; i < frame.width * frame.height; i++) { for (let k = 0; k < 3; k++) image.data[i * 4 + k] = frame.data[i * channels + k]; image.data[i * 4 + 3] = 255; }
    g.putImageData(image, 0, 0);
    const a = row.appearance, f = a.features;
    $('context').textContent = a.context === 'carpet' ? 'Carpet' : a.context === 'floor' ? 'Ordinary floor' : 'Mixed / unknown';
    $('red-feature').textContent = number(f.redExcess, 3) + ' red excess';
    $('texture-feature').textContent = number(f.textureEdge, 4) + ' edge contrast';
    $('confidence').textContent = a.context === 'unknown' ? 'Abstain from calibration' : number(a.confidence * 100, 0, '%');
    $('camera').setAttribute('aria-label', 'Recorded camera patch classified as ' + a.context + ', red excess ' + number(f.redExcess, 3) + ', texture edge contrast ' + number(f.textureEdge, 4) + '.');
  }
  function drawRates(row) {
    const { ctx: g, w, h } = canvas('rate-bars'), rates = row.retained.rates;
    const pad = { l: 34, r: 8, t: 12, b: 27 }, chartW = w - pad.l - pad.r, chartH = h - pad.t - pad.b;
    const max = Math.max(50, Math.ceil(Math.max(...rows().flatMap(r => r.retained.rates)) / 10) * 10);
    g.font = '12px system-ui'; g.fillStyle = COLORS.muted; g.textAlign = 'right';
    for (const value of [0, max / 2, max]) { const y = pad.t + chartH * (1 - value / max); g.strokeStyle = COLORS.grid; g.beginPath(); g.moveTo(pad.l, y); g.lineTo(w - pad.r, y); g.stroke(); g.fillText(String(value), pad.l - 6, y + 4); }
    const slot = chartW / 12;
    rates.forEach((rate, i) => { const barH = Math.max(0, rate / max * chartH), bx = pad.l + i * slot + slot * .2; g.fillStyle = '#107e78'; g.fillRect(bx, pad.t + chartH - barH, slot * .6, barH); g.textAlign = 'center'; g.fillStyle = COLORS.muted; g.fillText(String(i + 1), pad.l + (i + .5) * slot, h - 9); });
    g.textAlign = 'left'; g.fillText('Hz', pad.l + 4, 10);
    $('raw-speed').textContent = number(row.u, 3, ' m/s');
    $('predicted-speed').textContent = number(row.retained.predictiveSpeed, 3, ' m/s');
    $('decoded-speed').textContent = number(row.retained.decodedSpeed, 3, ' m/s');
    $('rate-bars').setAttribute('aria-label', 'Twelve firing rates in hertz: ' + rates.map(r => r.toFixed(1)).join(', ') + '. Decoded predictive speed ' + number(row.retained.decodedSpeed, 3) + ' metres per second.');
  }
  function drawChart(row) {
    const { ctx: g, w, h } = canvas('distance-chart'), list = rows(), last = list[list.length - 1];
    const narrow = w < 480, p = { l: narrow ? 41 : 50, r: 15, t: 22, b: 48 }, pw = w - p.l - p.r, ph = h - p.t - p.b;
    const maxT = last.t, yMax = Math.max(10, Math.ceil(Math.max(...list.map(r => Math.max(r.rawDistance, r.retained.speedDistance, r.reset.speedDistance, $('show-ekf').checked ? r.retained.distance : 0))) / 2) * 2);
    const x = t => p.l + t / maxT * pw, y = d => p.t + (1 - d / yMax) * ph;
    for (let i = 0; i < list.length; i++) if (list[i].surfaceTrue === 'carpet') { g.fillStyle = '#b8643612'; g.fillRect(x(Math.max(0, list[i].t - state.result.config.dt)), p.t, pw / maxT * state.result.config.dt + .5, ph); }
    g.font = '13px system-ui'; g.fillStyle = COLORS.muted; g.textAlign = 'right';
    for (let d = 0; d <= yMax; d += 2) { g.strokeStyle = COLORS.grid; g.lineWidth = 1; g.beginPath(); g.moveTo(p.l, y(d)); g.lineTo(w - p.r, y(d)); g.stroke(); g.fillText(String(d), p.l - 8, y(d) + 4); }
    const tickStep = maxT > 35 ? 10 : maxT > 18 ? 5 : 4;
    g.textAlign = 'center'; for (let t = 0; t <= maxT + 1e-8; t += tickStep) { g.fillText(String(t), x(t), h - 28); }
    g.fillText('Time (s)', p.l + pw / 2, h - 7);
    g.textAlign = 'left'; g.fillText('Distance (m)', p.l, 13);
    g.save(); g.beginPath(); g.rect(p.l, p.t, pw, ph); g.clip();
    const series = [{ key: 'truth', get: r => r.distanceTrue, dash: [] }, { key: 'raw', get: r => r.rawDistance, dash: [] }, { key: 'reset', get: r => r.reset.speedDistance, dash: [6, 4] }, { key: 'retained', get: r => r.retained.speedDistance, dash: [] }];
    if ($('show-ekf').checked) series.push({ key: 'retained', get: r => r.retained.distance, dash: [2, 4], faint: true });
    for (const s of series) { g.strokeStyle = s.faint ? '#719e98' : COLORS[s.key]; g.lineWidth = s.faint ? 1.8 : 2.2; g.setLineDash(s.dash); g.beginPath(); g.moveTo(x(0), y(0)); for (const point of list) g.lineTo(x(point.t), y(s.get(point))); g.stroke(); }
    g.setLineDash([]); g.strokeStyle = '#203c4b70'; g.lineWidth = 1; g.beginPath(); g.moveTo(x(row.t), p.t); g.lineTo(x(row.t), p.t + ph); g.stroke();
    for (const s of series.filter(s => !s.faint)) { g.fillStyle = COLORS[s.key]; g.beginPath(); g.arc(x(row.t), y(s.get(row)), 3, 0, 2 * Math.PI); g.fill(); }
    g.restore();
    $('ekf-legend').hidden = !$('show-ekf').checked;
    $('distance-chart').setAttribute('aria-label', state.trial + ' traversal. Final true distance ' + number(last.distanceTrue, 2) + ' metres. Final raw error ' + signed(activeTrial().metrics.raw.finalDistanceError) + '; memory speed-cell error ' + signed(activeTrial().metrics.retained.finalSpeedDistanceError) + '; reset speed-cell error ' + signed(activeTrial().metrics.reset.finalSpeedDistanceError) + '. Carpet intervals are shaded.');
  }
  function renderMemory() {
    $('memory-body').replaceChildren();
    for (let i = 0; i < 2; i++) {
      const tr = document.createElement('tr'), th = document.createElement('th'); th.scope = 'row';
      const dot = document.createElement('span'); dot.className = 'surface-dot' + (i ? ' carpet' : ''); th.append(dot, document.createTextNode(i ? 'Photographic carpet' : 'Ordinary floor')); tr.append(th);
      for (const key of ['initial', 'learned', 'final']) {
        const memory = state.result.memory[key], mean = memory.gains[i], sd = Math.sqrt(Math.max(0, memory.covariance[i][i]));
        const td = document.createElement('td'), meanText = document.createElement('strong'), interval = document.createElement('span');
        meanText.textContent = mean.toFixed(3); interval.className = 'interval'; interval.textContent = '[' + (mean - 1.96 * sd).toFixed(3) + ', ' + (mean + 1.96 * sd).toFixed(3) + ']';
        td.append(meanText, interval); tr.append(td);
      }
      $('memory-body').append(tr);
    }
  }
  function draw() {
    const row = currentRow(); if (!row) return;
    $('timeline').value = String(row.t); $('time').textContent = number(row.t, 2) + ' / ' + number(rows()[rows().length - 1].t, 2, ' s');
    drawWorld(row); drawCamera(row); drawRates(row); drawChart(row);
  }
  function download(filename, content, type) {
    const blob = new Blob([content], { type }), url = URL.createObjectURL(blob), a = document.createElement('a'); a.href = url; a.download = filename; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  function csvCell(value) { if (value === null || value === undefined) return ''; const text = typeof value === 'object' ? JSON.stringify(value) : String(value); return /[",\n\r]/.test(text) ? '"' + text.replace(/"/g, '""') + '"' : text; }
  function exportCSV() {
    if (!state.result) return;
    const header = ['trial', 'time_s', 'x_true_m_evaluation_only', 'true_distance_m', 'true_speed_m_s_evaluation_only', 'true_surface_evaluation_only', 'true_gain_evaluation_only', 'wheel_command_m_s', 'encoder_m_s', 'delivered_range_m', 'generated_range_m_evaluation_only', 'reference_sample', 'camera_context', 'camera_confidence', 'camera_features_json', 'camera_rgb_json', 'raw_distance_m'];
    const methodFields = ['predictiveSpeed', 'decodedSpeed', 'speedDistance', 'distance', 'positionSD', 'predictiveGain', 'gainUpdated', 'update', 'innovation'];
    for (const name of ['retained', 'reset']) header.push(...methodFields.map(key => name + '_' + key), name + '_floor_gain', name + '_carpet_gain', name + '_floor_gain_sd', name + '_carpet_gain_sd', name + '_covariance_json', ...Array.from({ length: 12 }, (_, i) => name + '_rate_' + (i + 1) + '_Hz'));
    header.push('endpoint_intervention', 'config_json', 'memory_sampling_json');
    const records = [header];
    for (const name of ['learning', 'recall']) for (const row of state.result.trials[name].samples) {
      const values = [name, row.t, row.xTrue, row.distanceTrue, row.vTrue, row.surfaceTrue, row.gainTrue, row.wheelSpeed, row.u, row.range, row.rangeGenerated, row.referenceSample, row.appearance.context, row.appearance.confidence, row.appearance.features, row.camera, row.rawDistance];
      for (const key of ['retained', 'reset']) { const r = row[key]; values.push(...methodFields.map(field => r[field]), ...r.gains, ...r.gainSD, r.covariance, ...r.rates); }
      values.push(row.endpointIntervention, state.result.config, state.result.metadata.memorySampling); records.push(values);
    }
    download('lab11-samples-seed-' + state.result.config.seed + '.csv', records.map(record => record.map(csvCell).join(',')).join('\r\n'), 'text/csv;charset=utf-8');
  }
  function sizeFrame() {
    try { const frame = window.frameElement; if (frame && frame.closest('.surface-calibration-playground')) frame.parentElement.style.height = Math.ceil(document.querySelector('main').getBoundingClientRect().height + 5) + 'px'; }
    catch (_) { /* Standalone and cross-origin views use their own document layout. */ }
  }

  if (!M || !T) {
    status('The experiment model or photographic RGB data could not load. Reload the page to try again.', true);
    for (const id of ['run', 'play', 'restart', 'timeline', 'csv', 'json', 'export-memory', 'clear-memory']) $(id).disabled = true;
    return;
  }
  for (const [id, key] of Object.entries(FIELD)) $(id).value = String(M.DEFAULTS[key]);
  $('seed').value = String(M.DEFAULTS.seed); $('recall-range').checked = M.DEFAULTS.recallRange; updateControlLabels(); loadMemory();
  $('run').addEventListener('click', run);
  for (const id of Object.keys(FIELD)) $(id).addEventListener('input', () => { updateControlLabels(); markDirty(); });
  for (const id of ['seed', 'recall-range']) $(id).addEventListener('change', () => markDirty());
  $('clear-memory').addEventListener('click', () => { state.memory = null; state.seenSeeds = []; state.historyKnown = true; saveMemory(); markDirty('Surface memory and seed history cleared. The next run will use fresh priors and the displayed seed; run the experiment to replace the displayed result.'); });
  for (const name of ['learning', 'recall']) {
    $('trial-' + name).addEventListener('click', () => selectTrial(name));
    $('trial-' + name).addEventListener('keydown', event => { if (['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) { event.preventDefault(); const next = event.key === 'Home' ? 'learning' : event.key === 'End' ? 'recall' : name === 'learning' ? 'recall' : 'learning'; selectTrial(next); $('trial-' + next).focus(); } });
  }
  $('play').addEventListener('click', () => {
    if (!state.result || state.busy) return;
    if (state.playing) { pause(); return; }
    if (state.time >= rows()[rows().length - 1].t) state.time = rows()[0].t;
    state.playing = true; state.lastFrame = 0; $('play').textContent = 'Pause'; $('play').setAttribute('aria-pressed', 'true');
  });
  $('restart').addEventListener('click', () => { pause(); state.time = rows()[0].t; draw(); });
  $('timeline').addEventListener('input', () => { pause(); state.time = Number($('timeline').value); draw(); });
  $('show-ekf').addEventListener('change', () => { if (state.result) drawChart(currentRow()); });
  $('csv').addEventListener('click', exportCSV);
  $('json').addEventListener('click', () => { if (state.result) download('lab11-experiment-seed-' + state.result.config.seed + '.json', JSON.stringify({ schema: 'surface-calibration-experiment/1', ...state.result }), 'application/json'); });
  $('export-memory').addEventListener('click', () => { if (state.memory) download('lab11-surface-memory.json', JSON.stringify(memoryDocument(), null, 2), 'application/json'); else status('No retained memory is available. Run learning + recall first.'); });
  $('import-memory').addEventListener('change', async event => {
    const file = event.target.files[0]; if (!file) return;
    try {
      if (file.size > 5 * 1024 * 1024) throw new Error('Memory file exceeds 5 MB.');
      const data = JSON.parse(await file.text()); const candidate = data.memory && data.memory.final ? data.memory.final : data.memory || data;
      const memory = M.createEstimator(readConfig(), candidate).exportMemory();
      const sampling = data.metadata && data.metadata.memorySampling || data;
      const history = seedHistory(sampling.seenSeeds);
      state.memory = memory; state.seenSeeds = history; state.historyKnown = Array.isArray(sampling.seenSeeds) && sampling.historyKnown !== false;
      saveMemory(); markDirty('Surface memory imported and validated. ' + (state.historyKnown ? 'Its recorded seed history will prevent repeated observations.' : 'Earlier seed history is unavailable; only future recorded seeds can be excluded.') + ' Run learning + recall to use this posterior.');
    } catch (error) { status('Memory import failed: ' + error.message, true); }
    finally { event.target.value = ''; }
  });
  let resizePending = false;
  const resize = new ResizeObserver(() => { sizeFrame(); if (!resizePending && state.result) { resizePending = true; requestAnimationFrame(() => { resizePending = false; draw(); }); } });
  resize.observe(document.querySelector('main'));
  window.addEventListener('resize', () => { if (state.result) draw(); sizeFrame(); });
  document.addEventListener('visibilitychange', () => { state.lastFrame = 0; });
  function animate(now) {
    if (state.playing && state.result && !document.hidden) {
      const elapsed = state.lastFrame ? Math.min(.15, (now - state.lastFrame) / 1000) : 0; state.lastFrame = now;
      state.time = Math.min(rows()[rows().length - 1].t, state.time + elapsed * Number($('playback-speed').value)); draw();
      if (state.time >= rows()[rows().length - 1].t) pause();
    }
    requestAnimationFrame(animate);
  }
  window.SurfaceCalibrationUI = { run, selectTrial, getResult: () => state.result, getMemory: () => state.memory ? copy(state.memory) : null };
  requestAnimationFrame(animate); run();
})();
