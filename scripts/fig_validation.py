"""docs/media/validation.png: FE and S16/Thornton capacity against the 5 Alberta tests.

Data: data/specimens/coarse-mesh-both-axes.jsonl (corner brace axis).
"""

import numpy as np
from _common import NAMES, both, figure, specimen_runs, style, title

runs = {n: specimen_runs()[(n, "corner")] for n in NAMES}
test = np.array([runs[n]["test_Pu_kN"] for n in NAMES])
fe = np.array([runs[n]["Pu_kN"] for n in NAMES])
s16 = np.array([runs[n]["hand"]["Cr_kN"] for n in NAMES])
mae = np.mean(np.abs(fe / test - 1)) * 100
print(f"FE mean abs error {mae:.1f}%, S16/test mean {np.mean(s16 / test):.2f}")


def draw(c):
    fig, ax = figure(c, figsize=(7.2, 6.4))
    fig.subplots_adjust(left=0.13, right=0.96, top=0.85, bottom=0.1)
    style(ax, c)
    lim = 2200
    x = np.array([0, lim])
    ax.fill_between(x, 0.9 * x, 1.1 * x, color=c["band"], linewidth=0, zorder=0)
    ax.plot(x, x, color=c["muted"], linewidth=1, zorder=1)
    ax.text(300, 300 * 1.1 + 70, "±10% of test", color=c["muted"], fontsize=10, rotation=45, ha="center", va="center")
    ax.scatter(
        test,
        s16,
        s=70,
        marker="s",
        color=c["s2"],
        edgecolor=c["surface"],
        linewidth=2,
        zorder=3,
        label="S16 / Thornton hand method",
    )
    ax.scatter(
        test, fe, s=90, marker="o", color=c["s1"], edgecolor=c["surface"], linewidth=2, zorder=4, label="FE, this model"
    )
    for n, xt, yf in zip(NAMES, test, fe, strict=True):
        dx, dy, ha = -10, 0, "right"
        ax.annotate(
            f"{n} {100 * (yf / xt - 1):+.1f}%",
            (xt, yf),
            xytext=(dx, dy),
            textcoords="offset points",
            ha=ha,
            va="center",
            fontsize=10,
            color=c["text"],
        )
    ax.set_xlim(0, lim)
    ax.set_ylim(0, lim)
    ax.set_aspect("equal")
    ax.set_xlabel("Measured capacity in the test (kN)")
    ax.set_ylabel("Predicted capacity (kN)")
    ax.legend(loc="upper left", frameon=False, fontsize=10, labelcolor=c["text"])
    title(
        fig,
        c,
        "FE vs test: 5 Alberta gusset plates",
        f"FE mean absolute error {mae:.1f}%. The hand method predicts {np.mean(s16 / test):.2f} of the test load.",
    )
    return fig


both(draw, "validation")
