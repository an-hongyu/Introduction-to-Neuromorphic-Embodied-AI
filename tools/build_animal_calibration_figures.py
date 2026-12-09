"""Build original Chapter 10 figures from the dataset files listed in the chapter.

Run with Python, NumPy, SciPy, h5py, and Matplotlib. Dataset inputs are passed
explicitly and remain outside the public textbook repository.
"""

import argparse
from io import BytesIO
import json
from pathlib import Path
import re
from zipfile import ZipFile

import h5py
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import numpy as np
from scipy.io import loadmat
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from scipy.signal import correlate2d

OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "animal-navigation"
BLUE, TEAL, CORAL, GRAY = "#21649a", "#096c6d", "#ae4839", "#60718c"
LIGHT, INK = "#e8eff3", "#1b3042"


def save(fig, name):
    OUTPUT.mkdir(exist_ok=True, parents=True)
    fig.savefig(OUTPUT / f"{name}.webp", dpi=150, bbox_inches="tight", pad_inches=0.18,
                pil_kwargs={"quality": 90})
    plt.close(fig)


def ring(ax, n):
    theta = 2 * np.pi * np.arange(n) / n
    holes = np.column_stack([np.cos(theta), np.sin(theta)])
    ax.add_patch(Circle((0, 0), 1.06, fc="#f8fafb", ec=GRAY, lw=1.1))
    ax.scatter(*holes.T, s=18, color=GRAY, zorder=3)
    ax.set(xlim=(-1.3, 1.3), ylim=(-1.22, 1.22), aspect="equal")
    ax.axis("off")
    return holes


def barnes_figures(data):
    fig, axes = plt.subplots(1, 2, figsize=(7.8, 3.2), layout="constrained")
    for ax, goal, title in zip(axes, (4, 16), ("Acquisition", "Reversal")):
        holes = ring(ax, 24)
        ax.set_title(title)
        ax.scatter(*holes[goal], color=TEAL, marker="s", s=53, zorder=4, label="Current goal")
        start = holes[13] if goal == 4 else holes[9]
        ax.scatter(*start, color=BLUE, s=55, zorder=4, label="Example start")
        if goal == 16:
            ax.scatter(*holes[4], color=CORAL, marker="x", s=64, zorder=5, label="Former goal")
        ax.legend(loc="center", frameon=False)
    save(fig, "barnes-apparatus")

    with ZipFile(data / "Lee_Jung_Royer_2024_Vestibule_sequences.zip") as archive:
        name = next(p for p in archive.namelist() if p.endswith("/Juyoung_et_al_Data.mat"))
        tables = loadmat(BytesIO(archive.read(name)))
    segments = tables["MTSBELDG"]
    days = (segments[:, 1].astype(int) - 1) // 10
    mice = segments[:, 0].astype(int)
    adjacent = np.abs(segments[:, 7]) == 1
    summary = np.array([
        np.quantile([adjacent[(days == day) & (mice == mouse)].mean()
                     for mouse in np.unique(mice[days == day])], [0.25, 0.5, 0.75])
        for day in np.unique(days)
    ])
    fig, ax = plt.subplots(figsize=(7.8, 3.2), layout="constrained")
    x = np.unique(days)
    ax.axvspan(15.5, 19.5, color="#f7e5df", label="Reversal")
    ax.fill_between(x, 100 * summary[:, 0], 100 * summary[:, 2], color=TEAL, alpha=0.16,
                    label="Middle 50% of mice")
    ax.plot(x, 100 * summary[:, 1], "o-", ms=3.5, color=TEAL, label="Median mouse")
    ax.set(xticks=[1, 5, 10, 15, 16, 19], xlim=(0.7, 19.5), xlabel="Experimental day",
           ylabel="Adjacent-door segments (%)", ylim=(0, 55))
    ax.legend(loc="upper left", ncol=3, frameon=False, fontsize=8)
    save(fig, "barnes-search-data")

    bundle = json.loads((data / "Salk_Barnes_3_trials.neurotrack.json").read_text())
    trial = next(item["trial"] for item in bundle["trials"] if item["trial"]["fileName"] == "test50.mp4")
    geometry, window = trial["geometry"], trial["trialWindow"]
    observations = [row for row in trial["track"]["observations"]
                    if window["startTimeUs"] <= row["timeUs"] <= window["endTimeUs"]]
    points = np.array([[row["bodyXY"][axis] for axis in ("x", "y")]
                       if row["bodyXY"] else [np.nan, np.nan] for row in observations])
    holes = np.array([[p["x"], p["y"]] for p in geometry["holes"]])
    fig, ax = plt.subplots(figsize=(5.3, 4.2), layout="constrained")
    ax.plot(*points.T, color=BLUE, lw=1.35, zorder=3, label="Tracked body center")
    ax.scatter(*holes.T, facecolors="white", edgecolors=GRAY, s=27, label="Detected openings")
    ax.scatter(*points[np.flatnonzero(np.isfinite(points[:, 0]))[0]], color=TEAL, marker="s", s=38,
               zorder=4, label="First tracked point")
    ax.set(xlabel="Camera x (pixels)", ylabel="Camera y (pixels)", aspect="equal")
    ax.invert_yaxis()
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=3, frameon=False, fontsize=8)
    save(fig, "barnes-mouse-path")


