"""Export matched rat spike counts and simulated LiDAR occupancy for Section 10.6."""

import argparse
import json
from pathlib import Path
import subprocess

import h5py
import numpy as np
from scipy.ndimage import gaussian_filter1d

ROOT = Path(__file__).resolve().parents[1]
RAY_CAST = """
const fs = require('node:fs');
const lidar = require(process.argv[1]);
const distance = JSON.parse(fs.readFileSync(0, 'utf8')).map(([xCm, yCm]) => {
  // Convert the 1 m rat arena to the Chapter 7 simulator's 4 m square.
  const x = xCm / 25, y = yCm / 25;
  const hits = lidar.scan('square', x, y, 0);
  return lidar.estimateWallDistance('square', 'south', x, y, hits) * 25;
});
process.stdout.write(JSON.stringify(distance));
"""


def summarize(t, position_cm, spikes, edges):
    xy = gaussian_filter1d(position_cm, sigma=5, axis=0, mode="nearest")
    durations = np.diff(t)
    valid = (durations > 0) & (durations <= 1.5 * np.median(durations))
    interval = np.searchsorted(t, spikes, side="right") - 1
    interval = interval[(interval >= 0) & (interval < len(durations))]
    result = subprocess.run(
        ["node", "-e", RAY_CAST, str(ROOT / "assets/border-cell-model.js")],
        input=json.dumps(xy[:-1].tolist()), capture_output=True, text=True, check=True,
    )
    distance = np.array(json.loads(result.stdout), dtype=float).round(6)
    valid &= np.isfinite(distance)
    return {
        "occupancy_s": np.histogram(distance[valid], edges, weights=durations[valid])[0].round(6).tolist(),
        "spikes": np.histogram(distance[interval[valid[interval]]], edges)[0].tolist(),
    }


def export(path):
    with h5py.File(path, "r") as nwb:
        led = nwb["processing/behavior/Position/SpatialSeriesLED1"]
        t = led["timestamps"][:]
        position_cm = led["data"][:] * float(led["data"].attrs["conversion"]) * 100
        units = nwb["units"]
        row, = np.flatnonzero(units["id"][:] == 6)
        ends = units["spike_times_index"][:]
        spikes = units["spike_times"][int(ends[row - 1]) if row else 0:int(ends[row])]
    split = int(0.6 * len(t))
    edges = np.arange(0, 101, 10)
    return {
        "session": "10073-17010302",
        "unit": 6,
        "wall": "south",
        "distance_edges_cm": edges.tolist(),
        "min_occupancy_s": 5,
        "calibration": summarize(t[:split], position_cm[:split], spikes, edges),
        "validation": summarize(t[split:], position_cm[split:], spikes, edges),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("nwb", type=Path, help="Sargolini DANDI 000582 session 10073-17010302")
    parser.add_argument("output", nargs="?", type=Path,
                        default=ROOT / "assets/border-calibration-data.js")
    args = parser.parse_args()
    args.output.write_text(
        "// Generated from DANDI 000582 by tools/build_border_calibration_data.py.\n"
        f"const borderCellRecording = {json.dumps(export(args.nwb))};\n",
        encoding="utf-8",
    )
