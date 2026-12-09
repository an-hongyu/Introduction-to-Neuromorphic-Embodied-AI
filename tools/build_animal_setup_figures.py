"""Draw original apparatus schematics for the Chapter 10 recording studies."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle
from matplotlib.transforms import Affine2D
import numpy as np

OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "animal-navigation"
INK, MUTED, BLUE, TEAL, RED = "#153044", "#375568", "#1f638c", "#08766d", "#a94337"
FLOOR, TRACK, GRID = "#f4f8fb", "#d8e4eb", "#c8d8e3"


def canvas(height=5.5):
    fig, ax = plt.subplots(figsize=(10.2, height))
    fig.subplots_adjust(left=0.02, right=0.98, bottom=0.03, top=0.98)
    ax.set(xlim=(0, 10), ylim=(0, height), aspect="equal")
    ax.axis("off")
    return fig, ax


def save(fig, name):
    OUTPUT.mkdir(exist_ok=True, parents=True)
    fig.savefig(OUTPUT / f"{name}-setup.webp", dpi=130, facecolor="white",
                pil_kwargs={"quality": 87})
    plt.close(fig)


def label(ax, x, y, text, **kwargs):
    ax.text(x, y, text, color=kwargs.pop("color", INK), fontsize=kwargs.pop("fontsize", 12),
            va=kwargs.pop("va", "center"), **kwargs)


def leader(ax, point, text_xy, text, color=BLUE, **kwargs):
    ax.annotate(text, xy=point, xytext=text_xy, arrowprops={"arrowstyle": "-", "color": color,
                "lw": 1.35, "shrinkA": 4, "shrinkB": 1, "connectionstyle": "arc3"},
                color=INK, fontsize=11, va="center", **kwargs)


def device(ax, x, y, title, signal):
    ax.add_patch(FancyBboxPatch((x, y), 3.1, 0.87, boxstyle="round,pad=0.07,rounding_size=0.11",
                               lw=1, ec=GRID, fc=FLOOR))
    label(ax, x + 0.18, y + 0.59, title, fontweight="bold", fontsize=11)
    label(ax, x + 0.18, y + 0.24, signal, color=MUTED, fontsize=10)


def mouse(ax, x, y, angle=0, leds=False, size=1):
    style = Affine2D().scale(size).rotate_deg(angle).translate(x, y) + ax.transData
    ax.plot([-0.26, -0.48, -0.66, -0.78], [0, -0.07, -0.08, -0.02],
            transform=style, color=MUTED, lw=1.4, zorder=7)
    for cx, cy, w, h, color in [(-0.08, 0, 0.6, 0.34, INK), (0.26, 0, 0.35, 0.24, INK),
                                (0.17, 0.12, 0.14, 0.12, MUTED), (0.17, -0.12, 0.14, 0.12, MUTED)]:
        ax.add_patch(Ellipse((cx, cy), w, h, fc=color, ec="none", transform=style, zorder=8))
    if leds:
        ax.scatter([-0.03, 0.27], [0, 0], c=[RED, "#55a9df"], s=25,
                   edgecolors="white", linewidths=0.6, transform=style, zorder=9)


def camera(ax, x, y):
    ax.add_patch(Rectangle((x - 0.24, y - 0.12), 0.48, 0.24, fc=BLUE, ec="none", zorder=6))
    ax.add_patch(Polygon([(x + 0.18, y - 0.06), (x + 0.37, y - 0.13),
                          (x + 0.37, y + 0.13), (x + 0.18, y + 0.06)], fc=BLUE, ec="none", zorder=6))


def line_track(ax, xs, ys, width=16):
    ax.plot(xs, ys, color=MUTED, lw=width + 2, solid_capstyle="round", solid_joinstyle="round", zorder=1)
    ax.plot(xs, ys, color=TRACK, lw=width, solid_capstyle="round", solid_joinstyle="round", zorder=2)


def reward(ax, x, y, color=TEAL):
    ax.scatter([x], [y], marker="s", color=color, s=48, ec="white", lw=0.8, zorder=6)


def tmaze(ax):
    line_track(ax, [1.08, 5.38], [3.78, 3.78])
    line_track(ax, [3.23, 3.23], [1.15, 3.78])
    ax.add_patch(Rectangle((2.84, 0.67), 0.78, 0.48, fc=TRACK, ec=MUTED, lw=1, zorder=3))
    for x in (1.08, 5.38):
        reward(ax, x, 3.78)
        ax.add_patch(Circle((x, 2.7), 0.28, fc=FLOOR, ec=MUTED, lw=1.2, zorder=3))
    ax.plot([3.12, 3.12], [1.36, 3.31], color=TEAL, ls=(0, (3, 2)), lw=1.5, zorder=3)
    label(ax, 1.08, 4.15, "Food", ha="center", fontsize=11)
    label(ax, 5.38, 4.15, "Water", ha="center", fontsize=11)
    label(ax, 3.23, 4.16, "Choice junction", ha="center", fontsize=10)
    label(ax, 3.23, 0.42, "Start platform", ha="center", fontsize=10)
    leader(ax, (1.08, 2.73), (0.38, 2.18), "Rest pedestal")
    leader(ax, (5.38, 2.73), (4.55, 2.18), "Rest pedestal")


def tmaze_setup():
    fig, ax = canvas(5.05)
    tmaze(ax)
    mouse(ax, 3.23, 2.53, angle=90, size=0.84)
    camera(ax, 7.1, 4.54)
    label(ax, 7.57, 4.54, "Overhead view", fontsize=11)
    device(ax, 6.65, 3.12, "Video tracking", "XY position on the maze")
    device(ax, 6.65, 1.90, "Dorsal CA1 tetrodes", "Spike times and LFP")
    device(ax, 6.65, 0.68, "Task and session events", "Choice, reward and task intervals")
    save(fig, "t-maze")


def place_setup():
    fig, ax = canvas(5.05)
    tmaze(ax)
    mouse(ax, 3.23, 2.45, angle=90, size=0.94)
    ax.scatter(3.23, 2.70, s=19, color="#55a9df", ec="white", lw=0.5, zorder=9)
    leader(ax, (3.26, 2.71), (4.0, 3.13), "Tracked head position")
    label(ax, 6.4, 4.33, "Recorded on the same clock", fontweight="bold", fontsize=13)
    device(ax, 6.45, 2.96, "Overhead camera", "Time-stamped positions")
    device(ax, 6.45, 1.82, "Dorsal CA1 tetrodes", "Time-stamped spikes")
    ax.annotate("", xy=(8, 0.95), xytext=(8, 1.73), arrowprops={"arrowstyle": "->", "lw": 1.3,
                "color": TEAL})
    label(ax, 8, 0.64, "Assign each spike to a location", ha="center", color=TEAL, fontsize=11)
    save(fig, "place-cells")


def arena(ax, x, y, w, h):
    ax.add_patch(Rectangle((x, y), w, h, fc=FLOOR, ec=MUTED, lw=1.6))


def grid_setup():
    fig, ax = canvas(5.45)
    arena(ax, 0.72, 0.75, 4.05, 4.05)
    mouse(ax, 2.25, 2.3, angle=38, leds=True, size=1.17)
    labels = [(1.28, 3.85), (3.76, 3.38), (3.89, 1.34), (1.36, 1.39), (2.0, 3.17)]
    ax.scatter(*zip(*labels), s=13, fc="#a98150", ec="none", zorder=4)
    label(ax, 2.74, 0.42, "1 m square open field", ha="center", fontsize=11)
    camera(ax, 5.68, 4.58)
    label(ax, 6.12, 4.58, "Overhead video", fontsize=11)
    leader(ax, (2.50, 2.48), (5.55, 3.48), "Head-mounted tracking LEDs")
    device(ax, 5.6, 2.07, "Position samples", "XY trajectory during free foraging")
    device(ax, 5.6, 0.86, "MEC recording", "Sorted unit spike times")
    save(fig, "grid-cells")


def head_setup():
    fig, ax = canvas(5.45)
    arena(ax, 0.6, 1.3, 4.65, 3.85)
    mouse(ax, 2.26, 2.66, angle=40, leds=True, size=1.35)
    ax.annotate("", xy=(3.63, 3.78), xytext=(2.62, 2.95), arrowprops={"arrowstyle": "->",
                "lw": 1.55, "color": TEAL})
    ax.plot([2.26, 3.34], [2.66, 2.66], color=MUTED, ls=":", lw=0.8)
    ax.add_patch(Arc((2.26, 2.66), 1.5, 1.5, theta1=0, theta2=40, color=TEAL, lw=1.2))
    label(ax, 1.06, 4.69, "Foraging arena", fontsize=12, fontweight="bold")
    label(ax, 1.06, 4.40, "53 × 46 cm", color=MUTED, fontsize=10)
    leader(ax, (2.56, 2.9), (5.81, 4.37), "Two head LEDs define an axis")
    device(ax, 5.8, 2.87, "Overhead tracking", "Red and blue LED positions")
    device(ax, 5.8, 1.63, "Population recording", "ADn and postsubiculum in the study")
    for x, text, color in ((2.00, "Sleep before", FLOOR), (4.12, "Awake foraging", TRACK),
                           (6.24, "Sleep after", FLOOR)):
        ax.add_patch(Rectangle((x, 0.27), 2.05, 0.58, fc=color, ec=GRID, lw=1))
        label(ax, x + 1.02, 0.56, text, ha="center", fontsize=10)
    save(fig, "head-direction-cells")


def border_setup():
    fig, ax = canvas(5.25)
    for x, condition in ((0.63, "Baseline enclosure"), (5.55, "Partial interior wall added")):
        arena(ax, x, 0.94, 3.8, 3.55)
        mouse(ax, x + 1.48, 2.26, angle=65, leds=True, size=1.1)
        camera(ax, x + 3.45, 4.79)
        label(ax, x, 4.79, condition, fontweight="bold", fontsize=12)
    ax.plot([7.6, 7.6], [2.17, 3.74], color=TEAL, lw=5, solid_capstyle="butt", zorder=3)
    leader(ax, (7.60, 3.38), (7.96, 4.12), "Inserted wall")
    label(ax, 5, 0.48, "Measure position and head direction while recording entorhinal units",
          color=MUTED, ha="center", fontsize=11)
    save(fig, "border-cells")


def speed_setup():
    fig, ax = canvas(4.85)
    ax.add_patch(Rectangle((0.58, 1.25), 5.38, 1.12, ec=MUTED, fc=TRACK, lw=1.2))
    ax.add_patch(Rectangle((2.4, 1.01), 1.4, 1.63, ec=BLUE, fc="#e4f0f4", lw=2.2, alpha=0.87))
    for x in (2.6, 3.65):
        for y in (1.02, 2.57):
            ax.add_patch(Rectangle((x - 0.1, y - 0.055), 0.2, 0.13, fc=MUTED, ec="none"))
    mouse(ax, 3.12, 1.82, leds=True)
    ax.annotate("", xy=(4.95, 2.86), xytext=(3.85, 2.86), arrowprops={"arrowstyle": "->",
                "color": TEAL, "lw": 2.2})
    label(ax, 4.41, 3.14, "Commanded speed", ha="center", color=TEAL, fontsize=10)
    leader(ax, (2.41, 2.55), (1.04, 3.25), "Bottomless car")
    label(ax, 3.28, 0.59, "Rat runs on the stationary track", ha="center", fontsize=11)
    camera(ax, 1.58, 4.14)
    label(ax, 2.07, 4.14, "Overhead tracking", fontsize=11)
    device(ax, 6.55, 2.59, "Tracking and car schedule", "Position and commanded speed")
    device(ax, 6.55, 1.36, "MEC recording", "Sorted spike times")
    save(fig, "speed-cells")


def time_setup():
    fig, ax = canvas(5.2)
    line_track(ax, [1.15, 1.15, 5.24, 5.24, 1.15], [0.88, 4.25, 4.25, 0.88, 0.88])
    line_track(ax, [3.19, 3.19], [0.88, 4.25])
    ax.add_patch(Rectangle((2.95, 1.65), 0.48, 2.06, ec=BLUE, fc=MUTED, lw=1.1, zorder=4))
    for y in np.arange(1.81, 3.62, 0.18):
        ax.plot([3.01, 3.37], [y, y], lw=0.55, color=GRID, zorder=5)
    mouse(ax, 3.18, 3.42, angle=90, leds=True, size=0.83)
    for x, y in ((1.15, 0.88), (5.24, 0.88), (3.19, 3.91)):
        reward(ax, x, y)
    leader(ax, (3.34, 2.63), (4.10, 2.75), "Treadmill belt")
    label(ax, 3.19, 4.66, "Figure-eight alternation maze", ha="center", fontweight="bold", fontsize=12)
    label(ax, 3.19, 0.45, "Squares mark water ports", ha="center", color=TEAL, fontsize=10)
    device(ax, 6.50, 3.52, "CA1 recording", "Spike times during each run")
    device(ax, 6.50, 2.29, "Treadmill control", "Belt speed and motion onset")
    device(ax, 6.50, 1.06, "Video tracking", "Head position in room coordinates")
    save(fig, "time-cells")


if __name__ == "__main__":
    tmaze_setup()
    place_setup()
    grid_setup()
    head_setup()
    border_setup()
    speed_setup()
    time_setup()
