"""docs/media/hero.gif: GP1 deforming out of plane as the load rises, beside its load-shortening curve.

Runs GP1 at the coarse mesh (needs CalculiX), then reruns the nonlinear step with the
displacement of every node printed at each increment. The extra output request is the only
change to the input; the curve must match data/specimens/coarse-mesh-both-axes.jsonl.
The field is cached in work/hero/field.npz; delete it to rerun CalculiX.
"""

import os
import re
import shutil

import matplotlib.pyplot as plt
import numpy as np
from _common import MEDIA, NAMES, ROOT, THEMES, specimen_runs
from matplotlib.animation import FuncAnimation, PillowWriter
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

from open_gusset import model
from open_gusset.hand import hand_method
from open_gusset.specimens import SPEC, build

assert "GP1" in NAMES
SCALE = 25  # out-of-plane magnification
work = ROOT / "work" / "hero"
cache = work / "field.npz"
ref = specimen_runs()[("GP1", "corner")]

if not cache.exists():
    if shutil.which(os.environ.get("CCX", "ccx")) is None:
        raise SystemExit("CalculiX not found: install calculix-ccx or set CCX (see docs/calculix-notes.md)")
    work.mkdir(parents=True, exist_ok=True)
    gp = build("GP1", mesh=16.0)
    r = model.analyse(gp, workdir=work, nonlinear=True, amp=hand_method(gp)["Lavg"] / 100, keep=True)
    assert abs(r["Pu_kN"] - ref["Pu_kN"]) < 0.01, (r["Pu_kN"], ref["Pu_kN"])
    inp = (work / "nl.inp").read_text().replace("*END STEP", "*NODE PRINT, NSET=NALL\nU\n*END STEP")
    (work / "nl.inp").write_text(inp)
    assert model.run_ccx(work / "nl.inp")["ok"]
    dat = (work / "nl.dat").read_text()
    curve = np.array(model.parse_curve(work / "nl.dat", gp.theta))
    # Initial (imperfect) coordinates and the S8R connectivity from the input file.
    node_blk = inp.split("*NODE, NSET=NALL\n", 1)[1].split("*", 1)[0]
    nodes = np.array([[float(x) for x in ln.split(",")] for ln in node_blk.strip().splitlines()])
    el_blk = inp.split("*ELEMENT, TYPE=S8R, ELSET=EPLATE\n", 1)[1].split("*", 1)[0]
    conn = np.array([[int(x) for x in ln.split(",")[1:]] for ln in el_blk.strip().splitlines()])
    blocks = re.split(r"displacements \(vx,vy,vz\) for set NALL[^\n]*\n", dat)[1:]
    ids = nodes[:, 0].astype(int)
    frames = []
    for b in blocks:
        u = {}
        for ln in b.splitlines():
            p = ln.split()
            if len(p) == 4 and p[0].isdigit():
                u[int(p[0])] = [float(x) for x in p[1:]]
            elif u and p:
                break
        frames.append([u[i] for i in ids])
    np.savez(cache, nodes=nodes, conn=conn, frames=np.array(frames), curve=curve)

z = np.load(cache)
nodes, conn, frames, curve = z["nodes"], z["conn"], z["frames"], z["curve"]
assert len(frames) == len(curve)
assert len(curve) == len(ref["curve"]), "increment count differs from the committed run"
assert np.allclose(curve, np.array(ref["curve"]), atol=0.01), "curve differs from the committed run"
pos = {int(t): i for i, t in enumerate(nodes[:, 0])}
order = [0, 4, 1, 5, 2, 6, 3, 7]
quad_idx = np.array([[pos[int(row[k])] for k in order] for row in conn])
xyz0 = nodes[:, 1:]
peak = int(np.argmax(curve[:, 1]))
wmax = max(abs(f[:, 2] + xyz0[:, 2]).max() for f in frames)
ZLIM = 1.1 * SCALE * wmax  # z axis range, mm, at the drawn magnification
print(f"{len(frames)} increments, peak {curve[peak, 1]:.0f} kN at {curve[peak, 0]:.2f} mm, max |w| {wmax:.1f} mm")
seq = list(range(len(frames))) + [len(frames) - 1] * 10  # hold the last frame


