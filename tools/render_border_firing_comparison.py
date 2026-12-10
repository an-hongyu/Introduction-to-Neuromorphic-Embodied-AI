"""Render the chapter's paired firing figure from the real interactive lab.

Install Playwright and Chromium, then run this script from the book checkout.
The lab's bundled NWB extraction and simulation supply the tracks, spike
indices, rate maps and errors. No data download is needed for this render.
"""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
INK = "#192d42"
MUTED = "#465a6f"
PATH = "#718399"
SPIKES = "#a63d25"
SOUTH = "#0b6371"
PALETTE = ["#edf6f9", "#83bfd0", "#276996", "#192e58"]


def capture_comparison(browser_path):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=browser_path)
        page = browser.new_page()
        page.goto((ROOT / "assets/border-calibration.html").as_uri())
        page.wait_for_function("typeof spatial !== 'undefined' && spatial !== null")

        def click_and_capture(button_id):
            page.evaluate(
                """async id => {
                    document.getElementById(id).click();
                    await new Promise(requestAnimationFrame);
                    return null;
                }""",
                button_id,
            )
            return page.evaluate("spatial.snapshot()")

        baseline = click_and_capture("fit")
        comparison = click_and_capture("spatial-example")
        browser.close()
    return baseline["rmse"], comparison


def style_arena(ax):
    ax.set(
        xlim=(-50, 50), ylim=(-50, 50), aspect="equal",
        xlabel="x (cm)", ylabel="y (cm)", xticks=(-50, 0, 50), yticks=(-50, 0, 50),
    )
    ax.tick_params(colors=MUTED, labelsize=8, length=3, pad=2)
    ax.xaxis.label.set(fontsize=8, color=MUTED)
    ax.yaxis.label.set(fontsize=8, color=MUTED)
    for spine in ax.spines.values():
        spine.set_color("#8495a6")
    ax.spines["bottom"].set(color=SOUTH, linewidth=1.5)


def draw_comparison(baseline, data, output):
    fig = plt.figure(figsize=(8.1, 8.45), facecolor="white")
    fig.text(.10, .970, "Rat and robot firing in a matched arena", color=INK,
             fontsize=19, weight="bold", va="top")
    fig.text(.10, .928, f"100 × 100 cm open field  ·  {data['duration']:.0f} s  ·  Same recorded path and clock",
             color=MUTED, fontsize=10, va="top")
    fig.legend(
        handles=[
            Line2D([], [], color=PATH, linewidth=1.2, label="Trajectory"),
            Line2D([], [], color=SPIKES, marker="o", markersize=4, linestyle="none", label="Spike location"),
            Line2D([], [], color=SOUTH, linewidth=1.5, label="South wall"),
        ],
        loc="upper left", bbox_to_anchor=(.087, .905), frameon=False, ncols=3,
        fontsize=9, labelcolor=MUTED, handletextpad=.5,
    )

    palette = LinearSegmentedColormap.from_list("shared_firing", PALETTE)
    palette.set_bad("#e1e6ec")
    for i, (source, label) in enumerate((("rat", "Recorded rat"), ("robot", "LiDAR → LIF robot"))):
        sample = data[source]
        xy = np.asarray(sample["poses"])[:, :2]
        fired = xy[sample["spikes"]]
        rates = np.asarray(sample["rates"], dtype=float).reshape(10, 10)
        x = (.11, .53)[i]
        fig.text(x + .18, .844, label, color=INK, fontsize=13, weight="bold", ha="center")
        fig.text(x + .18, .821, f"{len(fired):,} spikes  ·  Peak tile {np.nanmax(rates):.2f} Hz",
                 color=MUTED, fontsize=9, ha="center")
        top = fig.add_axes([x, .55, .36, .237])
        bottom = fig.add_axes([x, .271, .36, .237])
        top.set_title(f"{'AB'[i]}  Trajectory and spike positions", loc="left", color=INK,
                      fontsize=9, weight="medium", pad=5)
        bottom.set_title(f"{'CD'[i]}  2D firing-rate map", loc="left", color=INK,
                         fontsize=9, weight="medium", pad=5)
        top.plot(*xy.T, color=PATH, alpha=.31, lw=.41)
        top.scatter(*fired.T, color=SPIKES, alpha=.67, s=2.9, linewidths=0, zorder=3)
        image = bottom.imshow(rates, origin="lower", extent=(-50, 50, -50, 50),
                              cmap=palette, vmin=0, vmax=data["scaleMax"], interpolation="nearest")
        for ax in (top, bottom):
            style_arena(ax)
        top.set_xlabel("")

    color_ax = fig.add_axes([.284, .204, .432, .013])
    color = fig.colorbar(image, cax=color_ax, orientation="horizontal", ticks=(0, 4, 8, 12, 16))
    color.outline.set_linewidth(.45)
    color.ax.tick_params(labelsize=8, colors=MUTED, length=2, pad=1)
    color.set_label("Shared firing rate (Hz)  ·  10 cm tiles  ·  Minimum dwell 1 s", size=8.5, color=MUTED)

    fig.add_artist(Rectangle((.098, .041), .804, .118, transform=fig.transFigure,
                             facecolor="#f0f5f8", linewidth=0))
    fig.text(.116, .139, "Spatial map RMSE (Hz)", color=INK, weight="bold", fontsize=10, va="center")
    fig.text(.614, .139, "Calibration · first 60%", color=MUTED, ha="center", va="center", fontsize=8)
    fig.text(.802, .139, "Held out · last 40%", color=MUTED, ha="center", va="center", fontsize=8)
    for y, label, score, color_text in (
        (.104, "Distance-only fit", baseline, MUTED),
        (.068, "Two-field fit shown above", data["rmse"], SOUTH),
    ):
        fig.text(.116, y, label, va="center", color=color_text, fontsize=9.5)
        for x, hz in zip((.614, .802), score):
            fig.text(x, y, hz.split()[0], ha="center", va="center", color=color_text,
                     fontsize=11, weight="bold" if color_text == SOUTH else "normal")

    fig.text(.10, .018, "Rat session 10073-17010302, MEC unit 6 (DANDI 000582)  ·  Robot spikes simulated",
             color=MUTED, fontsize=7.6)
    fig.savefig(output, dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chromium", type=Path, help="Optional path to a Chromium executable")
    parser.add_argument("--output", type=Path,
                        default=ROOT / "assets/animal-navigation/border-firing-comparison.webp")
    args = parser.parse_args()
    baseline, data = capture_comparison(args.chromium)
    draw_comparison(baseline, data, args.output)
    print(f"Distance-only RMSE: {baseline}; two-field RMSE: {data['rmse']}")
