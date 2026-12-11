"""Launch a recording-only world copy with unchanged installed ROS executables."""
import os
from pathlib import Path

from launch import LaunchDescription, LaunchService
from launch.actions import ExecuteProcess
from launch_ros.actions import Node


def main():
    runtime = Path(os.environ["NEAI_RECORDING_RUNTIME"])
    world = Path(os.environ["NEAI_RECORDING_WORLD"])
    description = LaunchDescription([
        # Omit -r so all subscriptions can connect before physics starts.
        ExecuteProcess(cmd=["gz", "sim", "-s", "-v", "3", "--headless-rendering", str(world)], output="screen"),
        Node(package="ros_gz_bridge", executable="parameter_bridge", name="gazebo_bridge",
             parameters=[{"config_file": str(runtime / "bridge.yaml")}], output="screen"),
        Node(package="neai_lidar_loop", executable="scan_gate", parameters=[{"use_sim_time": True}], output="screen"),
        Node(package="neai_lidar_loop", executable="neural_controller", parameters=[{"use_sim_time": True}], output="screen"),
    ])
    service = LaunchService()
    service.include_launch_description(description)
    raise SystemExit(service.run())


if __name__ == "__main__":
    main()
