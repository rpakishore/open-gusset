"""docs/media/axis-sensitivity.png: FE error against the test for both brace-axis positions.

All SER 194 tests (Hu's plates run on their drawn axis only). Data:
data/specimens/coarse-mesh-both-axes.jsonl and data/specimens/validation-v2.jsonl.
"""

import numpy as np
from _common import all_runs, both, figure, style, title

from open_gusset.specimens import SPEC

runs = all_runs()
NAMES = [n for n, s in SPEC.items() if s.series != "HC"]
err = {ax: np.array([runs[(n, ax)]["err_pct"] for n in NAMES]) for ax in ("mid", "corner")}
for ax, e in err.items():
    print(
        ax,
        " ".join(f"{n} {v:+.1f}" for n, v in zip(NAMES, e, strict=True)),
        f"| mean abs {np.mean(np.abs(e)):.1f}%, within 10%: {int(np.sum(np.abs(e) <= 10))}/{len(e)}",
    )
shift = np.max(np.abs(err["corner"] - err["mid"]))


def draw(c):
    fig, ax = figure(c, figsize=(8, 7.4))
    fig.subplots_adjust(left=0.12, right=0.97, top=0.84, bottom=0.08)
    style(ax, c)
    ax.grid(axis="y", visible=False)
    y = np.arange(len(NAMES))[::-1]
    ax.axvspan(-10, 10, color=c["band"], linewidth=0, zorder=0)
    ax.axvline(0, color=c["muted"], linewidth=1, zorder=1)
    for yi, a, b in zip(y, err["mid"], err["corner"], strict=True):
        ax.plot([a, b], [yi, yi], color=c["grid"], linewidth=3, zorder=2, solid_capstyle="round")
    ax.scatter(
        err["mid"],
        y,
        s=80,
        marker="o",
        color=c["s1"],
        edgecolor=c["surface"],
        linewidth=2,
        zorder=4,
        label="Axis through the chamfer midpoint (used)",
    )
    ax.scatter(
        err["corner"],
        y,
        s=80,
        marker="D",
        color=c["s3"],
        edgecolor=c["surface"],
        linewidth=2,
        zorder=4,
        label="Axis through the plate corner (version 1)",
    )
    ax.set_yticks(y, NAMES)
    ax.set_xlabel("FE capacity vs test (%)")
    ax.text(9.7, len(NAMES) - 0.55, "±10% band", ha="right", va="bottom", fontsize=9.5, color=c["muted"])
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=1, frameon=False, fontsize=10, labelcolor=c["text"])
    title(
        fig,
        c,
        "Where does the brace axis run?",
        f"SER 194 tests. Moving the axis changes single results by up to {shift:.0f} points.",
    )
    return fig


both(draw, "axis-sensitivity")
