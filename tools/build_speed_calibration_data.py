"""Export speed-tuning bins and a synchronized rat-trajectory teaching replay.

The optional replay and ZIP contain measured positions and recorded spikes, not
camera footage.  The example MEC unit has no speed-cell classification here.
"""

import argparse
import csv
import hashlib
from io import StringIO
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import h5py
import numpy as np
from scipy.ndimage import gaussian_filter1d

from build_animal_calibration_figures import nwb_unit, sample_indices


def prepare_trajectory(timestamps, positions_cm):
    """Smooth within finite, continuous runs without bridging tracking gaps."""
    finite = np.isfinite(positions_cm).all(axis=1)
    intervals = np.diff(timestamps)
    typical = np.median(intervals[intervals > 0])
    connected = (intervals > 0) & (intervals <= 1.5 * typical)
    connected &= finite[:-1] & finite[1:]
    smoothed = np.full_like(positions_cm, np.nan)
    # Each block calls this independently, including its boundary conditions.
    starts = np.flatnonzero(finite & np.r_[True, ~connected])
    stops = np.flatnonzero(finite & np.r_[~connected, True]) + 1
    for start, stop in zip(starts, stops):
        smoothed[start:stop] = gaussian_filter1d(
            positions_cm[start:stop], sigma=5, axis=0, mode="nearest"
        )
    return smoothed


def interval_data(timestamps, positions_cm, spikes):
    smoothed = prepare_trajectory(timestamps, positions_cm)
    valid, durations, spike_intervals = sample_indices(timestamps, smoothed, spikes)
    speeds = np.divide(np.linalg.norm(np.diff(smoothed, axis=0), axis=1), durations,
                       out=np.full(len(durations), np.nan), where=valid)
    return smoothed, valid, durations, speeds, spike_intervals


def summarize(timestamps, positions_cm, spikes, edges):
    _, valid, durations, speeds, spike_intervals = interval_data(timestamps, positions_cm, spikes)
    return {
        "occupancy_s": np.histogram(speeds[valid], edges, weights=durations[valid])[0].round(6).tolist(),
        "spikes": np.histogram(speeds[spike_intervals], edges)[0].tolist(),
    }


def read_recording(nwb_path):
    with h5py.File(nwb_path, "r") as nwb:
        track = nwb["processing/behavior/Position/SpatialSeriesLED1"]
        timestamps = track["timestamps"][:]
        positions_cm = track["data"][:] * float(track["data"].attrs["conversion"]) * 100
        units = nwb["units"]
        row, = np.flatnonzero(units["id"][:] == 0)
        spikes = nwb_unit(units, row)
    if len(timestamps) != 30_000 or not np.isclose(timestamps[-1], 599.98):
        raise ValueError("Expected DANDI 000582 session 10073-17010302 (30,000 tracking samples)")
    return timestamps, positions_cm, spikes


def export(nwb_path):
    timestamps, positions_cm, spikes = read_recording(nwb_path)
    edges = np.arange(0, 51, 5)
    split = int(len(timestamps) * 0.6)
    return {
        "session": "10073-17010302",
        "unit": 0,
        "speed_edges_cm_s": edges.tolist(),
        "min_occupancy_s": 5,
        "calibration": summarize(timestamps[:split], positions_cm[:split], spikes, edges),
        "validation": summarize(timestamps[split:], positions_cm[split:], spikes, edges),
    }


def finite_list(values, precision=6):
    return [round(float(value), precision) if np.isfinite(value) else None for value in values]


def replay_block(label, timestamps, positions_cm, spikes):
    smoothed, valid, durations, speeds, _ = interval_data(timestamps, positions_cm, spikes)
    indices = np.searchsorted(timestamps, spikes, side="right") - 1
    in_range = (indices >= 0) & (indices < len(valid))
    selected_spikes = spikes[in_range][valid[indices[in_range]]]
    return {
        "label": label,
        "sourceStartS": round(float(timestamps[0]), 6),
        "times": finite_list(timestamps - timestamps[0]),
        "x_cm": finite_list(smoothed[:, 0]),
        "y_cm": finite_list(smoothed[:, 1]),
        "speed_cm_s": finite_list(speeds),
        "valid": valid.tolist(),
        "spikes_s": finite_list(selected_spikes - timestamps[0], 9),
        "summary": {
            "sample_count": len(timestamps),
            "valid_interval_count": int(valid.sum()),
            "duration_s": round(float(timestamps[-1] - timestamps[0]), 6),
            "recorded_spike_count": len(selected_spikes),
            "time_above_50_cm_s": round(float(durations[valid & (speeds > 50)].sum()), 6),
        },
    }


def export_replay(nwb_path):
    timestamps, positions_cm, spikes = read_recording(nwb_path)
    split = int(len(timestamps) * 0.6)
    with Path(nwb_path).open("rb") as source_file:
        sha256 = hashlib.file_digest(source_file, "sha256").hexdigest()
    return {
        "session": "10073-17010302",
        "unit": 0,
        "unit_name": "t1c1",
        "source": {
            "authors": "F. Sargolini and colleagues",
            "publication": "https://doi.org/10.1126/science.1125572",
            "archive": "https://dandiarchive.org/dandiset/000582/0.251111.2151",
            "asset": "https://api.dandiarchive.org/api/assets/2b9e441b-56bc-4be2-893e-0e02d22d239d/download/",
            "sha256": sha256,
        },
        "license": "CC-BY-4.0",
        "license_url": "https://creativecommons.org/licenses/by/4.0/",
        "classification": "Example MEC unit; no speed-cell classification is assigned in this teaching extract.",
        "bounds_cm": {"xmin": -50, "xmax": 50, "ymin": -50, "ymax": 50},
        "sample_rate_hz": 50,
        "preprocessing": {
            "position": "First tracking LED, calibrated using the NWB conversion factor (0.01 m per stored unit).",
            "smoothing": "Gaussian sigma=5 samples (0.10 s), mode=nearest, applied separately to each block and each continuous finite run.",
            "speed": "Euclidean displacement of smoothed XY divided by the actual interval duration, in cm/s; interval i covers [times[i], times[i+1]).",
            "spikes": "Recorded timestamps retained only in valid half-open tracking intervals; spike locations use the preceding tracking sample.",
            "split": "First 18,000 samples calibrate; last 12,000 validate. The 0.02 s interval spanning the split is omitted.",
            "display": "Replay retains speeds above the static tuning curve's 0–50 cm/s range; these are extrapolation for that fit.",
            "causality": "Centered Gaussian smoothing is offline and is not a causal robot velocity estimator.",
        },
        "blocks": [
            replay_block("Calibration", timestamps[:split], positions_cm[:split], spikes),
            replay_block("Validation", timestamps[split:], positions_cm[split:], spikes),
        ],
    }


