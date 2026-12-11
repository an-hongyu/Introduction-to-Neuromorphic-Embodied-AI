"""Capture actual Gazebo ROS Image messages and retain their simulation stamps."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil
import signal
import subprocess
import time

from PIL import Image as PILImage
from PIL import ImageStat
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image as ROSImage

TOPIC = "/recording/overhead/image"
FPS = 10
FIELDS = ["frame_index", "video_time_s", "camera_stamp_sec", "camera_stamp_nanosec", "camera_time_s",
          "width", "height", "encoding", "rgb_sha256"]


def decode_image(message):
    formats = {"rgb8": ("RGB", "RGB"), "bgr8": ("RGB", "BGR"),
               "rgba8": ("RGBA", "RGBA"), "bgra8": ("RGBA", "BGRA"), "mono8": ("L", "L")}
    if message.encoding.lower() not in formats:
        raise ValueError(f"Unsupported real camera encoding: {message.encoding}")
    mode, raw_mode = formats[message.encoding.lower()]
    return PILImage.frombytes(mode, (message.width, message.height), bytes(message.data),
                             "raw", raw_mode, message.step, 1).convert("RGB")


class CameraRecorder(Node):
    def __init__(self, output):
        super().__init__("recording_camera_recorder")
        self.output = output
        self.frames = output / "camera-frames"
        self.frames.mkdir(parents=True, exist_ok=True)
        self.rows, self.stamps_ns, self.unique_hashes = [], [], set()
        self.ignored_nonmonotonic = 0
        self.max_pixel_variance = 0.0
        self.error = None
        self.csv_handle = (output / "camera-frames.csv").open("w", newline="", encoding="utf-8")
        self.writer = csv.DictWriter(self.csv_handle, FIELDS, lineterminator="\n")
        self.writer.writeheader()
        self.create_subscription(ROSImage, TOPIC, self.capture, qos_profile_sensor_data)
        (output / "camera-recorder-ready").write_text("Subscriber created; Gazebo remains paused until connected.\n")

    def capture(self, message):
        if self.error:
            return
        try:
            stamp_ns = int(message.header.stamp.sec) * 1_000_000_000 + int(message.header.stamp.nanosec)
            if self.stamps_ns and stamp_ns <= self.stamps_ns[-1]:
                self.ignored_nonmonotonic += 1
                return
            frame = decode_image(message)
            index = len(self.rows)
            frame.save(self.frames / f"frame-{index:06d}.png", compress_level=1)
            rgb_hash = hashlib.sha256(frame.tobytes()).hexdigest()
            if index % 25 == 0:
                self.max_pixel_variance = max(self.max_pixel_variance, max(ImageStat.Stat(frame).var))
            row = {"frame_index": index, "video_time_s": f"{index / FPS:.6f}",
                   "camera_stamp_sec": int(message.header.stamp.sec),
                   "camera_stamp_nanosec": int(message.header.stamp.nanosec),
                   "camera_time_s": f"{stamp_ns / 1e9:.9f}", "width": message.width,
                   "height": message.height, "encoding": message.encoding, "rgb_sha256": rgb_hash}
            self.rows.append(row)
            self.stamps_ns.append(stamp_ns)
            self.unique_hashes.add(rgb_hash)
            self.writer.writerow(row)
        except Exception as error:
            self.error = repr(error)
            self.get_logger().error(self.error)

    def finish(self):
        self.csv_handle.close()
        count = len(self.rows)
        encoded, encode_error = False, None
        if count:
            shutil.copyfile(self.frames / "frame-000000.png", self.output / "camera-first.png")
            shutil.copyfile(self.frames / f"frame-{count - 1:06d}.png", self.output / "camera-last.png")
            command = ["ffmpeg", "-hide_banner", "-y", "-framerate", str(FPS), "-start_number", "0",
                       "-i", str(self.frames / "frame-%06d.png"), "-frames:v", str(count),
                       "-c:v", "libx264", "-threads", "2", "-preset", "veryfast", "-crf", "18",
                       "-pix_fmt", "yuv420p", "-r", str(FPS), "-fps_mode", "cfr",
                       "-movflags", "+faststart", str(self.output / "gazebo-camera.mp4")]
            try:
                with (self.output / "ffmpeg.log").open("w") as log:
                    subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=90)
                encoded = True
            except Exception as error:
                encode_error = repr(error)
        gaps = [(b - a) / 1e9 for a, b in zip(self.stamps_ns, self.stamps_ns[1:])]
        manifest = json.loads((self.output / "recording-provenance.json").read_text())
        complete = count >= 250 and self.stamps_ns[0] / 1e9 <= 1 and self.stamps_ns[-1] / 1e9 >= 29.5
        quality = bool(encoded and complete and len(self.unique_hashes) >= 20 and self.max_pixel_variance > 1 and not self.error)
        report = {
            "schema": "neai.gazebo-camera-recording.v1", "source": manifest["source"],
            "base_textbook_commit": manifest["base_textbook_commit"],
            "recording_branch_commit": manifest["recording_branch_commit"],
            "base_world_sha256": manifest["base_world_sha256"], "camera_world_sha256": manifest["camera_world_sha256"],
            "camera": manifest["camera"], "video_file": "gazebo-camera.mp4", "fps": FPS,
            "frame_count": count, "frame_width": self.rows[0]["width"] if count else None,
            "frame_height": self.rows[0]["height"] if count else None,
            "first_camera_time_s": self.stamps_ns[0] / 1e9 if count else None,
            "last_camera_time_s": self.stamps_ns[-1] / 1e9 if count else None,
            "video_duration_s": count / FPS, "timestamp_csv": "camera-frames.csv",
            "max_camera_gap_s": max(gaps) if gaps else None,
            "missing_interval_estimate": sum(max(0, round(gap * FPS) - 1) for gap in gaps),
            "ignored_nonmonotonic_frames": self.ignored_nonmonotonic,
            "unique_rgb_frames": len(self.unique_hashes), "max_pixel_variance": self.max_pixel_variance,
            "frame_mapping": "One accepted actual Gazebo Image per encoded frame, in capture order; no invented, interpolated, or inserted duplicate frames. video_time_s=frame_index/10. Use camera_time_s for exact simulation alignment.",
            "capture_quality_passed": quality, "encoded": encoded,
            "capture_error": self.error, "encode_error": encode_error,
        }
        (self.output / "camera-recording.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report, sort_keys=True), flush=True)
        # Keep first/last lossless images; the full raw sequence is reproducible from
        # this camera run only, so retain it until the artifact selector decides.
        return quality


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output")
    args = parser.parse_args()
    output = Path(args.output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    rclpy.init(args=[])
    node = CameraRecorder(output)
    stopping = False

    def stop(_signum, _frame):
        nonlocal stopping
        stopping = True

    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)
    started = time.monotonic()
    try:
        while rclpy.ok() and not stopping and not node.error and not (output / "stop-camera-recording").exists():
            rclpy.spin_once(node, timeout_sec=.1)
            if node.count_publishers(TOPIC) > 0:
                (output / "camera-bridge-connected").touch(exist_ok=True)
            if time.monotonic() - started > 240:
                node.error = "Camera recording exceeded its 240 s wall-clock timeout."
                break
    finally:
        success = node.finish()
        node.destroy_node()
        rclpy.try_shutdown()
    raise SystemExit(0 if success else 1)


if __name__ == "__main__":
    main()
