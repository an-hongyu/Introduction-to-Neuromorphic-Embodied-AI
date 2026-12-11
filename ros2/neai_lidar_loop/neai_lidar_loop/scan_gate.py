"""Forward real sensor messages; SetBool can simulate a transport outage."""
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from std_srvs.srv import SetBool


class ScanGate(Node):
    def __init__(self):
        super().__init__("scan_gate")
        self.enabled = True
        self.output = self.create_publisher(LaserScan, "/scan", qos_profile_sensor_data)
        self.create_subscription(LaserScan, "/scan_raw", self.forward, qos_profile_sensor_data)
        self.create_service(SetBool, "/scan_gate/enabled", self.set_enabled)

    def forward(self, message):
        if self.enabled:
            self.output.publish(message)

    def set_enabled(self, request, response):
        self.enabled = request.data
        response.success = True
        response.message = "forwarding" if self.enabled else "dropping sensor messages"
        return response


def main(args=None):
    rclpy.init(args=args)
    node = ScanGate()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
