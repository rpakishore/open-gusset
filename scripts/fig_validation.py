"""docs/media/validation.png: FE and S16/Thornton capacity against all 22 Alberta tests.

Data: data/specimens/coarse-mesh-both-axes.jsonl and data/specimens/validation-v2.jsonl,
brace axis through the chamfer midpoint (the protocol's primary axis).
"""

import numpy as np
from _common import all_runs, both, figure, style, title

from open_gusset.specimens import PRIMARY_AXIS, SPEC

runs = {n: r for (n, ax), r in all_runs().items() if ax == PRIMARY_AXIS}
names = list(SPEC)
assert set(names) == set(runs), set(names) ^ set(runs)
test = np.array([runs[n]["test_Pu_kN"] for n in names])
fe = np.array([runs[n]["Pu_kN"] for n in names])
s16 = np.array([runs[n]["hand"]["Cr_kN"] for n in names])
err = 100 * (fe / test - 1)
mae = np.mean(np.abs(err))
n10 = int(np.sum(np.abs(err) <= 10))
print(f"FE mean abs error {mae:.1f}%, within 10%: {n10} of {len(names)}, S16/test mean {np.mean(s16 / test):.2f}")


def draw(c):
    fig, ax = figure(c, figsize=(7.6, 7.0))
    fig.subplots_adjust(left=0.13, right=0.96, top=0.86, bottom=0.1)
    style(ax, c)
    lo, hi = 25, 3000
    x = np.geomspace(lo, hi, 50)
    ax.fill_between(x, 0.9 * x, 1.1 * x, color=c["band"], linewidth=0, zorder=0)
    ax.plot(x, x, color=c["muted"], linewidth=1, zorder=1)
    ax.text(48, 48 * 1.32, "±10% of test", color=c["muted"], fontsize=10, rotation=45, ha="center", va="center")
    ax.scatter(
        test,
        s16,
        s=60,
        marker="s",
        color=c["s2"],
        edgecolor=c["surface"],
        linewidth=2,
        zorder=3,
        label="S16 / Thornton hand method",
    )
    hu = np.array([SPEC[n].series == "HC" for n in names])
    ax.scatter(
        test[~hu],
        fe[~hu],
        s=80,
        marker="o",
        color=c["s1"],
        edgecolor=c["surface"],
        linewidth=2,
        zorder=4,
        label="FE, SER 194 tests",
    )
    ax.scatter(
        test[hu],
        fe[hu],
        s=80,
        marker="D",
        color=c["s3"],
        edgecolor=c["surface"],
        linewidth=2,
        zorder=4,
        label="FE, Hu tests",
    )
    # Label only the tests the model misses by more than 40%.
    for n, xt, yf, e in zip(names, test, fe, err, strict=True):
        if abs(e) > 40:
            ax.annotate(
                f"{n} {e:+.0f}%",
                (xt, yf),
                xytext=(-9, 0),
                textcoords="offset points",
                ha="right",
                va="center",
                fontsize=9.5,
                color=c["text"],
            )
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ticks = [30, 100, 300, 1000, 3000]
    ax.set_xticks(ticks, [str(t) for t in ticks])
    ax.set_yticks(ticks, [str(t) for t in ticks])
    ax.minorticks_off()
    ax.set_aspect("equal")
    ax.set_xlabel("Measured capacity in the test (kN)")
    ax.set_ylabel("Predicted capacity (kN)")
    ax.legend(loc="upper left", frameon=False, fontsize=10, labelcolor=c["text"])
    title(
        fig,
        c,
        f"FE vs test: {len(names)} Alberta gusset plate tests",
        f"FE mean absolute error {mae:.1f}%, {n10} of {len(names)} within 10%. "
        f"Hand method: {np.mean(s16 / test):.2f} of the test load on average.",
    )
    return fig


both(draw, "validation")
