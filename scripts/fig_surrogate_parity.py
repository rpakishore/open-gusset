"""docs/media/surrogate-parity.png: surrogate and hand-method Pcr against FE on the 50 held-out plates.

Data: data/runs/elastic.jsonl. Refits the final surrogate (log inputs, 32x32, alpha from
data/runs/summary.json, 10 seeds) on e000-e149 and predicts e150-e199.
"""

import numpy as np
from _common import both, figure, rows, style, summary, title

from open_gusset.surrogate import Ens, mape

el = sorted(rows("runs/elastic.jsonl"), key=lambda r: r["id"])
train = [r for r in el if int(r["id"][1:]) < 150]
test = [r for r in el if int(r["id"][1:]) >= 150]
cfg = summary()["mlp-log"]
model = Ens(True, tuple(cfg["hidden"]), cfg["alpha"]).fit(train, np.array([r["Pcr_kN"] for r in train]))
fe = np.array([r["Pcr_kN"] for r in test])
pred = model.predict(test)
hand = np.array([r["hand"]["Pe_kN"] for r in test])
m_sur, m_hand = mape(fe, pred), mape(fe, hand)
print(f"surrogate MAPE {m_sur:.2f}% (summary.json {cfg['test_mape']:.2f}%), hand K=0.65 MAPE {m_hand:.1f}%")
assert abs(m_sur - cfg["test_mape"]) < 1e-6


def draw(c):
    fig, ax = figure(c, figsize=(7.2, 6.6))
    fig.subplots_adjust(left=0.13, right=0.96, top=0.85, bottom=0.1)
    style(ax, c)
    lo, hi = 1e2, 1e6
    x = np.array([lo, hi])
    ax.fill_between(x, 0.9 * x, 1.1 * x, color=c["band"], linewidth=0, zorder=0)
    ax.plot(x, x, color=c["muted"], linewidth=1, zorder=1)
    ax.scatter(
        fe,
        hand,
        s=40,
        marker="s",
        color=c["s2"],
        edgecolor=c["surface"],
        linewidth=1.5,
        zorder=3,
        label=f"Hand method, Thornton K = 0.65: {m_hand:.1f}% MAPE",
    )
    ax.scatter(
        fe,
        pred,
        s=48,
        marker="o",
        color=c["s1"],
        edgecolor=c["surface"],
        linewidth=1.5,
        zorder=4,
        label=f"Surrogate (MLP): {m_sur:.2f}% MAPE",
    )
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_aspect("equal")
    ax.set_xlabel("FE elastic buckling load Pcr (kN)")
    ax.set_ylabel("Predicted Pcr (kN)")
    ax.text(4.5e5, 4.5e5 * 0.6, "±10%", color=c["muted"], fontsize=10, rotation=45, ha="center", va="center")
    ax.legend(loc="upper left", frameon=False, fontsize=10, labelcolor=c["text"])
    title(
        fig,
        c,
        "Elastic buckling load, 50 held-out plates",
        "Each point is one plate the surrogate never saw. On the diagonal = exact.",
    )
    return fig


both(draw, "surrogate-parity")
