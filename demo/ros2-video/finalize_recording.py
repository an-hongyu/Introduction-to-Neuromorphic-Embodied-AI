"""Link camera evidence to the unchanged validator's actual run and source."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("repository")
    parser.add_argument("output")
    args = parser.parse_args()
    repository, output = Path(args.repository).resolve(), Path(args.output).resolve()
    manifest = json.loads((output / "recording-provenance.json").read_text())
    camera_path, experiment_path = output / "camera-recording.json", output / "experiment.json"
    camera = json.loads(camera_path.read_text()) if camera_path.exists() else {}
    experiment = json.loads(experiment_path.read_text()) if experiment_path.exists() else {}
    video = output / "gazebo-camera.mp4"
    probe = {}
    if video.exists():
        result = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
                                 "-show_entries", "stream=nb_read_frames,width,height,avg_frame_rate:format=duration",
                                 "-of", "json", str(video)], check=True, text=True, capture_output=True)
        probe = json.loads(result.stdout)
    streams = probe.get("streams", [])
    provenance = experiment.get("provenance", {})
    validation = experiment.get("results", {}).get("validation", {})
    checks = {
        "source_files_unchanged": all(digest(repository / path) == expected for path, expected in manifest["source_file_sha256"].items()),
        "validator_passed": validation.get("passed") is True,
        "camera_capture_passed": camera.get("capture_quality_passed") is True,
        "video_decodes_all_recorded_frames": bool(streams) and int(streams[0].get("nb_read_frames", 0)) == camera.get("frame_count"),
        "actual_world_hash_matches_validator": provenance.get("world_sha256") == manifest["camera_world_sha256"] == digest(output / "runtime" / "closed_loop.sdf"),
        "recorded_source_matches_checkout": provenance.get("source_commit") == manifest["recording_branch_commit"],
        "camera_manifest_matches_run": camera.get("recording_branch_commit") == manifest["recording_branch_commit"] and camera.get("camera_world_sha256") == provenance.get("world_sha256"),
    }
    if experiment:
        provenance.update({"base_textbook_commit": manifest["base_textbook_commit"],
                           "recording_branch_commit": manifest["recording_branch_commit"],
                           "base_world_sha256": manifest["base_world_sha256"],
                           "camera_world_sha256": manifest["camera_world_sha256"],
                           "camera_recording": "camera-recording.json"})
        experiment["results"]["camera_video"] = "gazebo-camera.mp4"
        experiment["results"]["camera_frame_timestamps"] = "camera-frames.csv"
        experiment_path.write_text(json.dumps(experiment, indent=2) + "\n")
    summary = {"passed": all(checks.values()), "checks": checks,
               "base_textbook_commit": manifest["base_textbook_commit"],
               "recording_branch_commit": manifest["recording_branch_commit"],
               "base_world_sha256": manifest["base_world_sha256"],
               "camera_world_sha256": manifest["camera_world_sha256"],
               "video_sha256": digest(video) if video.exists() else None,
               "frame_csv_sha256": digest(output / "camera-frames.csv") if (output / "camera-frames.csv").exists() else None,
               "video_probe": probe, "camera": camera, "validation": validation}
    (output / "video-run-summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, sort_keys=True), flush=True)
    raise SystemExit(0 if summary["passed"] else 1)


if __name__ == "__main__":
    main()
