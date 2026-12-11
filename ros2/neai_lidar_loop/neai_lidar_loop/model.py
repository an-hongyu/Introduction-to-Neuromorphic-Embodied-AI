"""Lab 3 equations and a causal event-window controller; no pose input."""
from collections import deque
from dataclasses import asdict, dataclass
import math


@dataclass(frozen=True)
class Parameters:
    dt_s: float = 0.001
    tau_m_s: float = 0.020
    leak_ns: float = 10.0
    rest_mv: float = -65.0
    reset_mv: float = -65.0
    threshold_mv: float = -50.0
    refractory_s: float = 0.002
    range_min_m: float = 0.08
    range_max_m: float = 5.0
    rate_offset_hz: float = 5.0
    rate_gain_hz: float = 45.0
    window_s: float = 0.5
    stale_after_s: float = 0.25
    forward_mps: float = 0.25
    turn_rps: float = 0.8
    turn_events: int = 17
    release_events: int = 13

    def validate(self):
        values = asdict(self)
        if not all(math.isfinite(value) for value in values.values()):
            raise ValueError("Parameters must be finite.")
        if not (0 < self.dt_s <= self.refractory_s < self.window_s):
            raise ValueError("Require 0 < dt <= refractory < event window.")
        if self.tau_m_s <= 0 or self.leak_ns <= 0 or self.reset_mv != self.rest_mv or self.threshold_mv <= self.reset_mv:
            raise ValueError("This inverse-rate model requires reset=rest below threshold.")
        if not (0 < self.range_min_m < self.range_max_m and self.stale_after_s > 0):
            raise ValueError("Invalid range or age limit.")
        if not (0 < self.rate_offset_hz <= self.rate_offset_hz + self.rate_gain_hz < 1 / self.refractory_s):
            raise ValueError("Target rates must be below the refractory ceiling.")
        if not (0 <= self.release_events < self.turn_events and self.forward_mps > 0 and self.turn_rps > 0):
            raise ValueError("Invalid motor hysteresis or speed.")


def forward_range(ranges, angle_min, angle_increment, range_min, range_max):
    """Select only the ray nearest body-forward; never substitute an adjacent ray."""
    if not ranges or not all(math.isfinite(x) for x in (angle_min, angle_increment, range_min, range_max)):
        return None
    if angle_increment <= 0 or range_max <= range_min:
        return None
    index = round(-angle_min / angle_increment)
    if not 0 <= index < len(ranges) or abs(angle_min + index * angle_increment) > angle_increment / 2 + 1e-8:
        return None
    value = float(ranges[index])
    return value if math.isfinite(value) and range_min <= value <= range_max else None


def target_rate(distance_m, parameters=Parameters()):
    if distance_m is None or not math.isfinite(distance_m) or not parameters.range_min_m <= distance_m <= parameters.range_max_m:
        raise ValueError("A valid forward range is required.")
    return parameters.rate_offset_hz + parameters.rate_gain_hz * (1 - distance_m / parameters.range_max_m)


def current_for_rate(rate_hz, parameters=Parameters()):
    if not math.isfinite(rate_hz) or not 0 < rate_hz < 1 / parameters.refractory_s:
        raise ValueError("Rate must be positive and below the refractory ceiling.")
    charge_s = 1 / rate_hz - parameters.refractory_s
    return parameters.leak_ns * (parameters.threshold_mv - parameters.rest_mv) / -math.expm1(-charge_s / parameters.tau_m_s)


