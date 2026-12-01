/* Circular LiDAR -> boundary proximity -> LIF teaching model.
 * Geometry generates the synthetic sensor and protects the robot chassis.
 * Neural encoding consumes only valid measured ranges, never the robot pose.
 */
(function (root, factory) {
  const api = factory();
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  if (root) root.CircularBorderModel = api;
})(typeof window !== 'undefined' ? window : null, function () {
  'use strict';
  const R = 2, ROBOT_RADIUS = 0.10, DT = 0.05, SECTORS = 72;
  const MAX_RANGE = 5, MIN_RANGE = 0.02, TAU = 0.020, G_LEAK = 10e-9;
  const EL = -0.065, RESET = -0.065, THRESHOLD = -0.050, REFRACTORY = 0.002;
  const EPS = 1e-10;
  // Disjoint, staggered partitions leave broad passages around both ends.
  const WALLS = Object.freeze([
    Object.freeze({x1: -1.35, y1: 0.75, x2: -0.25, y2: 0.75}),
    Object.freeze({x1: 0.70, y1: 0.10, x2: 0.70, y2: 1.35}),
    Object.freeze({x1: 0.10, y1: -0.70, x2: 1.35, y2: -0.70}),
    Object.freeze({x1: -0.75, y1: -1.35, x2: -0.75, y2: -0.35})
  ]);
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
  const cross = (ax, ay, bx, by) => ax * by - ay * bx;

  function pointSegmentDistance(x, y, wall) {
    const dx = wall.x2 - wall.x1, dy = wall.y2 - wall.y1;
    const t = clamp(((x - wall.x1) * dx + (y - wall.y1) * dy) / (dx * dx + dy * dy), 0, 1);
    return Math.hypot(x - wall.x1 - t * dx, y - wall.y1 - t * dy);
  }
  function clearance(x, y, internalWalls = true) {
    if (!Number.isFinite(x) || !Number.isFinite(y)) return -Infinity;
    let d = R - Math.hypot(x, y);
    if (internalWalls) for (const wall of WALLS) d = Math.min(d, pointSegmentDistance(x, y, wall));
    return d;
  }
  function rayDistance(x, y, angle, internalWalls = true) {
    if (![x, y, angle].every(Number.isFinite) || Math.hypot(x, y) > R + EPS) return NaN;
    const dx = Math.cos(angle), dy = Math.sin(angle), b = x * dx + y * dy;
    const discriminant = b * b + R * R - x * x - y * y;
    if (discriminant < -EPS) return NaN;
    let nearest = -b + Math.sqrt(Math.max(0, discriminant));
    if (internalWalls) for (const wall of WALLS) {
      const sx = wall.x2 - wall.x1, sy = wall.y2 - wall.y1;
      const denominator = cross(dx, dy, sx, sy);
      if (Math.abs(denominator) < EPS) continue;
      const qx = wall.x1 - x, qy = wall.y1 - y;
      const t = cross(qx, qy, sx, sy) / denominator;
      const u = cross(qx, qy, dx, dy) / denominator;
      if (t >= 0 && u >= -EPS && u <= 1 + EPS) nearest = Math.min(nearest, t);
    }
    return nearest;
  }
  function scan(x, y, heading, internalWalls = true) {
    return Array.from({length: SECTORS}, (_, sector) => {
      const bodyAngle = wrap(sector * 2 * Math.PI / SECTORS);
      const worldAngle = wrap(heading + bodyAngle);
      const measured = rayDistance(x, y, worldAngle, internalWalls);
      const valid = Number.isFinite(measured) && measured >= MIN_RANGE && measured <= MAX_RANGE;
      const range = valid ? measured : NaN;
      return {sector, bodyAngle, worldAngle, range, valid,
        hitX: valid ? x + range * Math.cos(worldAngle) : NaN,
        hitY: valid ? y + range * Math.sin(worldAngle) : NaN};
    });
  }
  function nearestReading(readings) {
    if (!Array.isArray(readings)) return null;
    let nearest = null;
    for (const ray of readings) {
      if (ray.valid && Number.isFinite(ray.range) && ray.range >= MIN_RANGE && ray.range <= MAX_RANGE &&
          (!nearest || ray.range < nearest.range)) nearest = ray;
    }
    return nearest;
  }
  function currentFromDistance(distance, sigma = 0.30) {
    if (!(sigma > 0) || !Number.isFinite(sigma)) throw Error('Tuning width must be positive');
    return Number.isFinite(distance) && distance >= 0 && distance <= MAX_RANGE ?
      (100 + 180 * Math.exp(-0.5 * (distance / sigma) ** 2)) * 1e-12 : 0;
  }
  function lifRate(currentA) {
    if (!Number.isFinite(currentA) || currentA <= G_LEAK * (THRESHOLD - EL)) return 0;
    const equilibrium = EL + currentA / G_LEAK;
    return 1 / (REFRACTORY + TAU * Math.log((equilibrium - RESET) / (equilibrium - THRESHOLD)));
  }
  function newLIF() { return {voltage: EL, refractory: 0, spikes: 0}; }
  function stepLIF(neuron, currentA, duration = DT, timestep = 0.001, onSample = null) {
    if (!Number.isFinite(currentA) || currentA < 0) throw Error('Invalid LIF current');
    if (!(duration > 0) || !(timestep > 0) || !Number.isFinite(duration) || !Number.isFinite(timestep)) throw Error('Invalid LIF timing');
    let elapsed = 0, emitted = 0;
    while (elapsed < duration - 1e-12) {
      const h = Math.min(timestep, duration - elapsed);
      let fired = false;
      if (neuron.refractory > 1e-12) {
        neuron.refractory = Math.max(0, neuron.refractory - h);
        neuron.voltage = RESET;
      } else {
        const decay = Math.exp(-h / TAU);
        neuron.voltage = EL + (neuron.voltage - EL) * decay + (currentA / G_LEAK) * (1 - decay);
        fired = neuron.voltage >= THRESHOLD;
        if (fired) {
          neuron.voltage = RESET;
          neuron.refractory = REFRACTORY;
          neuron.spikes++;
          emitted++;
        }
      }
      elapsed += h;
      if (onSample) onSample(neuron.voltage, fired, elapsed);
    }
    return emitted;
  }

  function sweptClearance(x1, y1, x2, y2, internalWalls) {
    // A disk is convex: if both endpoints satisfy outer clearance, the whole
    // translation does. Interior partitions require segment-to-segment distance.
    let d = Math.min(R - Math.hypot(x1, y1), R - Math.hypot(x2, y2));
    if (!internalWalls) return d;
    const move = {x1, y1, x2, y2};
    const dx = x2 - x1, dy = y2 - y1;
    for (const wall of WALLS) {
      const sx = wall.x2 - wall.x1, sy = wall.y2 - wall.y1;
      const denominator = cross(dx, dy, sx, sy);
      if (Math.abs(denominator) > EPS) {
        const qx = wall.x1 - x1, qy = wall.y1 - y1;
        const t = cross(qx, qy, sx, sy) / denominator;
        const u = cross(qx, qy, dx, dy) / denominator;
        if (t >= 0 && t <= 1 && u >= 0 && u <= 1) return 0;
      }
      let separation = Math.min(pointSegmentDistance(x1, y1, wall), pointSegmentDistance(x2, y2, wall));
      if (Math.hypot(dx, dy) > EPS) separation = Math.min(separation,
        pointSegmentDistance(wall.x1, wall.y1, move), pointSegmentDistance(wall.x2, wall.y2, move));
      d = Math.min(d, separation);
    }
    return d;
  }
  function createExplorer(seed = 23, internalWalls = true) {
    if (!Number.isSafeInteger(seed) || seed < 1 || seed > 999999) throw Error('Seed must be an integer from 1 to 999999');
    let randomState = seed >>> 0;
    const random = () => {
      randomState = (Math.imul(1664525, randomState) + 1013904223) >>> 0;
      return randomState / 4294967296;
    };
    const heading = 2 * Math.PI * random() - Math.PI;
    return {seed, internalWalls: Boolean(internalWalls), x: 0, y: 0, heading,
      speed: 0, time: 0, steps: 0, random, targetHeading: heading, targetTime: 0,
      turnNoise: 0, avoidanceSide: random() < 0.5 ? -1 : 1, stuckTime: 0,
      avoidUntil: 0, escapeUntil: 0, escapeHeading: heading,
      scan: scan(0, 0, heading, internalWalls)};
  }
  function exploreStep(e, dt = DT) {
    if (!(dt > 0 && dt <= 0.1) || !Number.isFinite(dt)) throw Error('Motion step must be in (0, 0.1] seconds');
    const rays = scan(e.x, e.y, e.heading, e.internalWalls);
    if (e.time >= e.targetTime) {
      e.targetHeading = wrap(e.heading + (2 * e.random() - 1) * Math.PI);
      e.targetTime = e.time + 2.5 + 4 * e.random();
      e.avoidanceSide = e.random() < 0.5 ? -1 : 1;
    }
    // Heading goals are random angles, not positions or a hidden route.
    // The preferred free direction is chosen from actual LiDAR returns.
    let candidate = null, best = -Infinity;
    for (const ray of rays) {
      if (!ray.valid) continue;
      const forwardPreference = Math.cos(ray.bodyAngle);
      const goalPreference = Math.cos(wrap(ray.worldAngle - e.targetHeading));
      const score = 0.95 * Math.min(ray.range, 1.6) + 0.65 * goalPreference + 0.30 * forwardPreference;
      if (score > best) { best = score; candidate = ray; }
    }
    let desired = candidate ? candidate.worldAngle : wrap(e.heading + e.avoidanceSide * Math.PI / 2);
    const frontRays = rays.filter(ray => ray.valid && Math.abs(ray.bodyAngle) <= Math.PI / 9 + EPS);
    const front = frontRays.length ? Math.min(...frontRays.map(ray => ray.range)) : 0;
    if (e.stuckTime > 0.20 && e.time >= e.escapeUntil) {
      // A thin partition endpoint can miss the central beams while touching
      // the chassis guard. Turn away from the nearest measured hit and retain
      // that direction long enough to clear the endpoint (no pose-based rescue).
      const closest = nearestReading(rays);
      e.escapeHeading = closest ? wrap(closest.worldAngle + Math.PI) : wrap(e.heading + Math.PI);
      e.escapeUntil = e.time + 1.8;
      e.targetHeading = e.escapeHeading;
      e.targetTime = e.time + 2.8;
    }
    if (e.time < e.escapeUntil) {
      desired = e.escapeHeading;
    } else if (front < 0.30) {
      // Keep a chosen turn side until the nose clears the wall, avoiding chatter.
      const left = rays.filter(ray => ray.valid && ray.bodyAngle > 0.25 && ray.bodyAngle < 1.75);
      const right = rays.filter(ray => ray.valid && ray.bodyAngle < -0.25 && ray.bodyAngle > -1.75);
      const mean = list => list.reduce((sum, ray) => sum + Math.min(ray.range, 1.2), 0) / Math.max(1, list.length);
      const difference = mean(left) - mean(right);
      if (e.time >= e.avoidUntil) {
        if (Math.abs(difference) > 0.18) e.avoidanceSide = Math.sign(difference);
        e.avoidUntil = e.time + 0.75;
      }
      desired = wrap(e.heading + e.avoidanceSide * 1.4);
      e.targetHeading = desired;
      e.targetTime = e.time + 1.0;
    }
    e.turnNoise = 0.96 * e.turnNoise + (e.random() - 0.5) * 0.08;
    const error = wrap(desired - e.heading);
    e.heading = wrap(e.heading + clamp(2.4 * error + e.turnNoise, -1.8, 1.8) * dt);
    const turnFactor = clamp(1 - Math.abs(error) / 2.4, 0.12, 1);
    const rangeFactor = clamp((front - 0.16) / 0.50, 0, 1);
    const requestedSpeed = 0.48 * turnFactor * rangeFactor;
    const nextX = e.x + requestedSpeed * dt * Math.cos(e.heading);
    const nextY = e.y + requestedSpeed * dt * Math.sin(e.heading);
    if (sweptClearance(e.x, e.y, nextX, nextY, e.internalWalls) >= ROBOT_RADIUS + 0.015) {
      e.x = nextX; e.y = nextY; e.speed = requestedSpeed;
    } else e.speed = 0;
    e.stuckTime = e.speed < 0.015 ? e.stuckTime + dt : 0;
    e.time += dt; e.steps++;
    e.scan = scan(e.x, e.y, e.heading, e.internalWalls);
    return {x: e.x, y: e.y, heading: e.heading, speed: e.speed, scan: e.scan};
  }
  return {R, ROBOT_RADIUS, DT, SECTORS, WALLS, MAX_RANGE, MIN_RANGE,
    TAU, G_LEAK, EL, RESET, THRESHOLD, REFRACTORY, clamp, wrap,
    pointSegmentDistance, clearance, sweptClearance, rayDistance, scan, nearestReading,
    currentFromDistance, lifRate, newLIF, stepLIF, createExplorer, exploreStep};
});
