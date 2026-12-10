"use strict";

const GridCalibrationMetrics = (() => {
  const { SIDE, BIN } = GridCalibration;
  const reach = 16, side = 2 * reach + 1;
  const radius = GridCalibrationData.fit.spacing;
  const cache = new WeakMap();

  function pearson(pairs, minimum) {
    let n = 0, sx = 0, sy = 0, ssx = 0, ssy = 0, sxy = 0;
    for (const [x, y] of pairs) {
      if (!Number.isFinite(x) || !Number.isFinite(y)) continue;
      n++;
      sx += x; sy += y; ssx += x * x; ssy += y * y; sxy += x * y;
    }
    const vx = n * ssx - sx ** 2, vy = n * ssy - sy ** 2;
    return n >= minimum && vx > 1e-10 && vy > 1e-10
      ? Math.max(-1, Math.min(1, (n * sxy - sx * sy) / Math.sqrt(vx * vy))) : NaN;
  }

  function* overlapping(rates, dx, dy) {
    for (let y = Math.max(0, -dy); y < Math.min(SIDE, SIDE - dy); y++) {
      for (let x = Math.max(0, -dx); x < Math.min(SIDE, SIDE - dx); x++) {
        const i = y * SIDE + x;
        yield [rates[i], rates[i + dy * SIDE + dx]];
      }
    }
  }

  function autocorrelation(rates) {
    if (cache.has(rates)) return cache.get(rates);
    const values = new Float64Array(side ** 2).fill(NaN);
    if (rates.some(rate => rate > 0)) {
      for (let y = -reach; y <= reach; y++) {
        for (let x = -reach; x <= reach; x++) {
          values[(y + reach) * side + x + reach] = pearson(overlapping(rates, x, y), 30);
        }
      }
    }
    cache.set(rates, values);
    return values;
  }

  function interpolate(values, x, y) {
    const a = Math.floor(x), b = Math.floor(y);
    if (a < 0 || b < 0 || a + 1 >= side || b + 1 >= side) return NaN;
    const index = b * side + a;
    const dx = x - a, dy = y - b;
    return (1 - dy) * ((1 - dx) * values[index] + dx * values[index + 1])
      + dy * ((1 - dx) * values[index + side] + dx * values[index + side + 1]);
  }

  function* rotatedRing(values, degrees) {
    const angle = degrees * Math.PI / 180;
    const c = Math.cos(angle), s = Math.sin(angle);
    for (let y = -reach; y <= reach; y++) {
      for (let x = -reach; x <= reach; x++) {
        const lag = BIN * Math.hypot(x, y);
        if (lag < 0.55 * radius || lag > 1.35 * radius) continue;
        yield [values[(y + reach) * side + x + reach],
          interpolate(values, reach + c * x - s * y, reach + s * x + c * y)];
      }
    }
  }

  function gridness(rates) {
    const values = autocorrelation(rates);
    const [c30, c60, c90, c120, c150] = [30, 60, 90, 120, 150].map(a => pearson(rotatedRing(values, a), 35));
    return Math.min(c60, c120) - Math.max(c30, c90, c150);
  }

  function* ratePairs(rat, robot) {
    for (let i = 0; i < rat.length; i++) yield [rat[i], robot[i]];
  }

  function correlation(rat, bot) {
    return pearson(ratePairs(rat.rates, bot.rates), 30);
  }

  return { side, reach, autocorrelation, gridness, correlation };
})();
