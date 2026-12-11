"""Collect independent ROS observations, inject one outage, and save acceptance."""
from dataclasses import asdict
from datetime import datetime, timezone
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import time

from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from std_msgs.msg import String
from std_srvs.srv import SetBool

from .model import Parameters, forward_range
from .validation import assess

CSV_FIELDS = ["time_s", "mode", "distance_m", "scan_age_s", "target_rate_hz", "current_pa", "voltage_mv",
              "event_count", "new_spikes_s", "total_spikes", "cmd_linear_mps", "cmd_angular_rps",
              "observed_cmd_linear_mps", "observed_cmd_angular_rps", "odom_time_s", "odom_x_m", "odom_y_m",
              "odom_yaw_rad", "odom_linear_mps", "odom_angular_rps"]


def clean(value):
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, dict):
        return {key: clean(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(item) for item in value]
    return value


class Validator(Node):
    def __init__(self):
        super().__init__("closed_loop_validator")
        self.output = Path(self.declare_parameter("output_dir", "closed-loop-output").value).resolve()
        self.duration = float(self.declare_parameter("duration_s", 30.0).value)
        self.outage_at = float(self.declare_parameter("outage_at_s", 20.0).value)
        self.outage_duration = float(self.declare_parameter("outage_duration_s", 2.0).value)
        self.output.mkdir(parents=True, exist_ok=True)
        self.rows, self.odometry, self.gate_events = [], [], []
        self.sensor_frames = {"raw": 0, "forwarded": 0, "valid_forward": 0}
        self.configuration, self.last_odom, self.last_command = None, None, None
        self.started_at, self.finished, self.report = None, False, None
        self.off_requested = self.on_requested = False
        self.csv_handle = (self.output / "telemetry.csv").open("w", newline="", encoding="utf-8")
        self.writer = csv.DictWriter(self.csv_handle, fieldnames=CSV_FIELDS, lineterminator="\n")
        self.writer.writeheader()
        self.create_subscription(String, "/neural_state", self.neural, 100)
        self.create_subscription(Odometry, "/odom", self.odom, qos_profile_sensor_data)
        self.create_subscription(Twist, "/cmd_vel", self.command, 100)
        self.create_subscription(LaserScan, "/scan_raw", lambda message: self.scan(message, False), qos_profile_sensor_data)
        self.create_subscription(LaserScan, "/scan", lambda message: self.scan(message, True), qos_profile_sensor_data)
        self.gate = self.create_client(SetBool, "/scan_gate/enabled")
        self.create_timer(.05, self.tick)

    def command(self, message):
        self.last_command = (float(message.linear.x), float(message.angular.z))

    def scan(self, message, forwarded):
        self.sensor_frames["forwarded" if forwarded else "raw"] += 1
        if forwarded and forward_range(message.ranges, message.angle_min, message.angle_increment,
                                       max(.08, message.range_min), min(5.0, message.range_max)) is not None:
            self.sensor_frames["valid_forward"] += 1

    def odom(self, message):
        q = message.pose.pose.orientation
        pose = message.pose.pose.position
        sample = {"time_s": message.header.stamp.sec + message.header.stamp.nanosec * 1e-9,
                  "x_m": float(pose.x), "y_m": float(pose.y),
                  "yaw_rad": math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z)),
                  "linear_mps": float(message.twist.twist.linear.x), "angular_rps": float(message.twist.twist.angular.z)}
        if all(math.isfinite(value) for value in sample.values()):
            self.last_odom = sample
            self.odometry.append(sample)

    def neural(self, message):
        if self.finished:
            return
        state = json.loads(message.data)
        self.configuration = state.pop("configuration")
        if self.started_at is None:
            self.started_at = state["time_s"]
        row = dict(state)
        row["observed_cmd_linear_mps"] = self.last_command[0] if self.last_command else None
        row["observed_cmd_angular_rps"] = self.last_command[1] if self.last_command else None
        sample = self.last_odom or {}
        row.update({"odom_time_s": sample.get("time_s"), "odom_x_m": sample.get("x_m"),
                    "odom_y_m": sample.get("y_m"), "odom_yaw_rad": sample.get("yaw_rad"),
                    "odom_linear_mps": sample.get("linear_mps"), "odom_angular_rps": sample.get("angular_rps")})
        self.rows.append(row)
        csv_row = {key: row.get(key) for key in CSV_FIELDS}
        csv_row["new_spikes_s"] = json.dumps(row["new_spikes_s"])
        self.writer.writerow(csv_row)

    def set_gate(self, enabled):
        if not self.gate.service_is_ready():
            self.finish("The scan-gate service was not available.")
            return
        future = self.gate.call_async(SetBool.Request(data=enabled))

        def done(response):
            if response.exception() or not response.result().success:
                self.finish("The scan-gate request failed.")
                return
            self.gate_events.append({"enabled": enabled, "time_s": self.get_clock().now().nanoseconds * 1e-9})
        future.add_done_callback(done)

    def tick(self):
        if self.started_at is None or self.finished:
            return
        elapsed = self.get_clock().now().nanoseconds * 1e-9 - self.started_at
        if elapsed >= self.outage_at and not self.off_requested:
            self.off_requested = True
            self.set_gate(False)
        if elapsed >= self.outage_at + self.outage_duration and not self.on_requested:
            self.on_requested = True
            self.set_gate(True)
        if elapsed >= self.duration:
            self.finish()

    def finish(self, error=None):
        if self.finished:
            return
        self.finished = True
        self.csv_handle.close()
        configuration = self.configuration or asdict(Parameters())
        self.report = assess(self.rows, self.odometry, self.gate_events, configuration, self.sensor_frames)
        if error:
            self.report["passed"] = False
            self.report["error"] = error
        share = Path(get_package_share_directory("neai_lidar_loop"))
        world = share / "worlds" / "closed_loop.sdf"
        record = {
            "schema": "neai.experiment.v1", "exported_at": datetime.now(timezone.utc).isoformat(),
            "experiment": {"id": "ros2-lidar-lif-closed-loop", "title": "LiDAR to LIF events to Gazebo motion", "kind": "ros2-gazebo-closed-loop"},
            "provenance": {"book": "Introduction to Neuromorphic Embodied AI",
                           "repository": "https://github.com/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI",
                           "source_commit": os.environ.get("NEAI_SOURCE_COMMIT") or os.environ.get("GITHUB_SHA"),
                           "python": platform.python_version(), "ros_distro": os.environ.get("ROS_DISTRO"),
                           "software_manifest": "software-versions.txt", "world_sha256": hashlib.sha256(world.read_bytes()).hexdigest()},
            "configuration": {"model": self.configuration, "world": "closed_loop.sdf", "random_noise": False},
            "protocol": {"clock": "ROS simulation time from Gazebo /clock", "duration_s": self.duration,
                         "outage_at_s": self.outage_at, "outage_duration_s": self.outage_duration,
                         "forward_sample": "single LaserScan ray nearest angle zero; no substitute for a missing center ray",
                         "reset": "fresh Gazebo world, robot pose, neuron, rolling event buffer and ROS nodes for every run"},
            "state": {"completed": error is None, "validation_passed": self.report["passed"]},
            "results": {"validation": self.report, "telemetry": self.rows, "odometry": self.odometry,
                        "artifacts": ["telemetry.csv", "validation.json", "launch.log", "validation.log", "software-versions.txt"]},
            "limitations": ["A deterministic reactive avoidance controller, with no synaptic learning or camera/IMU input.",
                            "Motion is measured by Gazebo DiffDrive odometry; it is not an independent motion-capture ground truth.",
                            "The single forward ray does not establish complete collision avoidance in arbitrary environments."],
        }
        (self.output / "validation.json").write_text(json.dumps(clean(self.report), indent=2) + "\n")
        (self.output / "experiment.json").write_text(json.dumps(clean(record), indent=2) + "\n")
        self.get_logger().info(json.dumps(clean(self.report), sort_keys=True))


def main(args=None):
    rclpy.init(args=args)
    node = Validator()
    started = time.monotonic()
    try:
        while rclpy.ok() and not node.finished:
            rclpy.spin_once(node, timeout_sec=.1)
            if time.monotonic() - started > 180:
                node.finish("Timed out waiting for simulation telemetry or completion.")
    except KeyboardInterrupt:
        node.finish("Validation interrupted.")
    finally:
        if not node.finished:
            node.finish("ROS stopped before validation completed.")
        success = node.report["passed"]
        node.destroy_node()
        rclpy.try_shutdown()
    raise SystemExit(0 if success else 1)
