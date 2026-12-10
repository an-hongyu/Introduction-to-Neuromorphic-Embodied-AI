"""Build the Grid Cells lab from Gardner et al.'s CC0 Figshare archive.

Pass rat_r_day1_grid_modules_1_2_3.npz from Toroidal_topology_grid_cell_data.zip.
Requires NumPy, SciPy and Matplotlib. Keep the full source archive outside Git.
"""
import argparse
import csv
import hashlib
import io
import json
from dataclasses import dataclass
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import matplotlib
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from scipy.optimize import differential_evolution
from scipy.signal import fftconvolve
from scipy.spatial import ConvexHull

from build_bjerknes_replay import POSITION_SCALE, ROOT, encode_track

matplotlib.use("Agg")
import matplotlib.pyplot as plt

SHA = "c7e5acbdcf1f7ec9c43dd1032b2a57cda2d69fdc7d0c904a237b2dceac65e5be"
WIDTH, BINS, DT, MAX_RATE = 150, 30, .02, 15
STARTS = 7577, 8297
UNIT = 81
OUTPUT = ROOT / "assets" / "animal-navigation"


@dataclass
class Block:
    time: np.ndarray
    xy: np.ndarray
    valid: np.ndarray
    spikes: np.ndarray
    frames: np.ndarray
    spike_us: np.ndarray

    def maps(self):
        edges = np.linspace(0, WIDTH, BINS + 1)
        def histogram(xy):
            return np.histogram2d(xy[:, 1], xy[:, 0], bins=(edges, edges))[0]
        dwell = histogram(self.xy[self.valid]) * DT
        counts = histogram(self.xy[self.frames])
        return dwell, rate_map(dwell, counts)


def register_square(xy, t):
    # Estimate the wall-aligned coordinate frame from the full open-field
    # tracking hull. Retain the published 150 cm width and physical scale.
    points = xy[(t >= 7457) & (t < 14778) & np.isfinite(xy).all(axis=1)]
    hull = points[ConvexHull(points).vertices]
    def rotation(angle):
        c, s = np.cos(angle), np.sin(angle)
        return np.array([[c, -s], [s, c]])
    angles = np.deg2rad(np.arange(-45, 45.01, .25))
    angle = min(angles, key=lambda a: np.sum(np.ptp(hull @ rotation(a), axis=0) ** 2))
    rot = rotation(angle)
    boundary = hull @ rot
    center = (boundary.min(axis=0) + boundary.max(axis=0)) / 2
    return xy @ rot - center + WIDTH / 2, {
        "rotation_clockwise_deg": round(float(np.rad2deg(angle)), 2),
        "rotated_center_cm": center.tolist(), "arena_cm": WIDTH,
    }


def read_block(time, positions, spikes, start):
    frames = np.flatnonzero((time >= start) & (time < start + 720))[::2]
    clock, xy = time[frames], positions[frames]
    assert np.allclose(np.diff(clock), DT, atol=1e-6)
    speed = np.linalg.norm(np.gradient(gaussian_filter1d(xy, 4, axis=0), DT, axis=0), axis=1)
    valid = np.isfinite(xy).all(axis=1) & ((xy >= 0) & (xy <= WIDTH)).all(axis=1)
    valid &= (speed >= 2.5) & (speed <= 200)
    valid[-1] = False
    xy = np.round(xy, 2)
    spikes = spikes[(spikes >= clock[0]) & (spikes < clock[-1])]
    frames = np.searchsorted(clock, spikes, side="right") - 1
    spikes, frames = spikes[valid[frames]], frames[valid[frames]]
    fractions = (spikes - clock[frames]) / (clock[frames + 1] - clock[frames])
    event_us = frames * 20000 + np.minimum(19999, np.floor(20000 * fractions)).astype(int)
    return Block(clock, xy, valid, spikes, frames, event_us)


def smooth(values):
    return gaussian_filter(values, 1, mode="constant", truncate=3)


def rate_map(dwell, counts):
    support = smooth(dwell)
    return np.divide(smooth(counts), support, out=np.full_like(dwell, np.nan), where=dwell >= .5)