def csv_text(rows):
    buffer = StringIO(newline="")
    csv.writer(buffer).writerows(rows)
    return buffer.getvalue()


def write_archive(path, replay, bins):
    """Write deterministic CSV extracts and enough provenance to rebuild them."""
    files = {
        "metadata.json": json.dumps({k: v for k, v in replay.items() if k != "blocks"}, indent=2) + "\n",
        "speed-tuning-bins.json": json.dumps(bins, indent=2) + "\n",
        "README.txt": (
            "Sargolini MEC unit 0 (t1c1), session 10073-17010302\n"
            "Derived teaching extract, CC BY 4.0. Attribute F. Sargolini and colleagues;\n"
            "the source DOI, pinned DANDI version, original asset, SHA-256 and processing\n"
            "description are recorded in metadata.json. The original session describes\n"
            "a rat in a 1 x 1 m enclosure; stored positions are calibrated with the\n"
            "NWB conversion attribute. The displayed origin is the source origin.\n\n"
            "This is tracking-data reconstruction, not original camera footage.\n"
            "This example unit is NOT classified as a speed cell in this extract.\n\n"
            "Each track CSV includes independently smoothed LED1 coordinates and speed.\n"
            "Speed and validity in row i describe [t_i, t_(i+1)); the final sample has no\n"
            "following interval. Missing/invalid intervals must not be connected.\n"
            "This source recording has no missing samples. The split-crossing 20 ms\n"
            "interval is omitted. Centered smoothing is offline, not causal odometry.\n\n"
            "Spike CSVs retain recorded timestamps, not synthetic spikes. Their sample\n"
            "index and XY location use the preceding valid tracking sample.\n"
            "The replay includes all valid speeds. Binned tuning summaries use only\n"
            "0–50 cm/s and mask rate bins with less than 5 s occupancy in each block.\n\n"
            "Rebuild from the original NWB with:\n"
            "python tools/build_speed_calibration_data.py recording.nwb \\\n"
            "  --replay assets/speed-replay-data.js \\\n"
            "  --archive assets/animal-navigation/sargolini-speed-replay.zip\n"
            "Code: https://github.com/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI/"
            "blob/main/tools/build_speed_calibration_data.py\n"
        ),
    }
    for block in replay["blocks"]:
        name = block["label"].lower()
        times = block["times"]
        source_start = block["sourceStartS"]
        rows = [["source_time_s", "replay_time_s", "x_cm", "y_cm", "speed_cm_s", "interval_valid", "interval_duration_s"]]
        for i, time in enumerate(times):
            has_interval = i < len(times) - 1
            rows.append([
                round(source_start + time, 6), time, block["x_cm"][i], block["y_cm"][i],
                block["speed_cm_s"][i] if has_interval else "",
                int(block["valid"][i]) if has_interval else 0,
                round(times[i + 1] - time, 6) if has_interval else "",
            ])
        files[f"{name}-track.csv"] = csv_text(rows)
        rows = [["source_spike_time_s", "replay_spike_time_s", "preceding_sample_index", "x_cm", "y_cm"]]
        for spike in block["spikes_s"]:
            i = int(np.searchsorted(times, spike, side="right") - 1)
            rows.append([round(source_start + spike, 9), spike, i, block["x_cm"][i], block["y_cm"][i]])
        files[f"{name}-spikes.csv"] = csv_text(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(path, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for name, content in files.items():
            member = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            member.compress_type = ZIP_DEFLATED
            member.external_attr = 0o644 << 16
            archive.writestr(member, content.encode("utf-8"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("nwb", type=Path, help="DANDI 000582 session 10073-17010302 NWB file")
    parser.add_argument("output", nargs="?", type=Path, default=Path("assets/speed-calibration-data.js"))
    parser.add_argument("--replay", type=Path, help="Optional synchronized JavaScript replay output")
    parser.add_argument("--archive", type=Path, help="Optional ZIP of tracking and recorded spikes as CSV")
    args = parser.parse_args()
    bins = export(args.nwb)
    data = json.dumps(bins, separators=(", ", ": "))
    args.output.write_text(f"// Generated by tools/build_speed_calibration_data.py from DANDI 000582.\n"
                           f"const speedCellRecording = {data};\n", encoding="utf-8")
    if args.replay or args.archive:
        replay = export_replay(args.nwb)
        if args.replay:
            args.replay.write_text(
                "// Measured tracking and recorded spikes, not camera footage.\n"
                "// Generated by tools/build_speed_calibration_data.py; attribution in SpeedReplayData.source.\n"
                f"const SpeedReplayData = {json.dumps(replay, separators=(',', ':'), allow_nan=False)};\n",
                encoding="utf-8",
            )
        if args.archive:
            write_archive(args.archive, replay, bins)
