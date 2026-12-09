"""Plot the published Lee, Jung, and Royer door records around reversal.

Run with NumPy, SciPy, and Matplotlib and the original authors' ZIP archive.
"""

import argparse
from collections import defaultdict
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.io import loadmat


# The authors' Distributions_days.m maps day 1 to trial IDs 11–20.
BLOCKS = (
    (151, 160, "A141–150"),
    (161, 161, "R1"),
    (162, 170, "R2–10"),
    (171, 180, "R11–20"),
    (181, 190, "R21–30"),
    (191, 200, "R31–40"),
)


def summarize(archive):
    with ZipFile(archive) as source:
        member = next(name for name in source.namelist() if name.endswith("/Juyoung_et_al_Data.mat"))
        records = loadmat(BytesIO(source.read(member)))
    segments_by_trial = defaultdict(list)
    for segment in records["MTSBELDG"]:
        mouse, trial = map(int, segment[:2])
        segments_by_trial[mouse, trial].append(segment)

    for first, last, label in BLOCKS:
        per_mouse = defaultdict(list)
        recorded_trials = 0
        goal_hits = 0
        for mouse, trial in records["MTBl"][:, :2].astype(int):
            if not first <= trial <= last:
                continue
            recorded_trials += 1
            segments = np.array(sorted(segments_by_trial[mouse, trial], key=lambda s: s[2]))
            if not len(segments):
                continue
            # End vestibules are rotated relative to the current goal (door 0).
            goal = np.flatnonzero(segments[:, 4] == 0)
            if not len(goal):
                continue
            goal_hits += 1
            before_goal = segments[: goal[0] + 1]
            per_mouse[mouse].append((before_goal[:, 6].sum(), before_goal[:, 5].sum(), goal[0]))

        medians = np.array([np.median(trials, axis=0) for trials in per_mouse.values()])
        quartiles = np.quantile(medians, [0.25, 0.50, 0.75], axis=0)
        yield label, recorded_trials, goal_hits, len(per_mouse), quartiles


def plot(blocks, output):
    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
    figure, axes = plt.subplots(1, 3, figsize=(11, 3.45), layout="constrained")
    labels = [block[0] for block in blocks]
    values = np.stack([block[4] for block in blocks])
    x = np.arange(len(blocks))
    titles = ("Running-segment time (s)", "Running-segment distance (cm)", "Wrong door arrivals (count)")

    for column, (axis, title) in enumerate(zip(axes, titles, strict=True)):
        low, median, high = values[:, :, column].T
        axis.axvspan(0.5, x[-1] + 0.5, color="#fff1e3", zorder=0)
        axis.errorbar(x, median, yerr=[median - low, high - median], fmt="o-", color="#185f78", capsize=3)
        axis.set_title(title, loc="left", color="#172b3a", fontweight="bold", fontsize=11)
        axis.set_xticks(x, labels, rotation=35, ha="right", fontsize=9)
        axis.set_xlim(-0.35, x[-1] + 0.35)
        axis.set_ylim(bottom=0)
        axis.grid(axis="y", color="#dce4e8", linewidth=0.65)
        axis.set_axisbelow(True)
    figure.suptitle("Barnes maze goal relocation in 19 mice", x=0.02, ha="left", fontweight="bold", fontsize=15)
    figure.savefig(output, dpi=165)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Original Lee et al. ZIP archive")
    parser.add_argument("output", nargs="?", type=Path, default=Path("assets/animal-navigation/barnes-reversal.webp"))
    args = parser.parse_args()
    blocks = list(summarize(args.archive))
    for label, trials, hits, mice, quartiles in blocks:
        medians = ", ".join(f"{value:.2f}" for value in quartiles[1])
        print(f"{label}: {hits}/{trials} recorded goal arrivals, {mice} mice, medians {medians}")
    plot(blocks, args.output)
