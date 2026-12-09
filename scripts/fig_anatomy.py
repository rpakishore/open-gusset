"""docs/media/gusset-anatomy.svg: the GP1 plate with every feature the model and hand method use.

Drawn from the model's own geometry (open_gusset.specimens.build("GP1")) and hand method,
not from the SER 194 drawing.
"""

import matplotlib.pyplot as plt
import numpy as np
from _common import MEDIA, ROOT, THEMES
from matplotlib.patches import Circle, Polygon

from open_gusset.hand import hand_method
from open_gusset.specimens import build

plt.rcParams["svg.fonttype"] = "none"
plt.rcParams["font.family"] = "sans-serif"

gp = build("GP1")
hm = hand_method(gp)
u, v = gp.u, gp.v
rows_s = [gp.s_w + 70.0 * k for k in range(4)]  # bolt rows along the axis, frame side first
bolts = [gp.at(s, n) for s in rows_s for n in (-gp.g / 2, gp.g / 2)]
half_w = hm["whitmore"] / 2
assert hm["whitmore"] == gp.whitmore, "drawing assumes the Whitmore section is not clipped"
w_ends = [gp.at(gp.s_w, half_w), gp.at(gp.s_w, -half_w)]
print(
    f"Whitmore {hm['whitmore']:.1f} mm, L1 {hm['L1']:.0f}, L2 {hm['L2']:.0f}, L3 {hm['L3']:.0f}, Lavg {hm['Lavg']:.0f}"
)


def draw(c):
    fig, ax = plt.subplots(figsize=(8.6, 7.6))
    fig.patch.set_facecolor(c["surface"])
    ax.set_facecolor(c["surface"])
    ax.set_aspect("equal")
    ax.axis("off")
    plate = Polygon(gp.poly, closed=True, facecolor=c["band"], edgecolor=c["text"], linewidth=1.6, zorder=1)
    ax.add_patch(plate)
    # Frame edges: welded to the column (x = 0) and the beam (y = 0).
    for x0, y0, x1, y1 in ((0, 0, 0, 400), (0, 0, 500, 0)):
        ax.plot([x0, x1], [y0, y1], color=c["text"], linewidth=4, solid_capstyle="butt", zorder=3)
    for k in np.arange(0, 400, 25):
        ax.plot([0, -14], [k, k - 14], color=c["muted"], linewidth=1, zorder=2)
    for k in np.arange(25, 525, 25):
        ax.plot([k, k - 14], [0, -14], color=c["muted"], linewidth=1, zorder=2)
    ax.text(-30, 200, "column face\n(clamped)", rotation=90, ha="center", va="center", fontsize=10, color=c["text"])
    ax.text(250, -38, "beam face (clamped)", ha="center", va="center", fontsize=10, color=c["text"])
    # Rigid footprint: bolt group plus edge distances, clipped to the plate.
    fp = [
        gp.at(gp.patch_s[0], -gp.patch_n),
        gp.at(gp.patch_s[1], -gp.patch_n),
        gp.at(gp.patch_s[1] + 60, -gp.patch_n),
        gp.at(gp.patch_s[1] + 60, gp.patch_n),
        gp.at(gp.patch_s[1], gp.patch_n),
        gp.at(gp.patch_s[0], gp.patch_n),
    ]
    foot = Polygon(fp, closed=True, facecolor=c["s1"], alpha=0.22, edgecolor="none", zorder=2)
    ax.add_patch(foot)
    foot.set_clip_path(plate)
    # Brace axis through the chamfer midpoint.
    a, b = gp.at(-30, 0), gp.at(640, 0)
    ax.plot([a[0], b[0]], [a[1], b[1]], color=c["s1"], linewidth=1.3, linestyle=(0, (12, 4, 2, 4)), zorder=4)
    tip = gp.at(640, 0)
    ax.text(tip[0] + 8, tip[1] + 8, f"brace axis\n{gp.theta:.0f} deg", fontsize=10, color=c["text"], ha="left")
    # Bolts.
    for p in bolts:
        ax.add_patch(Circle(p, 9, facecolor=c["surface"], edgecolor=c["text"], linewidth=1.4, zorder=6))
    # Whitmore spread: 30 deg from the first bolt row to the last.
    for sgn in (1, -1):
        p0 = gp.at(rows_s[-1], sgn * gp.g / 2)
        p1 = gp.at(gp.s_w, sgn * half_w)
        ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color=c["s2"], linewidth=1.2, zorder=5)
    ax.plot([w_ends[0][0], w_ends[1][0]], [w_ends[0][1], w_ends[1][1]], color=c["s2"], linewidth=2.6, zorder=5)
    # Thornton lengths from the Whitmore section back to the frame.
    for n, key in ((0.0, "L1"), (half_w - 1e-6, "L2"), (-(half_w - 1e-6), "L3")):
        p = gp.at(gp.s_w, n)
        q = p - hm[key] * u
        ax.annotate(
            "",
            xy=q,
            xytext=p,
            arrowprops={"arrowstyle": "<->", "color": c["s3"], "lw": 1.6, "shrinkA": 0, "shrinkB": 0},
            zorder=5,
        )
        m = (p + q) / 2 + 20 * v * (1 if n >= 0 else -1) * (0 if key == "L1" else 1)
        ax.text(
            m[0] + (16 if key == "L1" else 0),
            m[1] - (16 if key == "L1" else 0),
            f"{key} {hm[key]:.0f}",
            fontsize=10,
            color=c["text"],
            ha="center",
            va="center",
            rotation=gp.theta,
            bbox={"facecolor": c["band"], "edgecolor": "none", "pad": 1.5},
            zorder=7,
        )
    # Callouts.
    callouts = [
        (gp.at(gp.s_w, -half_w), (430, 90), f"Whitmore section\n{hm['whitmore']:.0f} mm wide"),
        (gp.at(rows_s[2], gp.g / 2), (150, 470), "bolt group\n2 lines x 4 rows, M22"),
        (gp.at(gp.patch_s[0] + 20, gp.patch_n - 8), (20, 430), "rigid footprint\n(splice: moves as one piece)"),
        ((440, 337), (540, 300), "free edges"),
    ]
    for p, t, text in callouts:
        ax.annotate(
            text,
            xy=p,
            xytext=t,
            fontsize=10,
            color=c["text"],
            ha="left",
            va="center",
            arrowprops={"arrowstyle": "-", "color": c["muted"], "lw": 0.9, "shrinkA": 2, "shrinkB": 2},
            zorder=8,
        )
    ax.set_xlim(-60, 640)
    ax.set_ylim(-60, 560)
    fig.text(0.02, 0.97, "Anatomy of the GP1 test plate", fontsize=14, fontweight="bold", color=c["text"], va="top")
    fig.text(
        0.02,
        0.93,
        f"500 x 400 x {gp.t} mm. Thornton strip: Lavg = (L1 + L2 + L3) / 3 = {hm['Lavg']:.0f} mm.",
        fontsize=10.5,
        color=c["muted"],
        va="top",
    )
    fig.subplots_adjust(left=0.01, right=0.99, top=0.9, bottom=0.01)
    return fig


for theme, c in THEMES.items():
    fig = draw(c)
    path = MEDIA / ("gusset-anatomy.svg" if theme == "light" else f"gusset-anatomy-{theme}.svg")
    fig.savefig(path, facecolor=fig.get_facecolor(), metadata={"Date": None})
    plt.close(fig)
    print("wrote", path.relative_to(ROOT))
