"""Acceptance requires measured odometry and an actual scan transport outage."""
import math

from .model import Parameters, current_for_rate, target_rate


def assess(rows, odometry, gate_events, configuration, sensor_frames=None):
    p = Parameters(**configuration)
    off = next((event["time_s"] for event in gate_events if not event["enabled"]), None)
    on = next((event["time_s"] for event in gate_events if event["enabled"]), None)
    path = sum(math.hypot(b["x_m"] - a["x_m"], b["y_m"] - a["y_m"]) for a, b in zip(odometry, odometry[1:]))
    rotation = sum(abs(math.atan2(math.sin(b["yaw_rad"] - a["yaw_rad"]), math.cos(b["yaw_rad"] - a["yaw_rad"]))) for a, b in zip(odometry, odometry[1:]))
    fresh = [row for row in rows if row["mode"] in ("forward", "turning")]
    turns = [row for row in fresh if row["mode"] == "turning" and row["event_count"] >= p.turn_events]
    ranges = [row["distance_m"] for row in rows if row["distance_m"] is not None]
    # Include every row after the timeout, not only rows already labelled stopped.
    # The 0.15 s allowance covers the last in-flight scan and ROS delivery.
    stale = [row for row in rows if off is not None and on is not None and off + p.stale_after_s + .15 <= row["time_s"] < on]
    settled = [sample for sample in odometry if off is not None and on is not None and off + .9 <= sample["time_s"] <= on - .1]
    settled_path = sum(math.hypot(b["x_m"] - a["x_m"], b["y_m"] - a["y_m"]) for a, b in zip(settled, settled[1:]))
    resumed = [row for row in fresh if on is not None and row["time_s"] > on + p.window_s + .1]
    resumed_odom = [sample for sample in odometry if on is not None and sample["time_s"] > on + p.window_s + .1]
    resumed_path = sum(math.hypot(b["x_m"] - a["x_m"], b["y_m"] - a["y_m"]) for a, b in zip(resumed_odom, resumed_odom[1:]))
    observed_commands = [row for row in rows if row.get("observed_cmd_linear_mps") is not None and row.get("observed_cmd_angular_rps") is not None]
    frames = sensor_frames or {}
    modeled = [row for row in rows if row["target_rate_hz"] is not None]
    formula_ok = bool(modeled) and all(
        abs(row["target_rate_hz"] - target_rate(row["distance_m"], p)) < 1e-8
        and abs(row["current_pa"] - current_for_rate(row["target_rate_hz"], p)) < 1e-8
        for row in modeled
    )
    checks = {
        "sensor_and_neural_telemetry": len(rows) >= 400 and len(fresh) >= 100,
        "real_lidar_frames": frames.get("raw", 0) >= 100 and frames.get("forwarded", 0) >= 100 and frames.get("valid_forward", 0) >= 100,
        "actual_lif_events": sum(len(row["new_spikes_s"]) for row in rows) >= 100,
        "lab3_formula_matches_logged_input": formula_ok,
        "bounded_commands": bool(rows) and len(observed_commands) >= 100 and all(row["cmd_linear_mps"] in (0, p.forward_mps) and row["cmd_angular_rps"] in (0, p.turn_rps) for row in rows) and all(row["observed_cmd_linear_mps"] in (0, p.forward_mps) and row["observed_cmd_angular_rps"] in (0, p.turn_rps) for row in observed_commands),
        "spike_window_drives_turn": len(turns) >= 5,
        "measured_motion": len(odometry) >= 100 and path > 1.5,
        "measured_turn": rotation > .35,
        "forward_clearance": bool(ranges) and min(ranges) > .4,
        "scan_outage_exercised": off is not None and on is not None and on - off >= 1.5,
        # The enable service can forward a new scan just before its ACK arrives.
        # That tail may be warming up, but every sampled command must still be zero.
        "stale_command_stops": sum(row["mode"] == "stale_scan" for row in stale) >= 10 and all(row["mode"] in ("stale_scan", "warming_up") and row["cmd_linear_mps"] == row["cmd_angular_rps"] == 0 and row.get("observed_cmd_linear_mps") == row.get("observed_cmd_angular_rps") == 0 for row in stale),
        "measured_stop": len(settled) >= 5 and settled_path < .04 and all(abs(sample["linear_mps"]) < .04 and abs(sample["angular_rps"]) < .08 for sample in settled),
        "fresh_sensor_recovery": len(resumed) >= 10 and resumed_path > .2,
    }
    return {
        "passed": all(checks.values()), "checks": checks,
        "metrics": {"telemetry_rows": len(rows), "odometry_samples": len(odometry), "path_m": path,
                    "yaw_travel_rad": rotation, "minimum_forward_range_m": min(ranges) if ranges else None,
                    "stale_rows": len(stale), "settled_outage_path_m": settled_path,
                    "resumed_rows": len(resumed), "resumed_path_m": resumed_path,
                    "sensor_frames": frames, "gate_events": gate_events},
    }