def fit(block):
    dwell, rates = block.maps()
    y, x = np.indices(dwell.shape) * 5 + 2.5
    weight = np.nan_to_num(np.where(np.isfinite(rates), dwell, 0))
    def field(params):
        spacing, degrees, u, v, gain, cutoff = params
        a = np.deg2rad(degrees)
        phase = 75 + spacing * (u * np.array([np.cos(a), np.sin(a)])
                                + v * np.array([np.cos(a + np.pi / 3), np.sin(a + np.pi / 3)]))
        return dict(spacing=spacing, angle=degrees, x=phase[0], y=phase[1], gain=gain, cutoff=cutoff)

    def loss(params):
        f = field(params)
        angles = np.deg2rad(f["angle"] + np.array([30, 90, 150]))
        k = 4 * np.pi / (np.sqrt(3) * f["spacing"])
        z = k * ((x - f["x"]) * np.cos(angles[:, None, None]) + (y - f["y"]) * np.sin(angles[:, None, None]))
        wave = np.maximum(0, (np.cos(z).mean(axis=0) - f["cutoff"]) / (1 - f["cutoff"]))
        voltage = 14 + f["gain"] / 10 * wave
        with np.errstate(divide="ignore"):
            hz = 1000 / (2 - 30 * np.log1p(-15 / np.maximum(15, voltage)))
        expected = rate_map(dwell, dwell * hz)
        return np.nansum(weight * (expected - rates) ** 2) / weight.sum()

    result = differential_evolution(
        loss, ((35, 70), (0, 60), (-.5, .5), (-.5, .5), (12, 85), (-.45, .60)),
        seed=142, popsize=18, maxiter=240, tol=.0005,
    )
    print(f"Block A steady-state fit RMSE: {np.sqrt(result.fun):.3f} Hz")
    return {name: round(float(value), 2 if name == "cutoff" else 1)
            for name, value in field(result.x).items()}