def nwb_unit(group, row):
    ends = group["spike_times_index"]
    start = int(ends[row - 1]) if row else 0
    return group["spike_times"][start:int(ends[row])]


def sample_indices(t, points, events):
    interval = np.diff(t)
    valid = (interval > 0) & (interval <= 1.5 * np.median(interval))
    valid &= np.isfinite(points[:-1]).all(axis=1) & np.isfinite(points[1:]).all(axis=1)
    indices = np.searchsorted(t, events, side="right") - 1
    indices = indices[(indices >= 0) & (indices < len(t) - 1)]
    return valid, interval, indices[valid[indices]]


def rate_map(t, points, spikes, edges, sigma=1.1):
    valid, interval, ids = sample_indices(t, points, spikes)
    dwell = np.histogram2d(*points[:-1][valid].T, bins=edges, weights=interval[valid])[0]
    counts = np.histogram2d(*points[ids].T, bins=edges)[0]
    support = gaussian_filter(dwell, sigma)
    rate = np.divide(gaussian_filter(counts, sigma), support, out=np.full_like(support, np.nan),
                     where=(support >= 0.15) & (dwell > 0))
    return rate, ids


def draw_map(fig, ax, rate, edges):
    mesh = ax.pcolormesh(*edges, rate.T, cmap="viridis", shading="flat")
    ax.set(xlabel="x (cm)", ylabel="y (cm)", aspect="equal")
    fig.colorbar(mesh, ax=ax, shrink=0.82, label="Rate (Hz)")


