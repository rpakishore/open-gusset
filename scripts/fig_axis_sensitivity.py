"""docs/media/axis-sensitivity.png: FE error against the test for both brace-axis positions.

Data: data/specimens/coarse-mesh-both-axes.jsonl.
"""

import numpy as np
from _common import NAMES, both, figure, specimen_runs, style, title

runs = specimen_runs()
err = {ax: np.array([runs[(n, ax)]["err_pct"] for n in NAMES]) for ax in ("corner", "mid")}
for ax, e in err.items():
    print(
        ax,
        " ".join(f"{n} {v:+.1f}" for n, v in zip(NAMES, e, strict=True)),
        f"| mean abs {np.mean(np.abs(e)):.1f}%, within 10%: {int(np.sum(np.abs(e) <= 10))}/5",
    )
shift = np.max(np.abs(err["corner"] - err["mid"]))


def draw(c):
    fig, ax = figure(c, figsize=(8, 4.6))
    fig.subplots_adjust(left=0.1, right=0.97, top=0.76, bottom=0.13)
    style(ax, c)
    ax.grid(axis="y", visible=False)
    y = np.arange(len(NAMES))[::-1]
    ax.axvspan(-10, 10, color=c["band"], linewidth=0, zorder=0)
    ax.axvline(0, color=c["muted"], linewidth=1, zorder=1)
    for yi, a, b in zip(y, err["corner"], err["mid"], strict=True):
        ax.plot([a, b], [yi, yi], color=c["grid"], linewidth=3, zorder=2, solid_capstyle="round")
    ax.scatter(
        err["corner"],
        y,
        s=90,
        marker="o",
        color=c["s1"],
        edgecolor=c["surface"],
        linewidth=2,
        zorder=4,
        label="Axis through the plate corner (used)",
    )
    ax.scatter(
        err["mid"],
        y,
        s=90,
        marker="D",
        color=c["s3"],
        edgecolor=c["surface"],
        linewidth=2,
        zorder=4,
        label="Axis through the chamfer midpoint",
    )
    for yi, a, b in zip(y, err["corner"], err["mid"], strict=True):
        lo, hi = (a, b) if a < b else (b, a)
        ax.text(lo - 0.8, yi, f"{lo:+.1f}%", ha="right", va="center", fontsize=9.5, color=c["text"])
        ax.text(hi + 0.8, yi, f"{hi:+.1f}%", ha="left", va="center", fontsize=9.5, color=c["text"])
    ax.set_yticks(y, NAMES)
    ax.tick_params(axis="y", labelsize=11, labelcolor=c["text"])
    ax.set_xlim(-17, 17)
    ax.set_ylim(-0.6, len(NAMES) - 0.4)
    ax.set_xlabel("FE capacity vs test (%)")
    ax.text(9.7, len(NAMES) - 0.55, "±10% band", ha="right", va="bottom", fontsize=9.5, color=c["muted"])
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=2, frameon=False, fontsize=10, labelcolor=c["text"])
    title(
        fig,
        c,
        "Where does the brace axis run?",
        f"SER 194 does not say. The choice moves single specimens by up to {shift:.0f} points.",
    )
    return fig


both(draw, "axis-sensitivity")
