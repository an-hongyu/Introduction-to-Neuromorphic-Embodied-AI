"""Start the actual Harmonic world, transport bridge, gate and neural node."""
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def start(context):
    share = Path(get_package_share_directory("neai_lidar_loop"))
    command = ["gz", "sim", "-r", "-v", "3"]
    if LaunchConfiguration("headless").perform(context).lower() == "true":
        command += ["-s", "--headless-rendering"]
    command += [str(share / "worlds" / "closed_loop.sdf")]
    return [
        ExecuteProcess(cmd=command, output="screen"),
        Node(package="ros_gz_bridge", executable="parameter_bridge", name="gazebo_bridge",
             parameters=[{"config_file": str(share / "config" / "bridge.yaml")}], output="screen"),
        Node(package="neai_lidar_loop", executable="scan_gate", parameters=[{"use_sim_time": True}], output="screen"),
        Node(package="neai_lidar_loop", executable="neural_controller", parameters=[{"use_sim_time": True}], output="screen"),
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("headless", default_value="true", description="Use server-only OGRE2/EGL rendering."),
        OpaqueFunction(function=start),
    ])
