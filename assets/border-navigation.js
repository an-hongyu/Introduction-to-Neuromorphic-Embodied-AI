/* Closed-loop point-robot simulation for the Border Cells lab. */
(function (root, factory) {
  if (typeof module !== "undefined" && module.exports) {
    module.exports = factory(require("./border-cell-model.js"));
  } else {
    root.BorderNavigation = factory(root.BorderCellModel);
  }
})(typeof window !== "undefined" ? window : null, function (lidar) {
  "use strict";
  const STEP_MS = 40;
  const CM_PER_UNIT = 25;
  const SPEED = 16; // cm/s
  const START_X = -10;
  const START_OFFSET = 6; // cm outside the target clearance
  const WALLS = ["south", "east", "north", "west", "south"];

  function newNeuron(rest, time) {
    return { voltage: rest, refractoryUntil: time, last: null, previous: null, since: time };
  }

  function create(clearance, rest) {
    const y = clearance + START_OFFSET - lidar.R * CM_PER_UNIT;
    return {
      x: START_X, y, heading: 0, wallIndex: 0, phase: "Following", time: 0, stop: null,
      path: [[START_X, y]], trace: [{ t: 0, voltage: rest }], spikes: [],
      neuron: newNeuron(rest, 0), rate: null,
    };
  }

  function sense(x, y, heading, wall) {
    const sx = x / CM_PER_UNIT, sy = y / CM_PER_UNIT;
    const hits = lidar.scan("square", sx, sy, heading);
    const distanceTo = side => lidar.estimateWallDistance("square", side, sx, sy, hits) * CM_PER_UNIT;
    return { hits, distanceTo, distance: distanceTo(wall) };
  }

  function advanceLif(neuron, current, p, start, end, onSpike, onVoltage) {
    const equilibrium = p.rest + p.resistance * current;
    for (let t = start; t < end;) {
      const untilRelease = Math.min(neuron.refractoryUntil, end);
      if (t < untilRelease) {
        t = untilRelease;
        onVoltage?.(t, p.rest);
        if (t === end) break;
      }
      const delay = neuron.voltage >= p.threshold ? 0 :
        p.timeToSpike(equilibrium - neuron.voltage, p.threshold - neuron.voltage, p.tau);
      if (delay <= end - t) {
        t += delay;
        onVoltage?.(t, p.threshold);
        onVoltage?.(t, p.rest);
        onSpike(t);
        neuron.previous = neuron.last;
        neuron.last = t;
        neuron.voltage = p.rest;
        neuron.refractoryUntil = t + p.refractory;
      } else {
        neuron.voltage += (equilibrium - neuron.voltage) * -Math.expm1(-(end - t) / p.tau);
        t = end;
        onVoltage?.(t, neuron.voltage);
      }
    }
  }

  function advanceNeuron(robot, current, p) {
    const neuron = robot.neuron;
    const end = robot.time + STEP_MS;
    advanceLif(neuron, current, p, robot.time, end,
      t => robot.spikes.push(t), (t, voltage) => robot.trace.push({ t, voltage }));
    robot.time = end;
    const oldest = end - 1000;
    robot.trace = robot.trace.filter(point => point.t >= oldest);
    robot.spikes = robot.spikes.filter(t => t >= oldest);
    robot.rate = neuron.previous === null ? null :
      1000 / Math.max(neuron.last - neuron.previous, end - neuron.last);
  }

  function step(robot, clearance, p) {
    if (robot.stop) return;
    const wall = WALLS[robot.wallIndex];
    const nextWall = WALLS[robot.wallIndex + 1];
    const scan = sense(robot.x, robot.y, robot.heading, wall);
    const goal = p.targetRate;
    if (!(goal > 0) || !(p.current(0) > p.current(clearance))) {
      robot.stop = "Tune the LIF gain or threshold to get a distance-dependent response at the target.";
      return;
    }
    advanceNeuron(robot, p.current(scan.distance), p);
    if (robot.time >= 45000) {
      robot.stop = "Time limit reached. Reset or adjust the wall response.";
      return;
    }

    const tangent = lidar.WALL_ANGLES[wall] + Math.PI / 2;
    const maxTurn = 2.6 * STEP_MS / 1000;
    if (robot.phase === "Turning") {
      const error = lidar.wrap(tangent - robot.heading);
      robot.heading = lidar.wrap(robot.heading + lidar.clamp(error, -maxTurn, maxTurn));
      if (Math.abs(error) <= maxTurn) robot.phase = "Following";
      return;
    }
    if (nextWall && scan.distanceTo(nextWall) <= clearance + 1) {
      robot.wallIndex++;
      robot.phase = "Turning";
      robot.neuron = newNeuron(p.rest, robot.time);
      robot.trace.push({ t: robot.time, voltage: p.rest });
      robot.rate = null;
      return;
    }
    if (!nextWall && robot.x >= START_X) {
      robot.stop = "Lap complete";
      return;
    }

    const waiting = robot.time - robot.neuron.since < Math.min(1000, 2000 / goal);
    const decoded = robot.rate ?? (waiting ? goal : 0);
    const correction = lidar.clamp(0.9 * (decoded - goal) / Math.max(goal, 2), -0.52, 0.52);
    const turn = lidar.clamp(lidar.wrap(tangent + correction - robot.heading), -maxTurn, maxTurn);
    robot.heading = lidar.wrap(robot.heading + turn);
    const stride = SPEED * STEP_MS / 1000;
    const x = robot.x + stride * Math.cos(robot.heading);
    const y = robot.y + stride * Math.sin(robot.heading);
    if (!lidar.inside(x / CM_PER_UNIT, y / CM_PER_UNIT, "square", 5 / CM_PER_UNIT)) {
      robot.stop = "Stopped at the safety margin. Reset or adjust the wall response.";
      return;
    }
    robot.x = x;
    robot.y = y;
    robot.path.push([x, y]);
  }

  return { STEP_MS, WALLS, create, sense, step, newNeuron, advanceLif };
});
