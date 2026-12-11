"""ROS wrapper: only LaserScan and the simulation clock reach the encoder."""
from dataclasses import asdict
import json

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from std_msgs.msg import String

from .model import ClosedLoop, Parameters, forward_range


class NeuralController(Node):
    def __init__(self):
        super().__init__("neural_controller")
        values = {}
        for name, default in asdict(Parameters()).items():
            values[name] = self.declare_parameter(name, default).value
        self.model = ClosedLoop(Parameters(**values))
        self.commands = self.create_publisher(Twist, "/cmd_vel", 10)
        self.telemetry = self.create_publisher(String, "/neural_state", 10)
        self.create_subscription(LaserScan, "/scan", self.scan, qos_profile_sensor_data)
        self.create_timer(0.01, self.update)

    def scan(self, message):
        value = forward_range(message.ranges, message.angle_min, message.angle_increment,
                              max(message.range_min, self.model.p.range_min_m),
                              min(message.range_max, self.model.p.range_max_m))
        stamp = message.header.stamp.sec + message.header.stamp.nanosec * 1e-9
        self.model.receive_range(value, stamp)

    def update(self):
        state = self.model.advance(self.get_clock().now().nanoseconds * 1e-9)
        command = Twist()
        command.linear.x = state["cmd_linear_mps"]
        command.angular.z = state["cmd_angular_rps"]
        self.commands.publish(command)
        state["configuration"] = asdict(self.model.p)
        self.telemetry.publish(String(data=json.dumps(state, allow_nan=False)))


def main(args=None):
    rclpy.init(args=args)
    node = NeuralController()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass
    finally:
        if rclpy.ok():
            node.commands.publish(Twist())
        node.destroy_node()
        rclpy.try_shutdown()