class LIF:
    """Exact passive updates and within-step crossings; mV, pA, nS and seconds."""

    def __init__(self, parameters=Parameters()):
        self.p = parameters
        self.reset()

    def reset(self):
        self.voltage_mv = self.p.reset_mv
        self.refractory_left_s = 0.0

    def step(self, current_pa, start_s, duration_s):
        time_s, left, events = start_s, duration_s, []
        while left > 1e-12:
            if self.refractory_left_s > 1e-12:
                held = min(left, self.refractory_left_s)
                self.refractory_left_s -= held
                time_s += held
                left -= held
                continue
            steady = self.p.rest_mv + current_pa / self.p.leak_ns
            crossing = math.inf
            if steady > self.p.threshold_mv:
                crossing = self.p.tau_m_s * math.log((steady - self.voltage_mv) / (steady - self.p.threshold_mv))
            if crossing > left + 1e-12:
                self.voltage_mv = steady + (self.voltage_mv - steady) * math.exp(-left / self.p.tau_m_s)
                break
            crossing = max(0.0, min(crossing, left))
            time_s += crossing
            left -= crossing
            events.append(time_s)
            self.voltage_mv = self.p.reset_mv
            self.refractory_left_s = self.p.refractory_s
        return events


class ClosedLoop:
    def __init__(self, parameters=Parameters()):
        parameters.validate()
        self.p, self.neuron = parameters, LIF(parameters)
        self.time_s = None
        self.scan_stamp_s = None
        self.distance_m = None
        self.fresh_since_s = None
        self.events = deque()
        self.total_spikes = 0
        self.turning = False

    def receive_range(self, distance_m, stamp_s):
        if not math.isfinite(stamp_s):
            return
        # Do not let a delayed packet replace a more recent observation.
        if self.scan_stamp_s is not None and stamp_s < self.scan_stamp_s:
            return
        self.scan_stamp_s = stamp_s
        self.distance_m = distance_m if distance_m is not None and math.isfinite(distance_m) and self.p.range_min_m <= distance_m <= self.p.range_max_m else None

    def advance(self, now_s):
        if not math.isfinite(now_s):
            raise ValueError("The simulation clock must be finite.")
        elapsed = 0.0 if self.time_s is None else now_s - self.time_s
        previous = now_s if self.time_s is None else self.time_s
        age = None if self.scan_stamp_s is None else now_s - self.scan_stamp_s
        mode, current, target, new_events = "warming_up", 0.0, None, []
        invalid = self.distance_m is None or age is None or age < -1e-6
        stale = age is not None and age > self.p.stale_after_s
        clock_jump = elapsed < 0 or elapsed > self.p.stale_after_s
        if elapsed < 0 or (age is not None and age < -1e-6):
            self.scan_stamp_s = None
            self.distance_m = None
            age = None
        if invalid or stale or clock_jump:
            self.neuron.reset()
            self.events.clear()
            self.fresh_since_s = None
            self.turning = False
            mode = "clock_reset" if clock_jump else "stale_scan" if stale else "invalid_scan"
        else:
            if self.fresh_since_s is None:
                self.fresh_since_s = previous
            target = target_rate(self.distance_m, self.p)
            current = current_for_rate(target, self.p)
            cursor = previous
            while cursor < now_s - 1e-12:
                step = min(self.p.dt_s, now_s - cursor)
                new_events.extend(self.neuron.step(current, cursor, step))
                cursor += step
            self.events.extend(new_events)
            self.total_spikes += len(new_events)
            while self.events and self.events[0] <= now_s - self.p.window_s + 1e-12:
                self.events.popleft()
            if now_s - self.fresh_since_s >= self.p.window_s - 1e-9:
                if self.turning and len(self.events) <= self.p.release_events:
                    self.turning = False
                elif not self.turning and len(self.events) >= self.p.turn_events:
                    self.turning = True
                mode = "turning" if self.turning else "forward"
        self.time_s = now_s
        return {
            "time_s": now_s, "distance_m": self.distance_m, "scan_age_s": age,
            "target_rate_hz": target, "current_pa": current, "voltage_mv": self.neuron.voltage_mv,
            "event_count": len(self.events), "new_spikes_s": new_events, "total_spikes": self.total_spikes,
            "mode": mode, "cmd_linear_mps": self.p.forward_mps if mode == "forward" else 0.0,
            "cmd_angular_rps": self.p.turn_rps if mode == "turning" else 0.0,
        }
