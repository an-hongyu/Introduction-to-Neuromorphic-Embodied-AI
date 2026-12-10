"""Export matched rat spike counts and simulated LiDAR occupancy for Section 10.6."""

import argparse
import base64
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


def export(path, wall_band=False):
    session, unit = ("11207-10070501", 0) if wall_band else ("10073-17010302", 6)
    with h5py.File(path, "r") as nwb:
        led = nwb["processing/behavior/Position/SpatialSeriesLED1"]
        t = led["timestamps"][:]
        position_cm = led["data"][:] * float(led["data"].attrs["conversion"]) * 100
        units = nwb["units"]
        row, = np.flatnonzero(units["id"][:] == unit)
        ends = units["spike_times_index"][:]
        spikes = units["spike_times"][int(ends[row - 1]) if row else 0:int(ends[row])]
    if wall_band:
        # Rotate the recorded east wall to the lab's lower edge, without changing distances.
        position_cm = np.column_stack((position_cm[:, 1], -position_cm[:, 0]))
    split = int(0.6 * len(t))
    edges = np.arange(0, 101, 10)
    summary = {
        "session": session,
        "unit": unit,
        "wall": "south",
        "distance_edges_cm": edges.tolist(),
        "min_occupancy_s": 5,
        "calibration": summarize(t[:split], position_cm[:split], spikes, edges),
        "validation": summarize(t[split:], position_cm[split:], spikes, edges),
    }
    # Fixed-rate LED samples and the interval containing each spike. Keep all
    # intervals; quantize positions to 0.01 cm for the browser replay.
    dt = np.diff(t)
    if not np.allclose(dt, 0.02) or not np.all(np.isfinite(position_cm)):
        raise ValueError(f"Expected the continuous 50 Hz session {session}")
    positions = np.rint(position_cm * 100).astype(np.int16)
    interval = np.searchsorted(t, spikes, side="right") - 1
    interval = interval[(interval >= 0) & (interval < len(dt))]
    replay = {
        "step_ms": 20,
        "split": split,
        "sample_count": len(positions),
        "xy": encode_deltas(np.diff(positions, axis=0, prepend=[[0, 0]]).ravel()),
        "spikes": encode_deltas(np.diff(interval, prepend=0)),
    }
    return summary, replay, positions / 100, interval


def encode_deltas(deltas):
    data = bytearray()
    for delta in deltas:
        value = 2 * int(delta) if delta >= 0 else -2 * int(delta) - 1
        while value >= 128:
            data.append(128 | (value & 127))
            value >>= 7
        data.append(value)
    return base64.b64encode(data).decode("ascii")


def draw_rat_figure(positions, intervals, step_ms, output):
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap

    bins = np.arange(-50, 51, 10)
    spikes = positions[intervals]
    occupancy = np.histogram2d(*positions[:-1].T, bins=bins)[0] * step_ms / 1000
    counts = np.histogram2d(*spikes.T, bins=bins)[0]
    rate = np.divide(counts, occupancy, out=np.full_like(occupancy, np.nan), where=occupancy >= 1)
    colors = ["#edf6f9", "#83bfd0", "#276996", "#192e58"]
    cmap = LinearSegmentedColormap.from_list("spatial-firing", colors)
    cmap.set_bad("#e1e6ec")
    fig, (path_ax, rate_ax) = plt.subplots(1, 2, figsize=(7.3, 3.7), layout="constrained")
    path_ax.plot(*positions.T, color="#768699", alpha=.27, lw=.46)
    path_ax.scatter(*spikes.T, color="#a63d25", alpha=.63, s=2.5, linewidths=0)
    path_ax.set_title("Tracked path and real spikes", loc="left", fontsize=11)
    im = rate_ax.imshow(rate.T, origin="lower", extent=(-50, 50, -50, 50), cmap=cmap, vmin=0, vmax=16)
    rate_ax.set_title("Spatial firing rate", loc="left", fontsize=11)
    fig.colorbar(im, ax=rate_ax, label="Spikes/s (Hz)", ticks=[0, 4, 8, 12, 16], shrink=.78)
    for axis in (path_ax, rate_ax):
        axis.set(xlim=(-50, 50), ylim=(-50, 50), aspect="equal", xlabel="x (cm)",
                 xticks=[-50, 0, 50], yticks=[-50, 0, 50])
        axis.spines["bottom"].set(color="#0b6371", linewidth=2)
    path_ax.set_ylabel("y (cm)")
    print(f"Rat map: {len(intervals)} spikes, {np.isfinite(rate).sum()} tiles, peak {np.nanmax(rate):.2f} Hz")
    fig.savefig(output, dpi=160)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("nwb", type=Path, help="Sargolini DANDI 000582 NWB session")
    parser.add_argument("output", nargs="?", type=Path)
    parser.add_argument("--wall-band", action="store_true", help="Use session 11207-10070501 unit 0")
    parser.add_argument("--figure", type=Path, help="Render a rat-only figure to this path")
    args = parser.parse_args()
    summary, replay, positions, intervals = export(args.nwb, args.wall_band)
    asset_suffix = "wall-data" if args.wall_band else "data"
    output = args.output or ROOT / f"assets/border-calibration-{asset_suffix}.js"
    prefix = "borderWall" if args.wall_band else "borderCell"
    output.write_text(
        "// Generated from DANDI 000582 by tools/build_border_calibration_data.py.\n"
        f"const {prefix}Recording = {json.dumps(summary)};\n"
        f"const {prefix}Replay = {json.dumps(replay, separators=(',', ':'))};\n",
        encoding="utf-8",
    )
    figure = args.figure
    if figure is None and not args.wall_band:
        figure = ROOT / "assets/animal-navigation/border-rat-spatial.webp"
    if figure:
        draw_rat_figure(positions, intervals, replay["step_ms"], figure)