def tmaze_figures(data):
    session = "R050-2014-03-30"
    # Neuralynx NVT records store a microsecond clock and camera XY. The archive's
    # MClust .t files store big-endian uint32 clock ticks of 100 microseconds.
    nvt = np.dtype({"names": ["t", "x", "y"], "formats": ["<u8", "<i4", "<i4"],
                    "offsets": [6, 1616, 1620], "itemsize": 1828})
    with ZipFile(data / f"Carey_2019_MotivationalT_{session}.zip") as archive:
        file_names = archive.namelist()
        with archive.open(next(p for p in file_names if p.endswith(".nvt"))) as source:
            source.read(16_384)
            records = np.frombuffer(source.read(), dtype=nvt)
        keys = archive.read(next(p for p in file_names if p.endswith("_keys.m"))).decode("latin-1")
        unit_file = next(p for p in file_names if p.endswith("-TT06_3.t"))
        spikes = archive.read(unit_file)
        metadata = next(p for p in file_names if p.endswith("-metadata.mat"))
        intervals = loadmat(BytesIO(archive.read(metadata)), simplify_cells=True)["metadata"]["taskvars"]["trial_iv"]
    t = records["t"].astype(float) * 1e-6
    factors = np.fromstring(re.search(r"convFact\s*=\s*\[([^]]+)\]", keys)[1], sep=" ")
    points = np.column_stack([records["x"], records["y"]]).astype(float)
    points[(points == 0).any(axis=1)] = np.nan
    points /= factors
    # Use the authors' start and end times for active maze behavior. The path
    # keeps both camera axes so it makes no assumption about world orientation.
    task = np.array([float(re.search(rf"ExpKeys\.{k}\s*=\s*([\d.]+)", keys)[1])
                     for k in ("TimeOnTrack", "TimeOffTrack")])
    keep = (t >= task[0]) & (t <= task[1])
    if not np.any(keep):
        raise ValueError("Tracking clock and maze epoch do not overlap")
    t, points = t[keep], points[keep]
    start = spikes.index(b"\n", spikes.index(b"%%ENDHEADER")) + 1
    spike_times = np.frombuffer(spikes, dtype=">u4", offset=start).astype(float) * 1e-4
    if np.sum((spike_times >= t[0]) & (spike_times <= t[-1])) < 20:
        raise ValueError("Too few in-epoch spikes to plot the CA1 example")

    fig, (diagram, measured) = plt.subplots(1, 2, figsize=(8.2, 3.5), layout="constrained")
    diagram.plot([0, 0, -1.1], [-1.1, 0, 0], color=BLUE, lw=7, solid_capstyle="round")
    diagram.plot([0, 1.1], [0, 0], color=TEAL, lw=7, solid_capstyle="round")
    diagram.scatter([0], [0], marker="o", color=CORAL, s=55, zorder=4)
    diagram.annotate("Common stem", (0, -0.55), (0.22, -0.7), arrowprops={"arrowstyle": "-"})
    diagram.text(0, 0.21, "Choice point", ha="center")
    diagram.text(-1.1, 0.28, "Food", ha="center")
    diagram.text(1.1, 0.28, "Water", ha="center")
    diagram.text(0, -1.33, "Start", ha="center")
    diagram.set(xlim=(-1.4, 1.4), ylim=(-1.5, 0.6), title="Task schematic", aspect="equal")
    diagram.axis("off")
    measured.scatter(*points[::4].T, color=BLUE, s=1.2, alpha=0.25, rasterized=True)
    measured.set(title=f"Recorded tracking · {session.split('-')[0]}", xlabel="Camera x (cm)",
                 ylabel="Camera y (cm)", aspect="equal")
    measured.invert_yaxis()
    save(fig, "tmaze-paths")

    edges = tuple(np.arange(np.floor(np.nanmin(x) / 4) * 4, np.nanmax(x) + 4, 4) for x in points.T)
    selected = np.zeros(len(t), dtype=bool)
    for begin, end in zip(intervals["tstart"], intervals["tend"]):
        selected |= (t >= begin) & (t < end)
    points[~selected] = np.nan
    rate, aligned = rate_map(t, points, spike_times, edges)
    fig, (path, field) = plt.subplots(1, 2, figsize=(8.2, 3.5), layout="constrained")
    path.scatter(*points[::4].T, s=1, color=GRAY, alpha=0.28, label="Tracked position")
    path.scatter(*points[aligned].T, s=4, color=CORAL, alpha=0.5, label="Aligned spikes")
    path.set(xlabel="Camera x (cm)", ylabel="Camera y (cm)", title="Position and spikes", aspect="equal")
    path.legend(fontsize=8, frameon=False)
    path.invert_yaxis()
    draw_map(fig, field, rate, edges)
    field.set_title("Occupancy-normalized field")
    field.invert_yaxis()
    save(fig, "place-rate-map")


