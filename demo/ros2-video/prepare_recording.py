"""Create a camera-only runtime world without modifying textbook source files."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

BASE_COMMIT = "51b4d23e78bb825599a75991da06ddd22dc5d116"
CAMERA_TOPIC = "/recording/overhead/image"
BASELINE_HASHES = {
    "worlds/closed_loop.sdf": "01533e5f24f7aaa912ce617354bf6222e4509a011a09a569f78e4f18fea73aae",
    "neai_lidar_loop/model.py": "af01cab44e85277b579083973d90c7dc3761de794afe6a3056c5ac49f0479431",
    "neai_lidar_loop/controller.py": "0b1f20a745da4ffcb9e9c308c8478eb09889897dbf7815381e3a0dd2aee91967",
    "neai_lidar_loop/validate.py": "4eb290c99b0bc24741f9d0c58c7df7ed2d4cccefc4eb222c1510723b58c8f857",
    "neai_lidar_loop/validation.py": "4770d6f790790833b056e03ab90f2789147530020801a433c7b92b2991ba5a6c",
    "neai_lidar_loop/scan_gate.py": "ab62739ad53f6249bceb40d735bc849726738fa0f1ea9116b6f99633fbedfd47",
}
CAMERA_XML = """
    <!-- Recording-only observer: no collision, no motor or controller input. -->
    <model name="recording_overhead_camera">
      <static>true</static>
      <pose>1 0 8 0 1.5707963267948966 0</pose>
      <link name="camera_link">
        <sensor name="overhead_camera" type="camera">
          <topic>/recording/overhead/image</topic>
          <update_rate>10</update_rate><always_on>true</always_on>
          <visualize>false</visualize>
          <camera>
            <horizontal_fov>0.9</horizontal_fov>
            <image><width>960</width><height>960</height><format>R8G8B8</format></image>
            <clip><near>0.1</near><far>30</far></clip>
          </camera>
        </sensor>
      </link>
    </model>
"""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("repository")
    parser.add_argument("output")
    args = parser.parse_args()
    repository, output = Path(args.repository).resolve(), Path(args.output).resolve()
    runtime = output / "runtime"
    runtime.mkdir(parents=True, exist_ok=True)
    package = repository / "ros2" / "neai_lidar_loop"
    for relative, expected in BASELINE_HASHES.items():
        if digest((package / relative).read_bytes()) != expected:
            raise AssertionError(f"Source differs from the released baseline: {relative}")
    original = (package / "worlds" / "closed_loop.sdf").read_bytes()
    source = original.decode("utf-8")
    if source.count("</world>") != 1:
        raise ValueError("Expected exactly one source world.")
    root = ET.fromstring(source)
    if root.find("world").get("name") != "neai_closed_loop":
        raise ValueError("Unexpected world name.")
    modified = source.replace("</world>", CAMERA_XML + "  </world>")
    modified_root = ET.fromstring(modified)
    observer = modified_root.find("world/model[@name='recording_overhead_camera']")
    modified_root.find("world").remove(observer)
    if ET.canonicalize(ET.tostring(root, encoding="unicode"), strip_text=True) != ET.canonicalize(ET.tostring(modified_root, encoding="unicode"), strip_text=True):
        raise AssertionError("Existing world elements changed.")
    (runtime / "base-world.sdf").write_bytes(original)
    (runtime / "closed_loop.sdf").write_text(modified, encoding="utf-8")
    bridge = (package / "config" / "bridge.yaml").read_text(encoding="utf-8")
    bridge += "\n- ros_topic_name: /recording/overhead/image\n  gz_topic_name: /recording/overhead/image\n  ros_type_name: sensor_msgs/msg/Image\n  gz_type_name: gz.msgs.Image\n  direction: GZ_TO_ROS\n  qos_profile: SENSOR_DATA\n  frame_id: recording_camera_optical\n"
    (runtime / "bridge.yaml").write_text(bridge, encoding="utf-8")
    revision = os.environ.get("NEAI_SOURCE_COMMIT") or os.environ.get("GITHUB_SHA")
    if not revision:
        revision = subprocess.check_output(["git", "-C", str(repository), "rev-parse", "HEAD"], text=True).strip()
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("A complete source commit SHA is required for recording provenance.")
    source_hashes = {str(path.relative_to(repository)): digest(path.read_bytes()) for path in (
        package / "worlds" / "closed_loop.sdf", package / "neai_lidar_loop" / "model.py",
        package / "neai_lidar_loop" / "controller.py", package / "neai_lidar_loop" / "validate.py",
        package / "neai_lidar_loop" / "validation.py", package / "neai_lidar_loop" / "scan_gate.py")}
    manifest = {
        "schema": "neai.gazebo-video-provenance.v1",
        "base_textbook_commit": BASE_COMMIT, "recording_branch_commit": revision,
        "base_world_sha256": digest(original), "camera_world_sha256": digest(modified.encode("utf-8")),
        "source_file_sha256": source_hashes, "source_matches_released_baseline": True,
        "existing_world_elements_unchanged": True,
        "source": "Actual Gazebo Harmonic camera sensor frames, bridged to ROS sensor_msgs/Image",
        "camera": {"topic": CAMERA_TOPIC, "position_xyz_m": [1, 0, 8], "rpy_rad": [0, 1.5707963267948966, 0],
                   "width": 960, "height": 960, "rate_hz": 10, "horizontal_fov_rad": .9},
        "changes": ["One static observer camera with no collision or controller input", "One additional image bridge"],
        "startup": "Camera subscriber and controller/validator nodes become ready while Gazebo is paused, then the world is unpaused.",
    }
    (output / "recording-provenance.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, sort_keys=True))


if __name__ == "__main__":
    main()
