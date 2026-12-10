"use strict";

const GridCalibration = (() => {
  const fields = new WeakMap();

  function current(x, y, field) {
    if (!fields.has(field)) {
      const k = 4 * Math.PI / (Math.sqrt(3) * field.spacing);
      fields.set(field, Array.from({length: 3}, (_, m) => {
        const a = (field.angle + 30 + 60 * m) * Math.PI / 180;
        return [k * Math.cos(a), k * Math.sin(a)];
      }));
    }
    const dx = x - field.x, dy = y - field.y;
    let wave = 0;
    for (const [kx, ky] of fields.get(field)) wave += Math.cos(kx * dx + ky * dy);
    const drive = Math.max(0, (wave / 3 - field.cutoff) / (1 - field.cutoff));
    return 0.140 + field.gain / 1000 * drive;
  }

  const core = createSpatialCalibration({
    size: GridCalibrationData.size, dt: GridCalibrationData.dt, side: 30,
    minDwell: 0.5, sigma: 1, tau: 30, current,
  });
  return { ...core, fit: () => GridCalibrationData.fit };
})();
