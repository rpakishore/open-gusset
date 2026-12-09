"""docs/media/error-by-regime.png: FE error against the test, one row per scoring group.

Groups are the protocol's regimes (docs/validation-protocol.md). Each dot is one test; the
bar is the group mean. Data: data/specimens/coarse-mesh-both-axes.jsonl and
data/specimens/validation-v2.jsonl, brace axis through the chamfer midpoint.
"""

import numpy as np
from _common import all_runs, both, figure, regimes, style, title

from open_gusset.specimens import PRIMARY_AXIS, SPEC

runs = {n: r for (n, ax), r in all_runs().items() if ax == PRIMARY_AXIS}
err = {n: 100 * (runs[n]["Pu_kN"] / runs[n]["test_Pu_kN"] - 1) for n in SPEC}
ORDER = [
    ("Brace end", ["sway", "held out of plane"]),
    ("Brace angle", ["45 deg", "30 deg"]),
    ("Thickness", ["thick", "thin"]),
    ("Series", ["GP", "SP", "AP", "MP3B", "Hu"]),
    ("Specimen history", ["first test", "second test"]),
]
rows = []
for regime, groups in ORDER:
    assert {regimes(n)[regime] for n in SPEC} == set(groups), regime
    for g in groups:
        members = [n for n in SPEC if regimes(n)[regime] == g]
        rows.append((regime, g, members))
        e = np.array([err[n] for n in members])
        print(f"{regime:17s} {g:18s} n={len(e):2d} mean {e.mean():+6.1f}%  MAE {np.abs(e).mean():5.1f}%")


def draw(c):
    fig, ax = figure(c, figsize=(8.4, 7.4))
    fig.subplots_adjust(left=0.3, right=0.97, top=0.86, bottom=0.09)
    style(ax, c)
    ax.grid(axis="y", visible=False)
    ax.axvspan(-10, 10, color=c["band"], linewidth=0, zorder=0)
    ax.axvline(0, color=c["muted"], linewidth=1, zorder=1)
    y, labels, ypos, prev = 0.0, [], [], None
    for regime, g, members in rows:
        if prev is not None and regime != prev:
            y += 0.6  # gap between regimes
        prev = regime
        e = np.array([err[n] for n in members])
        jitter = np.linspace(-0.18, 0.18, len(e)) if len(e) > 1 else np.zeros(1)
        ax.scatter(e, y + jitter, s=46, color=c["s1"], edgecolor=c["surface"], linewidth=1.5, zorder=3)
        ax.plot([e.mean(), e.mean()], [y - 0.32, y + 0.32], color=c["text"], linewidth=2.5, zorder=4)
        labels.append(
            f"{regime}: {g} ({len(e)})" if g == next(r[1] for r in rows if r[0] == regime) else f"{g} ({len(e)})"
        )
        ypos.append(y)
        y += 1
    ax.set_yticks(ypos, labels)
    ax.invert_yaxis()
    ax.set_xlabel("FE capacity vs test (%)")
    ax.text(9.6, -0.6, "±10% band", ha="right", va="bottom", fontsize=9.5, color=c["muted"])
    title(fig, c, "FE error by regime", "Dots: single tests. Black bar: group mean. Number of tests in brackets.")
    return fig


both(draw, "error-by-regime")
