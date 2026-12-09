"""docs/media/mesh.png: the GP1 coarse mesh (16 mm S8R shells) with the rigid footprint shaded.

Meshes with open_gusset.model.mesh; needs only the gmsh wheel, not CalculiX.
"""

import numpy as np
from _common import both, figure, title
from matplotlib.collections import PolyCollection

from open_gusset import model
from open_gusset.specimens import build

gp = build("GP1", mesh=16.0)
tags, xyz, conn, patch, frame = model.mesh(gp)
pos = {int(t): i for i, t in enumerate(tags)}
in_patch = {int(t) for t in patch}
# Each S8R edge passes corner, mid-side, corner: draw all 8 nodes in order.
order = [0, 4, 1, 5, 2, 6, 3, 7]
quads = [xyz[[pos[int(row[k])] for k in order], :2] for row in conn]
foot = np.array([all(int(k) in in_patch for k in row) for row in conn])
fx = np.array([xyz[pos[int(t)], :2] for t in frame])
print(f"{len(tags)} nodes, {len(conn)} elements, {foot.sum()} in the rigid footprint, {len(frame)} frame nodes")


def draw(c):
    fig, ax = figure(c, figsize=(7.2, 6.4))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.86, bottom=0.02)
    ax.set_facecolor(c["surface"])
    ax.axis("off")
    ax.set_aspect("equal")
    faces = [c["s1"] if f else c["band"] for f in foot]
    ax.add_collection(PolyCollection(quads, facecolors=faces, edgecolors=c["muted"], linewidths=0.5, alpha=1.0))
    ax.scatter(fx[:, 0], fx[:, 1], s=6, color=c["s2"], zorder=3)
    ax.text(250, -22, "frame edges (orange): every node clamped", ha="center", va="top", fontsize=10, color=c["text"])
    ax.annotate(
        "rigid footprint (blue):\ntied to one master node",
        xy=(300, 330),
        xytext=(60, 455),
        fontsize=10,
        color=c["text"],
        ha="left",
        va="center",
        arrowprops={"arrowstyle": "-", "color": c["muted"], "lw": 0.9, "shrinkA": 2, "shrinkB": 0},
    )
    ax.set_xlim(-20, 520)
    ax.set_ylim(-60, 520)
    title(fig, c, "GP1 mesh", f"{len(conn)} quadratic shell elements (S8R), {len(tags)} nodes, 16 mm target size.")
    return fig


both(draw, "mesh")
