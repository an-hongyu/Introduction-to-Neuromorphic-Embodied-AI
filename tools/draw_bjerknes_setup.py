"""Draw the arena and coordinate conventions of the textbook's Bjerknes lab."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Polygon, Rectangle

OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "animal-navigation"
INK = "#21364a"
TEAL = "#087687"
AMBER = "#af691d"
BLUE = "#21588b"

# The replay models a 70 cm arena. The barrier footprint is an estimate
# from the track in trial 2. Match assets/border-bjerknes-model.js.
SIZE = 70
LEFT_FACE, RIGHT_FACE, BARRIER_END = 34, 35, 36


def arena(ax):
    ax.add_patch(Rectangle((0, 0), SIZE, SIZE, fc="#f4f8fb", ec=INK, lw=1.2))
    ax.plot([SIZE, SIZE], [0, SIZE], color=TEAL, lw=3)
    ax.set(xlim=(-3, SIZE + 3), ylim=(-3, SIZE + 3), aspect="equal")
    for spine in ax.spines.values():
        spine.set_visible(False)


def save(fig, name):
    fig.savefig(OUTPUT / f"{name}.webp", dpi=160, pil_kwargs={"quality": 92})
    plt.close(fig)


def draw_trials():
    fig, axes = plt.subplots(1, 3, figsize=(8.1, 3.25), sharey=True)
    fig.subplots_adjust(left=0.085, right=0.985, top=0.78, bottom=0.21, wspace=0.16)
    titles = ("Trial 1 · Square\nFit LIF", "Trial 2 · Barrier\nTest transfer",
              "Trial 3 · Square\nTest repeatability")
    for index, (ax, title) in enumerate(zip(axes, titles)):
        arena(ax)
        ax.set(title=title, xlabel="x (cm)", xticks=[0, 35, 70], yticks=[0, 35, 70])
        ax.tick_params(length=2, labelsize=9)
        if index == 1:
            ax.add_patch(Rectangle((LEFT_FACE, 0), RIGHT_FACE - LEFT_FACE, BARRIER_END,
                                   facecolor=AMBER, edgecolor=AMBER, lw=1))
    axes[0].set_ylabel("y (cm)")
    fig.legend(handles=[Line2D([], [], color=TEAL, lw=3, label="Preferred right wall"),
                        Line2D([], [], color=AMBER, lw=3, label="Approximate barrier")],
               loc="lower center", ncol=2, frameon=False)
    save(fig, "border-bjerknes-setup")


def draw_lidar_frames():
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.38))
    fig.subplots_adjust(left=0.04, right=0.96, top=0.87, bottom=0.16, wspace=0.10)
    x, y = 45, 35
    reach = SIZE - x
    for ax, direction, heading, side in zip(
            axes, (1, -1), ("Facing north", "Facing south"), ("right", "left")):
        arena(ax)
        ax.set_title(heading)
        ax.set_axis_off()
        # A 45-degree angle puts the wedge edges one wall-normal distance
        # above and below the eastward return in this example position.
        ax.add_patch(Polygon([(x, y), (SIZE, y - reach), (SIZE, y + reach)],
                             fc="#cae9ec", ec=TEAL, lw=0.85))
        ax.plot([x, SIZE], [y, y], color=TEAL, lw=1.5, ls="--")
        ax.annotate("", (x, y + direction * 16), (x, y),
                    arrowprops={"arrowstyle": "-|>", "color": BLUE, "lw": 2.6})
        ax.scatter(x, y, s=28, color=BLUE, zorder=3)
        ax.text(4, y, f"Wall on\nrobot’s {side}", va="center", fontsize=10)
        ax.text(SIZE - 3, SIZE - 3, "East wall", ha="right", va="top", color=TEAL, fontsize=9)
    fig.legend(handles=[Line2D([], [], color=BLUE, lw=2.6, label="Robot heading"),
                        Patch(fc="#cae9ec", edgecolor=TEAL, label="Directions within 45° of east")],
               loc="lower center", ncol=2, frameon=False)
    save(fig, "border-bjerknes-lidar-frames")


if __name__ == "__main__":
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
                         "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})
    draw_trials()
    draw_lidar_frames()
