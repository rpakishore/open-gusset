"""docs/media/s16-ratio.png: S16 / Thornton resistance over FE capacity on the 50 nonlinear plates.

Data: data/runs/nonlinear.jsonl (coarse mesh). Hollow markers: the FE curve ends on a yield
plateau rather than a peak (see open_gusset.surrogate.classify).
"""

import numpy as np
from _common import both, figure, rows, style, summary, title

from open_gusset.surrogate import classify

nl = rows("runs/nonlinear.jsonl")
for r in nl:
    r["kind_pu"] = classify(r)
    r["ratio"] = r["hand"]["Cr_kN"] / r["Pu_kN"]
ratio = np.array([r["ratio"] for r in nl])
mean, cov = ratio.mean(), ratio.std() / ratio.mean()
s = summary()["nonlinear"]["s16_over_fe"]
assert abs(mean - s["mean"]) < 1e-9 and abs(cov - s["cov"]) < 1e-9
n_plateau = sum(r["kind_pu"] == "plateau" for r in nl)
print(f"mean {mean:.2f}, COV {cov:.2f}, range {ratio.min():.2f}-{ratio.max():.2f}, plateau {n_plateau}")


def draw(c):
    fig, ax = figure(c, figsize=(8, 5.2))
    fig.subplots_adjust(left=0.1, right=0.97, top=0.8, bottom=0.12)
    style(ax, c)
    ax.axhline(1.0, color=c["muted"], linewidth=1, zorder=1)
    ax.text(98, 1.0 + 0.02, "hand = FE", color=c["muted"], fontsize=9.5, ha="right", va="bottom")
    ax.axhline(mean, color=c["s2"], linewidth=1.5, zorder=1)
    for frame, col, mk in (("clamped", c["s1"], "o"), ("pinned", c["s3"], "D")):
        for kind, fill in (("limit", True), ("plateau", False)):
            sel = [r for r in nl if r["frame"] == frame and r["kind_pu"] == kind]
            ax.scatter(
                [r["hand"]["klr"] for r in sel],
                [r["ratio"] for r in sel],
                s=46 if mk == "o" else 38,
                marker=mk,
                facecolor=col if fill else c["surface"],
                edgecolor=col,
                linewidth=1.6,
                zorder=3,
                label=f"{frame} frame edges, {'peak' if kind == 'limit' else 'yield plateau'}",
            )
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 1.1)
    ax.set_xlabel("Thornton strip slenderness K Lavg / r")
    ax.set_ylabel("S16 Cr / FE Pu")
    ax.legend(loc="lower left", ncol=2, frameon=False, fontsize=9.5, labelcolor=c["text"])
    title(
        fig,
        c,
        "Hand method vs FE capacity",
        f"S16 Cr (Thornton strip, K = 0.65) over FE capacity, {len(nl)} synthetic plates. Orange: mean {mean:.2f}, COV {cov:.2f}.",
    )
    return fig


both(draw, "s16-ratio")
