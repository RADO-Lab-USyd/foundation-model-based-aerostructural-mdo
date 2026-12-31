"""Plot the final shape's responses relative to their respective limits."""

import argparse
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import PercentFormatter

from study import read_bounds

BLUE, GRAY, INK = "#355C8C", "#535F6B", "#141B22"
STYLE = {
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Liberation Serif", "DejaVu Serif"],
    "font.size": 11,
    "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK,
    "pdf.fonttype": 42, "svg.fonttype": "none", "savefig.facecolor": "white",
}


def canvas(count):
    """Set up the scale, key and the two aligned numerical columns."""
    fig, ax = plt.subplots(figsize=(9, 1.05 + count * 0.37))
    fig.subplots_adjust(left=0.245, right=0.715, top=0.866, bottom=0.105)
    ax.set(xlim=(38, 110), ylim=(count-0.45, -0.55), yticks=[])
    ax.set_xticks([40, 60, 80, 100])
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
    ax.tick_params(length=0, pad=6)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.grid(axis="x", lw=0.6, color="#D4DEE6")
    ax.axvline(100, color=INK, lw=1.05, zorder=2)
    ax.axvspan(100, 110, color="#F3F5F7", zorder=0)
    key = [
        Line2D([], [], color=BLUE, marker="o", ls="none", ms=7, label="Our Method"),
        Line2D([], [], color=GRAY, marker="D", mfc="white", mew=1.3, ls="none",
               ms=6, label="High-Fidelity Validation"),
    ]
    fig.legend(handles=key, loc="upper left", bbox_to_anchor=(0.008, 0.981),
               ncol=2, frameon=False, handlelength=1, handletextpad=0.4,
               columnspacing=1.6)
    for x, label in [(0.673, "Share of limit"), (0.830, "Limit"), (0.972, "HF value")]:
        fig.text(x, 0.936, label, ha="right", va="center")
    return fig, ax


@mpl.rc_context(STYLE)
def plot(bounds, output):
    """Each marker is a percentage of the row's bound. Show raw HF values too."""
    fig, ax = canvas(len(bounds))
    for i, row in enumerate(bounds):
        prediction = 100 * row.predicted / row.limit
        validation = 100 * row.hf / row.limit
        if not (38 <= min(prediction, validation) <= max(prediction, validation) <= 110):
            raise ValueError(f"{row.quantity} is outside the study's plot range")
        axis = ax.get_yaxis_transform()
        ax.text(-0.475, i, row.quantity, va="center", transform=axis)
        ax.plot([prediction, validation], [i - 0.13, i + 0.13], zorder=3,
                lw=1.1, color="#9DAFBE")
        ax.plot(prediction, i - 0.13, "o", ms=6.8, color=BLUE, zorder=4)
        ax.plot(validation, i + 0.13, "D", ms=6, mfc="white", mec=GRAY,
                mew=1.3, zorder=4)
        ax.text(1.245, i, f"{row.limit:g}", va="center", ha="right", transform=axis)
        ax.text(1.547, i, f"{row.hf:.3f}".rstrip("0").rstrip("."),
                va="center", ha="right", transform=axis)
        if row.hf > row.limit:
            ax.text(1.55, i - 0.1, "†", transform=axis, va="center")
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=210)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", default="local/limits.png",
                        help="Output path ending in .png, .svg or .pdf")
    plot(read_bounds(), parser.parse_args().output)