def render(theme: str) -> None:
    c = THEMES[theme]
    cmap = plt.get_cmap("Blues" if theme == "light" else "Blues_r")
    fig = plt.figure(figsize=(9.6, 4.6), dpi=90)
    fig.patch.set_facecolor(c["surface"])
    ax3 = fig.add_axes([-0.02, 0.0, 0.58, 0.9], projection="3d")
    ax2 = fig.add_axes([0.6, 0.16, 0.37, 0.66])
    fig.text(
        0.02,
        0.95,
        f"GP1: {SPEC['GP1'][1]} mm plate in compression",
        fontsize=14,
        fontweight="bold",
        color=c["text"],
        va="top",
    )
    fig.text(0.02, 0.885, f"Out-of-plane displacement x{SCALE}", fontsize=10.5, color=c["muted"], va="top")
    ax3.set_facecolor(c["surface"])
    ax3.set_axis_off()
    ax3.view_init(elev=28, azim=-62)
    ax3.set_box_aspect((1, 0.8, 2 * ZLIM / 500), zoom=1.0)  # same scale on x, y and z
    ax2.set_facecolor(c["surface"])
    for s in ("top", "right"):
        ax2.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax2.spines[s].set_color(c["grid"])
    ax2.tick_params(colors=c["muted"], labelsize=9.5, length=0, pad=5)
    ax2.grid(True, color=c["grid"], linewidth=0.8)
    ax2.set_xlim(0, curve[:, 0].max() * 1.03)
    ax2.set_ylim(0, 2300)
    ax2.set_xlabel("Shortening along the brace (mm)", color=c["muted"], fontsize=10)
    ax2.set_ylabel("Axial load (kN)", color=c["muted"], fontsize=10)
    ax2.axhline(ref["test_Pu_kN"], color=c["s2"], linewidth=1.5)
    ax2.text(
        curve[:, 0].max(),
        ref["test_Pu_kN"] + 50,
        f"test peak {ref['test_Pu_kN']:.0f} kN",
        color=c["text"],
        fontsize=9.5,
        ha="right",
    )
    (line,) = ax2.plot([], [], color=c["s1"], linewidth=2.2)
    dot = ax2.scatter([], [], s=55, color=c["s1"], edgecolor=c["surface"], linewidth=2, zorder=4)
    label = ax2.text(0.04, 0.06, "", transform=ax2.transAxes, color=c["text"], fontsize=10)
    poly = Poly3DCollection([], edgecolor=c["muted"], linewidth=0.15)
    ax3.add_collection3d(poly)
    ax3.set_xlim(0, 500)
    ax3.set_ylim(0, 400)
    ax3.set_zlim(-ZLIM, ZLIM)

    def update(k):
        w = frames[k][:, 2] + xyz0[:, 2]
        pts = np.column_stack([xyz0[:, 0] + frames[k][:, 0], xyz0[:, 1] + frames[k][:, 1], SCALE * w])
        poly.set_verts(pts[quad_idx])
        poly.set_facecolor(cmap(0.25 + 0.7 * np.abs(w[quad_idx].mean(axis=1)) / wmax))
        line.set_data([0.0, *curve[: k + 1, 0]], [0.0, *curve[: k + 1, 1]])  # the run starts unloaded
        dot.set_offsets([curve[k]])
        tag = "  peak" if k == peak else ("  after peak" if k > peak else "")
        label.set_text(f"{curve[k, 1]:.0f} kN{tag}")
        return poly, line, dot, label

    anim = FuncAnimation(fig, update, frames=seq, blit=False)
    path = MEDIA / ("hero.gif" if theme == "light" else f"hero-{theme}.gif")
    anim.save(path, writer=PillowWriter(fps=6), savefig_kwargs={"facecolor": c["surface"]})
    plt.close(fig)
    print("wrote", path.relative_to(ROOT), f"{path.stat().st_size / 1e6:.1f} MB")


for theme in THEMES:
    render(theme)
