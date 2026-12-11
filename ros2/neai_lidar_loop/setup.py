from glob import glob
from setuptools import find_packages, setup

package_name = "neai_lidar_loop"
setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/launch", glob("launch/*.launch.py")),
        ("share/" + package_name + "/worlds", glob("worlds/*.sdf")),
        ("share/" + package_name + "/config", glob("config/*.yaml")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Textbook maintainers",
    maintainer_email="maintainer@example.invalid",
    description="A LiDAR/LIF event-window controller with measured Gazebo odometry.",
    license="MIT",
    entry_points={"console_scripts": [
        "neural_controller = neai_lidar_loop.controller:main",
        "scan_gate = neai_lidar_loop.scan_gate:main",
        "validate_closed_loop = neai_lidar_loop.validate:main",
    ]},
)
