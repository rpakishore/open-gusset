"""docs/media/specimen-curves.png: FE load-shortening curves of the 5 Alberta specimens.

Data: data/specimens/coarse-mesh-both-axes.jsonl (brace axis through the chamfer midpoint). The test peak is a
horizontal line: the tests measured a different displacement, so only the peak compares.
"""

import matplotlib.pyplot as plt
from _common import NAMES, SPEC, both, specimen_runs, style, title

runs = {n: specimen_runs()[(n, "mid")] for n in NAMES}


def draw(c):
    fig, axes = plt.subplots(1, 5, figsize=(13, 3.9), sharey=False)
    fig.patch.set_facecolor(c["surface"])
    fig.subplots_adjust(left=0.05, right=0.99, top=0.74, bottom=0.17, wspace=0.32)
    for ax, n in zip(axes, NAMES, strict=True):
        r = runs[n]
        d, p = zip((0.0, 0.0), *r["curve"], strict=True)  # the run starts unloaded
        style(ax, c)
        ax.plot(d, p, color=c["s1"], linewidth=2, zorder=3)
        ax.scatter([r["Pu_disp_mm"]], [r["Pu_kN"]], s=50, color=c["s1"], edgecolor=c["surface"], linewidth=2, zorder=4)
        ax.axhline(r["test_Pu_kN"], color=c["s2"], linewidth=1.5, zorder=2)
        top = max(r["test_Pu_kN"], r["Pu_kN"]) * 1.25
        ax.set_ylim(0, top)
        ax.set_xlim(0, max(d) * 1.02)
        # Test label at the right end above its line; FE label right of and below the peak.
        tx, ty = max(d), r["test_Pu_kN"] + 0.03 * top
        ax.text(tx, ty, f"test {r['test_Pu_kN']:.0f}", color=c["text"], fontsize=9.5, ha="right")
        fx, fy = r["Pu_disp_mm"] + 0.04 * max(d), r["Pu_kN"] - 0.12 * top
        ax.text(fx, fy, f"FE {r['Pu_kN']:.0f}", color=c["text"], fontsize=9.5, ha="left")
        ax.set_title(f"{n}  t = {SPEC[n].t} mm", fontsize=11, loc="left", color=c["text"])
        ax.set_xlabel("Shortening (mm)")
    axes[0].set_ylabel("Axial load (kN)")
    title(fig, c, "FE load-shortening curves", "Blue: FE curve and its peak. Orange: peak load measured in the test.")
    return fig


both(draw, "specimen-curves")