def grid_and_speed_figures(data):
    with h5py.File(data / "sub-10073_ses-17010302_behavior+ecephys.nwb", "r") as nwb:
        series = nwb["processing/behavior/Position/SpatialSeriesLED1"]
        t, points = series["timestamps"][:], series["data"][:]
        points *= series["data"].attrs["conversion"] * 100
        spikes = nwb_unit(nwb["units"], 0)
        unit_id = int(nwb["units/id"][0])
    edges = tuple(np.linspace(x.min(), x.max() + 1e-8, 26) for x in points.T)
    rate, _ = rate_map(t, points, spikes, edges)
    mask = np.isfinite(rate).astype(float)
    values = np.nan_to_num(rate)
    n = correlate2d(mask, mask)
    sx = correlate2d(values, mask)
    sy = correlate2d(mask, values)
    sxx = correlate2d(values**2, mask)
    syy = correlate2d(mask, values**2)
    with np.errstate(divide="ignore", invalid="ignore"):
        variance = np.maximum(sxx - sx**2 / n, 0) * np.maximum(syy - sy**2 / n, 0)
        autocorr = (correlate2d(values, values) - sx * sy / n) / np.sqrt(variance)
    autocorr[(n < 80) | ~np.isfinite(autocorr)] = np.nan
    fig, (field, ac) = plt.subplots(1, 2, figsize=(7.9, 3.45), layout="constrained")
    draw_map(fig, field, rate, edges)
    field.set_title(f"MEC unit {unit_id} · rate map")
    lag = [(len(e) - 1.5) * (e[1] - e[0]) for e in edges]
    image = ac.imshow(autocorr.T, origin="lower", extent=(-lag[0], lag[0], -lag[1], lag[1]),
                      cmap="RdBu_r", vmin=-1, vmax=1)
    ac.set(xlim=(-65, 65), ylim=(-65, 65), xlabel="x lag (cm)", ylabel="y lag (cm)",
           title="Spatial autocorrelation")
    fig.colorbar(image, ax=ac, shrink=0.82, label="Pearson r")
    save(fig, "grid-rate-map")

    smoothed = gaussian_filter1d(points, sigma=5, axis=0, mode="nearest")
    ok, interval, ids = sample_indices(t, smoothed, spikes)
    speed = np.divide(np.linalg.norm(np.diff(smoothed, axis=0), axis=1), interval,
                      out=np.full(len(interval), np.nan), where=ok)
    bins = np.arange(0, 66, 5)
    occupancy = np.histogram(speed[ok], bins, weights=interval[ok])[0]
    spike_count = np.histogram(speed[ids], bins)[0]
    rates = np.divide(spike_count, occupancy, out=np.full(occupancy.shape, np.nan), where=occupancy >= 5)
    fig, (rate_ax, dwell_ax) = plt.subplots(2, 1, figsize=(6.9, 4.45), sharex=True, layout="constrained")
    centers = (bins[:-1] + bins[1:]) / 2
    rate_ax.plot(centers, rates, "o-", ms=4, color=TEAL)
    rate_ax.set(title=f"Open-field MEC example · unit {unit_id}", ylabel="Rate (Hz)")
    dwell_ax.bar(centers, occupancy, width=4.6, color=BLUE, alpha=0.8)
    dwell_ax.set(xlabel="Estimated running speed (cm/s)", ylabel="Tracked time (s)")
    save(fig, "speed-tuning")


def head_direction_figure(data):
    with h5py.File(data / "sub-Mouse32_ses-Mouse32-140822_behavior+ecephys.nwb", "r") as nwb:
        blue, red = (nwb[f"acquisition/{color}_led_position_pixels"] for color in ("blue", "red"))
        assert blue["starting_time"][()] == red["starting_time"][()]
        assert blue["starting_time"].attrs["rate"] == red["starting_time"].attrs["rate"]
        t = blue["starting_time"][()] + np.arange(len(blue["data"])) / blue["starting_time"].attrs["rate"]
        xy_blue, xy_red = blue["data"][:], red["data"][:]
        delta = xy_blue - xy_red
        valid = ((xy_blue > 0).all(axis=1) & (xy_red > 0).all(axis=1)
                 & (np.linalg.norm(delta, axis=1) > 1))
        angle = np.mod(np.arctan2(-delta[:, 1], delta[:, 0]), 2 * np.pi)
        angle[~valid] = np.nan
        epochs = nwb["intervals/epochs"]
        wake = int(np.flatnonzero(epochs["lab_epoch"][:] == b"wakeEp")[0])
        keep = (t >= epochs["start_time"][wake]) & (t < epochs["stop_time"][wake])
        t, angle = t[keep], angle[keep]
        row = int(np.flatnonzero(nwb["units/is_hd_cell"][:])[0])
        unit_id = int(nwb["units/id"][row])
        spikes = nwb_unit(nwb["units"], row)
    valid, intervals, ids = sample_indices(t, angle[:, None], spikes)
    edges = np.linspace(0, 2 * np.pi, 37)
    dwell = np.histogram(angle[:-1][valid], edges, weights=intervals[valid])[0]
    counts = np.histogram(angle[ids], edges)[0]
    rates = np.divide(counts, dwell, out=np.full(dwell.shape, np.nan), where=dwell > 0)
    centers = (edges[:-1] + edges[1:]) / 2
    fig, axes = plt.subplots(1, 2, figsize=(7.45, 3.8), subplot_kw={"projection": "polar"},
                             layout="constrained")
    axes[0].bar(centers, dwell, width=2 * np.pi / len(dwell), color=BLUE, alpha=0.76)
    axes[0].set_title("Tracked exposure (s)", pad=18)
    axes[1].plot(np.r_[centers, centers[0]], np.r_[rates, rates[0]], color=TEAL, lw=2)
    axes[1].set_title(f"Unit {unit_id} · firing rate (Hz)", pad=18)
    save(fig, "head-direction-tuning")