def csv_write(archive, path, header, rows):
    with archive.open(path, "w") as stream, io.TextIOWrapper(stream, encoding="utf-8", newline="") as text:
        writer = csv.writer(text, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def export(blocks, geometry, field):
    bundle = dict(size=WIDTH, dt=20, scale=POSITION_SCALE, fit=field, maxRate=MAX_RATE, trials=[])
    with ZipFile(OUTPUT / "gardner-rat-r-grid-cell.zip", "w", ZIP_DEFLATED, compresslevel=9) as archive:
        archive.writestr("README.txt", f"""Rat R day 1, spikes_mod1 key {UNIT}, free foraging in the 150 x 150 cm open field.
Gardner et al., Nature 602, 123–128 (2022), https://doi.org/10.1038/s41586-021-04268-7.
Source https://doi.org/10.6084/m9.figshare.16764508.v6 (CC0), rat_r_day1_grid_modules_1_2_3.npz.
The two 12-minute blocks are [7577,8297) and [8297,9017) on the source clock in seconds.
Track: every second sample of the 100 Hz recording, square-aligned coordinates in cm.
Apply the rotation and origin in geometry.json to original positions in cm.
Mask out-of-arena and nonfinite samples, speed below 2.5 or above 200 cm/s
(estimated from Gaussian-smoothed positions, sigma 80 ms), and the final frame.
Spikes are localized to their preceding valid frame. Within-frame event offsets are retained.
Block A feeds the lattice fit. Block B provides same-session validation.
""")
        archive.writestr("geometry.json", json.dumps(geometry, indent=2) + "\n")
        for name, block in zip(("A", "B"), blocks):
            rows = ({"time_s": i * DT, "x_cm": x, "y_cm": y, "valid_for_map": str(int(ok))}
                    for i, ((x, y), ok) in enumerate(zip(block.xy, block.valid)))
            bundle["trials"].append(dict(frames=len(block.time), track=encode_track(rows), spikeUs=block.spike_us.tolist()))
            csv_write(archive, f"block_{name}/track.csv",
                      ("source_time_s", "replay_time_s", "x_cm", "y_cm", "valid"),
                      ((f"{t:.8f}", f"{i * DT:.2f}", f"{x:.2f}", f"{y:.2f}", int(ok))
                       for i, (t, (x, y), ok) in enumerate(zip(block.time, block.xy, block.valid))))
            csv_write(archive, f"block_{name}/spikes.csv",
                      ("source_time_s", "replay_time_s", "frame", "x_cm", "y_cm"),
                      ((f"{t:.8f}", f"{us / 1e6:.6f}", int(i), *[f"{p:.2f}" for p in block.xy[i]])
                       for t, us, i in zip(block.spikes, block.spike_us, block.frames)))
            print(f"Block {name}: {len(block.spikes)} spikes; {block.valid.sum() * DT:.2f} s valid dwell.")
    (ROOT / "assets" / "grid-calibration-data.js").write_text(
        "/* Gardner et al., Figshare 16764508.v6 (CC0). Generated by tools/build_gardner_grid_replay.py. */\n"
        "window.GridCalibrationData = " + json.dumps(bundle, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )


def autocorrelation(rates):
    q, mask = np.nan_to_num(rates), np.isfinite(rates).astype(float)
    def correlate(a, b):
        return fftconvolve(a, b[::-1, ::-1], mode="full")
    n = np.rint(correlate(mask, mask))
    s = correlate(q, mask)
    v = correlate(q * q, mask)
    with np.errstate(invalid="ignore", divide="ignore"):
        variance = np.maximum(0, v - s * s / n)
        correlation = (correlate(q, q) - s * s[::-1, ::-1] / n) / np.sqrt(variance * variance[::-1, ::-1])
    mid = BINS - 1
    correlation[n < 30] = np.nan
    return correlation[mid - 16:mid + 17, mid - 16:mid + 17]


def figure(blocks):
    fig, axes = plt.subplots(3, 2, figsize=(8.4, 10.8), layout="constrained")
    for column, block in enumerate(blocks):
        track, firing, grid = axes[:, column]
        _, rates = block.maps()
        track.plot(*np.where(block.valid[:, None], block.xy, np.nan).T, color="#708396", lw=.38, alpha=.45)
        track.scatter(*block.xy[block.frames].T, color="#a83d2a", s=4, linewidths=0, alpha=.48)
        track.set_title(("Block A · calibration", "Block B · held-out validation")[column], fontweight="bold")
        firing.set_title("Occupancy-normalized firing rate")
        rate = firing.imshow(rates, extent=[0, WIDTH, 0, WIDTH], origin="lower",
                             cmap=plt.get_cmap("turbo").with_extremes(bad="#e4ebef"), vmin=0, vmax=MAX_RATE)
        grid.set_title("Spatial autocorrelation")
        ac = grid.imshow(autocorrelation(rates), extent=[-82.5, 82.5, -82.5, 82.5], origin="lower",
                         cmap=plt.get_cmap("RdBu_r").with_extremes(bad="#e4ebef"), vmin=-1, vmax=1)
        for ax in (track, firing):
            ax.set(xlim=(0, WIDTH), ylim=(0, WIDTH), xticks=[0, 75, 150], yticks=[0, 75, 150],
                   xlabel="x (cm)", ylabel="y (cm)", aspect="equal")
        grid.set(xticks=[-80, 0, 80], yticks=[-80, 0, 80], xlabel="Δx (cm)", ylabel="Δy (cm)")
    fig.colorbar(rate, ax=axes[1], shrink=.85, label="Firing rate (Hz)", ticks=[0, 5, 10, 15])
    fig.colorbar(ac, ax=axes[2], shrink=.85, label="Pearson r", ticks=[-1, 0, 1])
    fig.savefig(OUTPUT / "gardner-rat-r-grid-fields.webp", dpi=145, pil_kwargs={"quality": 91})
    plt.close(fig)


def setup_figure():
    from matplotlib.patches import Rectangle

    fig, (arena, time) = plt.subplots(1, 2, figsize=(8.4, 2.95), width_ratios=[1, 1.8], layout="constrained")
    arena.set(xlim=(-10, 160), ylim=(-20, 155), aspect="equal")
    arena.add_patch(Rectangle((0, 0), WIDTH, WIDTH, ec="#197b86", fc="#e9f4f5", lw=1.7))
    arena.text(75, 87, "Free foraging", ha="center", fontsize=12)
    arena.text(75, 54, "Tracked x, y\n+ sorted spikes", ha="center", color="#42566b")
    arena.text(75, -15, "150 × 150 cm", ha="center", color="#42566b")
    arena.axis("off")
    time.set(xlim=(-.25, 24.25), ylim=(0, 4))
    for x, title, color in [(0, "Block A · fit", "#197b86"), (12, "Block B · test", "#475fa8")]:
        time.add_patch(Rectangle((x, 1.25), 12, 1.18, fc=color, ec="white", lw=1))
        time.text(x + 6, 1.84, title, ha="center", va="center", color="white", fontweight="bold")
    time.set_title("One open-field recording", loc="left", y=.86, fontweight="bold")
    time.set(xticks=[0, 12, 24], xlabel="Minutes within the teaching excerpt", yticks=[])
    for spine in time.spines.values():
        spine.set_visible(False)
    time.spines["bottom"].set_position(("data", 1.22))
    fig.savefig(OUTPUT / "gardner-grid-setup.webp", dpi=145, pil_kwargs={"quality": 91})
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("member", type=Path)
    args = parser.parse_args()
    with args.member.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != SHA:
            parser.error("Expected the unmodified Figshare member rat_r_day1_grid_modules_1_2_3.npz.")
    # The pinned archive hash authenticates the source before loading its object-array spike times.
    with np.load(args.member, allow_pickle=True) as source:
        time = source["t"]
        xy, geometry = register_square(100 * np.column_stack((source["x"], source["y"])), time)
        spikes = source["spikes_mod1"][()][UNIT]
        blocks = [read_block(time, xy, spikes, start) for start in STARTS]
    field = fit(blocks[0])
    print("Fit:", field)
    export(blocks, geometry, field)
    figure(blocks)
    setup_figure()


if __name__ == "__main__":
    main()