def border_figure():
    fig, axes = plt.subplots(1, 2, figsize=(7.5, 3.2), layout="constrained")
    for ax, text in zip(axes, ("World-fixed boundary", "Body-centered boundary")):
        ax.add_patch(plt.Rectangle((0, 0), 1, 1, fc="#f8fafb", ec=GRAY, lw=1.4))
        ax.plot([0, 0], [0, 1], color=TEAL, lw=4)
        for y, direction in ((0.28, 1), (0.72, -1)):
            ax.annotate("", (0.24, y + direction * 0.12), (0.24, y),
                        arrowprops={"arrowstyle": "->", "color": BLUE, "lw": 2})
            ax.plot([0, 0.24], [y, y], ":", color=GRAY)
        ax.set(title=text, aspect="equal", xlim=(-0.08, 1.08), ylim=(-0.09, 1.08))
        ax.axis("off")
    axes[0].text(0.37, 0.28, "Same west wall", fontsize=9)
    axes[0].text(0.37, 0.72, "Same west wall", fontsize=9)
    axes[1].text(0.37, 0.28, "Wall on animal’s left", fontsize=9)
    axes[1].text(0.37, 0.72, "Wall on animal’s right", fontsize=9)
    save(fig, "border-coordinate-frames")


def time_figure():
    fig, axes = plt.subplots(2, 2, figsize=(7.85, 4.5), sharey=True, layout="constrained")
    for speed, color in ((20, BLUE), (35, CORAL)):
        time = np.linspace(0, 14, 400)
        time_profile = np.exp(-0.5 * ((time - 6) / 0.8)**2)
        distance_profile = np.exp(-0.5 * ((speed * time - 150) / 20)**2)
        axes[0, 0].plot(time, time_profile, color=color, label=f"{speed} cm/s")
        axes[0, 1].plot(speed * time, time_profile, color=color)
        axes[1, 0].plot(time, distance_profile, color=color)
        axes[1, 1].plot(speed * time, distance_profile, color=color)
    axes[0, 0].set(title="Aligned by time", ylabel="Time-tuned example", xlim=(0, 13))
    axes[0, 1].set(title="Aligned by distance", xlim=(0, 370))
    axes[1, 0].set(xlabel="Time since treadmill start (s)", ylabel="Distance-tuned example", xlim=(0, 13))
    axes[1, 1].set(xlabel="Distance traveled on belt (cm)", xlim=(0, 370))
    axes[0, 0].legend(frameon=False, fontsize=8)
    for ax in axes.flat:
        ax.set_ylim(0, 1.07)
        ax.set_yticks([0, 1])
    save(fig, "time-distance-alignment")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, help="Directory containing the original dataset files")
    data = parser.parse_args().data
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.labelcolor": INK,
                         "axes.edgecolor": GRAY, "axes.spines.top": False, "axes.spines.right": False,
                         "text.color": INK, "xtick.color": INK, "ytick.color": INK})
    barnes_figures(data)
    tmaze_figures(data)
    grid_and_speed_figures(data)
    head_direction_figure(data)
    border_figure()
    time_figure()


if __name__ == "__main__":
    main()
