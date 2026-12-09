"""Parametric steel gusset plate in compression: Gmsh mesh, CalculiX input, run, parse.

Units: N, mm, MPa. The plate lies in the x-y plane. Frame edges are the lines x=0 (column
face) and y=0 (beam face); the rest of the outline is free. The brace axis runs through the
work point `wp` at `theta` degrees from the beam (x axis). The brace footprint (bolt group plus
edge distances) is a rigid patch driven by one reference node on the brace axis.

Two analyses:
- `elastic`: linear eigenvalue buckling (`*BUCKLE`), reference load 1 kN along the brace
  axis toward the frame; the first factor is the elastic buckling load in kN.
- `nonlinear`: NLGEOM + elastic-perfectly-plastic steel, the first buckling mode as the
  initial imperfection, displacement control along the brace axis; the peak axial reaction
  is the capacity in kN.

External tools: `ccx` (CalculiX, env CCX) and the `gmsh` wheel. Nothing here touches the
network.
The hand method (Whitmore, Thornton, CSA S16) lives in `hand.py`.
"""

from __future__ import annotations

import dataclasses
import math
import os
import re
import resource
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

import numpy as np

from .hand import hand_method

E_STEEL = 200_000.0
NU = 0.3
TAN30 = math.tan(math.radians(30))
# The "coarse" mesh used for the published results: default element size times this.
COARSE = 1.6


@dataclasses.dataclass
class Gusset:
    """One gusset plate. `poly` is the outline (CCW, mm); patch is in brace coordinates."""

    t: float  # plate thickness
    theta: float  # brace angle from the beam, degrees
    poly: list[tuple[float, float]]  # outline, CCW
    wp: tuple[float, float]  # work point on the brace axis
    s_w: float  # brace-axis coordinate of the Whitmore section (last bolt row, frame side)
    lc: float  # connection length (first to last bolt row)
    g: float  # gauge between the outer bolt lines
    patch_s: tuple[float, float]  # rigid patch extent along the axis (s0, s1)
    patch_n: float  # rigid patch half width
    frame: str = "clamped"  # frame edges: clamped | pinned
    brace: str = "sway"  # brace end: sway (free out of plane) | nonsway
    brace_rot: str = "fixed"  # brace end rotation out of plane: fixed | free (a pinned brace end, sensitivity only)
    fy: float = 350.0
    e: float = E_STEEL
    mesh: float = 20.0  # target element size
    name: str = "g"

    @property
    def u(self) -> np.ndarray:
        a = math.radians(self.theta)
        return np.array([math.cos(a), math.sin(a)])

    @property
    def v(self) -> np.ndarray:
        a = math.radians(self.theta)
        return np.array([-math.sin(a), math.cos(a)])

    def at(self, s: float, n: float) -> np.ndarray:
        return np.asarray(self.wp) + s * self.u + n * self.v

    @property
    def whitmore(self) -> float:
        return self.g + 2 * self.lc * TAN30


def default_mesh(W: float, L: float) -> float:
    """Target element size of the synthetic family, mm: min(W, L) / 20, kept in 8 to 15."""
    return float(np.clip(min(W, L) / 20, 8, 15))


def make_param(
    t: float,
    W: float,
    L: float,
    theta: float,
    frame: str = "clamped",
    brace: str = "sway",
    fy: float = 350.0,
    mesh: float | None = None,
    name: str = "g",
) -> Gusset:
    """The synthetic family: corner gusset, brace axis through the plate corner.

    W: Whitmore width; L: Thornton L1 (Whitmore section centre to the frame corner along the
    axis); the connection length is 0.55 W, so the gauge is W - 2 (0.55 W) tan30 = 0.365 W.
    Edge distances are 40 mm. The free edges drop square to the frame from the two outer
    corners of the brace end.
    """
    lc = 0.55 * W
    g = W - 2 * lc * TAN30
    e = 40.0
    s_w = L
    s_end = s_w + lc + e
    n_half = g / 2 + e
    a = math.radians(theta)
    u = np.array([math.cos(a), math.sin(a)])
    v = np.array([-math.sin(a), math.cos(a)])
    p_minus = s_end * u - n_half * v
    p_plus = s_end * u + n_half * v
    if p_minus[1] <= 1 or p_plus[0] <= 1:
        raise ValueError("free edge does not meet the frame: L too short for this W and theta")
    # The brace footprint must stay clear of the frame (20 mm), so the tie and the edge
    # support never share a node and every Thornton length is positive.
    for nn in (-n_half, n_half):
        q = (s_w - e) * u + nn * v
        if q[0] < 20 or q[1] < 20:
            raise ValueError("brace footprint reaches the frame: L too short for this W and theta")
    poly = [
        (0.0, 0.0),
        (float(p_minus[0]), 0.0),
        (float(p_minus[0]), float(p_minus[1])),
        (float(p_plus[0]), float(p_plus[1])),
        (0.0, float(p_plus[1])),
    ]
    if mesh is None:
        mesh = default_mesh(W, L)
    return Gusset(
        t=t,
        theta=theta,
        poly=poly,
        wp=(0.0, 0.0),
        s_w=s_w,
        lc=lc,
        g=g,
        patch_s=(s_w - e, s_end),
        patch_n=n_half,
        frame=frame,
        brace=brace,
        fy=fy,
        mesh=mesh,
        name=name,
    )


# ---------------------------------------------------------------- geometry helpers


def _inside(poly: list[tuple[float, float]], x: float, y: float) -> bool:
    """Point in polygon (ray casting)."""
    hit = False
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            hit = not hit
    return hit


def _is_frame_edge(poly: list[tuple[float, float]], i: int, tol: float = 1e-6) -> bool:
    a, b = poly[i], poly[(i + 1) % len(poly)]
    return (abs(a[0]) < tol and abs(b[0]) < tol) or (abs(a[1]) < tol and abs(b[1]) < tol)


# ---------------------------------------------------------------- mesh


def mesh(gp: Gusset) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Return node ids, xyz (N,3), S8R connectivity (M,8, node ids), patch node ids, frame edge node ids."""
    import gmsh

    gmsh.initialize(["-nt", "1"])
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.model.add(gp.name)
        occ = gmsh.model.occ
        pts = [occ.addPoint(x, y, 0) for x, y in gp.poly]
        lines = [occ.addLine(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
        plate = occ.addPlaneSurface([occ.addCurveLoop(lines)])
        corners = [
            gp.at(gp.patch_s[0], -gp.patch_n),
            gp.at(gp.patch_s[1], -gp.patch_n),
            gp.at(gp.patch_s[1], gp.patch_n),
            gp.at(gp.patch_s[0], gp.patch_n),
        ]
        cp = [occ.addPoint(float(p[0]), float(p[1]), 0) for p in corners]
        cl = [occ.addLine(cp[i], cp[(i + 1) % 4]) for i in range(4)]
        patch = occ.addPlaneSurface([occ.addCurveLoop(cl)])
        out_dt, _ = occ.fragment([(2, plate)], [(2, patch)])
        # Drop any piece of the brace footprint that lies outside the plate outline (a splice
        # wider than the plate edge it crosses): only plate material is meshed.
        for dim, tag in out_dt:
            cx, cy, _ = occ.getCenterOfMass(dim, tag)
            if not _inside(gp.poly, cx, cy):
                occ.remove([(dim, tag)], recursive=True)
        occ.synchronize()
        gmsh.option.setNumber("Mesh.MeshSizeMax", gp.mesh)
        gmsh.option.setNumber("Mesh.MeshSizeMin", gp.mesh / 3)
        gmsh.option.setNumber("Mesh.RecombineAll", 1)
        gmsh.option.setNumber("Mesh.Algorithm", 8)  # frontal-Delaunay for quads
        gmsh.option.setNumber("Mesh.RecombinationAlgorithm", 1)
        gmsh.option.setNumber("Mesh.SubdivisionAlgorithm", 1)  # all quads
        gmsh.option.setNumber("Mesh.ElementOrder", 2)
        gmsh.option.setNumber("Mesh.SecondOrderIncomplete", 1)
        # Subdivision halves the size: ask for twice the target.
        gmsh.option.setNumber("Mesh.MeshSizeFactor", 2.0)
        gmsh.model.mesh.generate(2)
        tags, coords, _ = gmsh.model.mesh.getNodes()
        xyz = coords.reshape(-1, 3)
        etypes, _, enodes = gmsh.model.mesh.getElements(2)
        conn = None
        for et, en in zip(etypes, enodes, strict=True):
            if et == 16:  # 8-node quad
                conn = en.reshape(-1, 8).astype(np.int64)
            else:
                raise RuntimeError(f"unexpected element type {et}")
        assert conn is not None
    finally:
        gmsh.finalize()
    tags = tags.astype(np.int64)
    # Orientation: make every element's normal +z (signed area of the corner quad).
    pos = {int(t): i for i, t in enumerate(tags)}
    for row in conn:
        p = np.array([xyz[pos[int(k)]] for k in row[:4]])
        area = 0.5 * sum(p[i, 0] * p[(i + 1) % 4, 1] - p[(i + 1) % 4, 0] * p[i, 1] for i in range(4))
        if area < 0:
            row[:] = row[[0, 3, 2, 1, 7, 6, 5, 4]]
    # Patch nodes: inside the rigid rectangle (brace coordinates).
    rel = xyz[:, :2] - np.asarray(gp.wp)
    s = rel @ gp.u
    nn = rel @ gp.v
    tol = 1e-6
    in_patch = (s >= gp.patch_s[0] - tol) & (s <= gp.patch_s[1] + tol) & (np.abs(nn) <= gp.patch_n + tol)
    on_frame = np.zeros(len(tags), dtype=bool)
    for i in range(len(gp.poly)):
        if not _is_frame_edge(gp.poly, i):
            continue
        a = np.asarray(gp.poly[i])
        b = np.asarray(gp.poly[(i + 1) % len(gp.poly)])
        e = b - a
        ln = np.linalg.norm(e)
        d = xyz[:, :2] - a
        along = d @ e / ln
        perp = np.abs(d[:, 0] * e[1] - d[:, 1] * e[0]) / ln
        on_frame |= (perp < 1e-6) & (along > -1e-6) & (along < ln + 1e-6)
    return tags, xyz, conn, tags[in_patch], tags[on_frame]


# ---------------------------------------------------------------- CalculiX input


def _chunks(ids, k=8):
    ids = list(ids)
    for i in range(0, len(ids), k):
        yield ", ".join(str(int(x)) for x in ids[i : i + k])


def write_inp(
    gp: Gusset,
    path: Path,
    kind: str,
    imperfection: dict[int, np.ndarray] | None = None,
    amp: float = 0.0,
    disp: float = 10.0,
    layers: int = 4,
    inc: int = 300,
) -> dict:
    if gp.brace_rot not in ("fixed", "free"):
        raise ValueError(f"brace_rot must be 'fixed' or 'free', not {gp.brace_rot!r}")
    tags, xyz, conn, patch, frame = mesh(gp)
    if imperfection is not None:
        pos = {int(t): i for i, t in enumerate(tags)}
        zmax = max(abs(v[2]) for v in imperfection.values()) or 1.0
        for nid, vec in imperfection.items():
            if nid in pos:
                xyz[pos[nid]] += amp * vec / zmax
    ref = int(tags.max()) + 1
    rot = ref + 1
    c = gp.at((gp.patch_s[0] + gp.patch_s[1]) / 2, 0.0)
    if gp.brace_rot == "free":
        # A pinned brace end hinges where the brace meets the gusset: the chamfer end of the
        # footprint (SER 207 Fig. 2.2 puts the rotational restraint there).
        c = gp.at(gp.patch_s[1], 0.0)
    u = gp.u
    v = gp.v
    out = ["*HEADING", f"gusset {gp.name} {kind}", "*NODE, NSET=NALL"]
    out += [f"{int(t)}, {x:.6f}, {y:.6f}, {z:.6f}" for t, (x, y, z) in zip(tags, xyz, strict=True)]
    if kind == "elastic":
        out += [
            "*NODE, NSET=NREF",
            f"{ref}, {c[0]:.6f}, {c[1]:.6f}, 0.0",
            "*NODE, NSET=NROT",
            f"{rot}, {c[0]:.6f}, {c[1]:.6f}, 0.0",
        ]
    out += ["*ELEMENT, TYPE=S8R, ELSET=EPLATE"]
    out += [f"{i + 1}, " + ", ".join(str(int(k)) for k in row) for i, row in enumerate(conn)]
    master = int(patch[0])
    if gp.brace_rot == "free":
        # The master carries the hinge of a held brace end: a node at the chamfer end.
        s_all = (xyz[[{int(t): i for i, t in enumerate(tags)}[int(n)] for n in patch], :2] - np.asarray(gp.wp)) @ gp.u
        if s_all[0] < s_all.max() - 1e-6:
            master = int(patch[int(np.argmax(s_all))])
    out += [
        "*NSET, NSET=NPATCH",
        *_chunks(patch),
        "*NSET, NSET=NFRAME",
        *_chunks(frame),
        "*NSET, NSET=NMASTER",
        str(master),
    ]
    out += ["*MATERIAL, NAME=STEEL", "*ELASTIC", f"{gp.e}, {NU}"]
    if kind == "nonlinear":
        out += ["*PLASTIC", f"{gp.fy}, 0.0", f"{gp.fy * 1.0001}, 0.2"]
        out += ["*SHELL SECTION, ELSET=EPLATE, COMPOSITE"]
        out += [f"{gp.t / layers:.6f},, STEEL" for _ in range(layers)]
    else:
        out += ["*SHELL SECTION, ELSET=EPLATE, MATERIAL=STEEL", f"{gp.t}"]
    # The brace footprint translates as one piece (the brace gives the plate infinite
    # rotational restraint, as Yam and Cheng assumed). Elastic: a rigid body whose reference
    # node carries local axes (1 along the brace axis, 2 across it in plane), so the unit load
    # and the transverse hold are one DOF each. Nonlinear: linear *EQUATION ties to one master
    # node instead, because a *RIGID BODY stalls NLGEOM convergence in ccx 2.21 (linear rate
    # even in the elastic range); the prescribed master displacement moves the footprint
    # along the axis and holds it across.
    out += ["*BOUNDARY", "NFRAME, 1, 3" if gp.frame == "pinned" else "NFRAME, 1, 6"]
    if kind == "elastic":
        out += [f"*RIGID BODY,NSET=NPATCH,REF NODE={ref},ROT NODE={rot}"]
        out += ["*TRANSFORM, NSET=NREF, TYPE=R", f"{u[0]:.9f}, {u[1]:.9f}, 0.0, {v[0]:.9f}, {v[1]:.9f}, 0.0"]
        if gp.brace_rot == "free":
            # Rotation node in the same local axes; free rotation about local 2 (in plane,
            # across the brace axis): the footprint can tilt out of plane like a hinge.
            out += ["*TRANSFORM, NSET=NROT, TYPE=R", f"{u[0]:.9f}, {u[1]:.9f}, 0.0, {v[0]:.9f}, {v[1]:.9f}, 0.0"]
            out += ["*BOUNDARY", f"{ref}, 2, 2", f"{rot}, 1, 1", f"{rot}, 3, 3"]
        else:
            out += ["*BOUNDARY", f"{ref}, 2, 2", f"{rot}, 1, 3"]
        if gp.brace == "nonsway":
            out += [f"{ref}, 3, 3"]
        out += ["*STEP", "*BUCKLE", "3", "*CLOAD", f"{ref}, 1, -1000.0", "*NODE PRINT, NSET=NALL", "U", "*END STEP"]
    elif kind == "nonlinear":
        eq = ["*EQUATION"]
        pos = {int(t): i for i, t in enumerate(tags)}
        s_of = {int(n): float((xyz[pos[int(n)], :2] - np.asarray(gp.wp)) @ u) for n in patch}
        # Free tilt: a second footprint node B, as far along the axis from the master as possible,
        # keeps its own out-of-plane displacement, and every other node follows the line through
        # the master and B: w_i = (1 - lam) w_m + lam w_B. That lets the footprint rotate out of
        # plane about the in-plane axis across the brace, and nothing else.
        others = [int(n) for n in patch if int(n) != master]
        tilt = max(others, key=lambda n: abs(s_of[n] - s_of[master])) if gp.brace_rot == "free" else None
        for nid in others:
            for d in (1, 2):
                eq += ["2", f"{int(nid)}, {d}, 1.0, {master}, {d}, -1.0"]
            if tilt is None:
                eq += ["2", f"{int(nid)}, 3, 1.0, {master}, 3, -1.0"]
            elif nid != tilt:
                lam = (s_of[int(nid)] - s_of[master]) / (s_of[int(tilt)] - s_of[master])
                if abs(lam) < 1e-9:
                    eq += ["2", f"{int(nid)}, 3, 1.0, {master}, 3, -1.0"]
                elif abs(lam - 1) < 1e-9:
                    eq += ["2", f"{int(nid)}, 3, 1.0, {int(tilt)}, 3, -1.0"]
                else:
                    eq += ["3", f"{int(nid)}, 3, 1.0, {master}, 3, {lam - 1:.9f}, {int(tilt)}, 3, {-lam:.9f}"]
        out += eq
        if gp.brace == "nonsway":
            out += ["*BOUNDARY", f"{master}, 3, 3"]
        out += [
            f"*STEP, NLGEOM, INC={inc}",
            "*STATIC",
            f"{1 / 50:.6f}, 1.0, {1 / 5000:.6g}, {1 / 25:.6f}",
            "*BOUNDARY",
            f"{master}, 1, 1, {-disp * u[0]:.9f}",
            f"{master}, 2, 2, {-disp * u[1]:.9f}",
            "*NODE PRINT, NSET=NMASTER",
            "U",
            "*NODE PRINT, NSET=NPATCH, TOTALS=ONLY",
            "RF",
            "*END STEP",
        ]
    else:
        raise ValueError(kind)
    path.write_text("\n".join(out) + "\n")
    return {"nodes": len(tags), "elements": len(conn), "ref": ref}


# ---------------------------------------------------------------- run and parse


def run_ccx(job: Path, threads: int = 1, timeout: float = 3600) -> dict:
    env = dict(
        os.environ,
        OMP_NUM_THREADS=str(threads),
        CCX_NPROC_EQUATION_SOLVER=str(threads),
        CCX_NPROC_STIFFNESS=str(threads),
    )
    ccx = os.environ.get("CCX", "ccx")
    r0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    t0 = time.perf_counter()
    p = subprocess.run(
        [ccx, job.stem], cwd=job.parent, env=env, capture_output=True, text=True, timeout=timeout, check=False
    )
    wall = time.perf_counter() - t0
    r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = (r1.ru_utime - r0.ru_utime) + (r1.ru_stime - r0.ru_stime)
    ok = p.returncode == 0 and "Job finished" in p.stdout
    tail = (p.stdout + p.stderr)[-1500:]
    return {"ok": ok, "wall_s": wall, "cpu_s": cpu, "tail": tail}


def parse_buckle(dat: Path) -> tuple[list[float], dict[int, np.ndarray]]:
    """Buckling factors and the first mode's displacements (node -> xyz)."""
    text = dat.read_text()
    factors = []
    m = re.search(r"B U C K L I N G\s+F A C T O R\s+O U T P U T(.*?)(?:\n\s*\n\s*displacements|\Z)", text, re.DOTALL)
    if m:
        for line in m.group(1).splitlines():
            parts = line.split()
            if len(parts) == 2 and parts[0].isdigit():
                factors.append(float(parts[1]))
    mode: dict[int, np.ndarray] = {}
    blocks = re.split(r"\n\s*displacements \(vx,vy,vz\)[^\n]*\n", text)
    if len(blocks) > 2:
        for line in blocks[2].splitlines():
            parts = line.split()
            if len(parts) == 4 and parts[0].isdigit():
                mode[int(parts[0])] = np.array([float(x) for x in parts[1:]])
            elif parts and not parts[0].isdigit() and mode:
                break
    return factors, mode


def parse_curve(dat: Path, theta: float) -> list[tuple[float, float]]:
    """(axial shortening mm, axial compression kN) per converged increment.

    Shortening is the master node's displacement along the brace axis; the force is the
    total reaction of the brace footprint, projected on the axis.
    """
    a = math.radians(theta)
    c, sn = math.cos(a), math.sin(a)
    text = dat.read_text()
    us = [
        (float(m.group(1)), float(m.group(2)))
        for m in re.finditer(r"displacements \(vx,vy,vz\) for set NMASTER[^\n]*\n\s*\n\s*\d+\s+(\S+)\s+(\S+)", text)
    ]
    fs = [
        (float(m.group(1)), float(m.group(2)))
        for m in re.finditer(r"total force \(fx,fy,fz\) for set NPATCH[^\n]*\n\s*\n\s*(\S+)\s+(\S+)", text)
    ]
    n = min(len(us), len(fs))
    return [(-(us[i][0] * c + us[i][1] * sn), -(fs[i][0] * c + fs[i][1] * sn) / 1000) for i in range(n)]


def analyse(
    gp: Gusset,
    workdir: Path | None = None,
    nonlinear: bool = False,
    amp: float | None = None,
    disp: float | None = None,
    keep: bool = False,
) -> dict:
    """Elastic buckling, then (optionally) the nonlinear run seeded with mode 1."""
    tmp = Path(workdir or tempfile.mkdtemp(prefix=f"g-{gp.name}-"))
    tmp.mkdir(parents=True, exist_ok=True)
    try:
        return _analyse(gp, tmp, nonlinear, amp, disp)
    finally:
        if not keep and workdir is None:
            shutil.rmtree(tmp, ignore_errors=True)


def _analyse(gp: Gusset, tmp: Path, nonlinear: bool, amp: float | None, disp: float | None) -> dict:
    res: dict = {"name": gp.name}
    t0 = time.perf_counter()
    info = write_inp(gp, tmp / "buck.inp", "elastic")
    res["mesh_s"] = time.perf_counter() - t0
    res.update(nodes=info["nodes"], elements=info["elements"])
    r = run_ccx(tmp / "buck.inp")
    res.update(buck_ok=r["ok"], buck_wall_s=r["wall_s"], buck_cpu_s=r["cpu_s"])
    if not r["ok"]:
        res["error"] = r["tail"][-800:]
        return res
    factors, mode = parse_buckle(tmp / "buck.dat")
    res["Pcr_kN"] = factors[0] if factors else None
    res["factors"] = factors
    if nonlinear and factors:
        hm = hand_method(gp)
        if amp is None:
            # Mode 1 scaled so its largest out-of-plane offset is Lavg/100: the median of what
            # published FE of the Yam and Cheng tests used (Walbridge 1998: 2 mm with Lavg 185;
            # CAEE 2019: L_Th/67 to /200). Fixed before any comparison with a test.
            amp = hm["Lavg"] / 100
        if disp is None:
            # Brace shortening to apply: 4 x the squash shortening of the Thornton strip
            # (Fy Lavg / E), at least 1 mm. The peak comes well before (checked: Pu_at_end).
            disp = max(1.0, 4 * gp.fy * hm["Lavg"] / gp.e)
        res["amp_mm"] = amp
        res["disp_mm"] = disp
        t1 = time.perf_counter()
        write_inp(gp, tmp / "nl.inp", "nonlinear", imperfection=mode, amp=amp, disp=disp)
        res["mesh_s"] += time.perf_counter() - t1
        r = run_ccx(tmp / "nl.inp")
        curve = parse_curve(tmp / "nl.dat", gp.theta) if (tmp / "nl.dat").exists() else []
        res.update(nl_ok=r["ok"], nl_wall_s=r["wall_s"], nl_cpu_s=r["cpu_s"], nl_points=len(curve))
        if curve:
            peak = max(curve, key=lambda p: p[1])
            res["Pu_kN"] = peak[1]
            res["Pu_disp_mm"] = peak[0]
            res["Pu_at_end"] = peak is curve[-1]
            # A peak counts when the load fell at least 1% after it (a true limit point),
            # whether or not the run then completed.
            res["Pu_valid"] = (not res["Pu_at_end"]) and curve[-1][1] < 0.99 * peak[1]
            res["curve"] = [(round(a, 4), round(b, 2)) for a, b in curve]
        if not r["ok"]:
            res["nl_tail"] = r["tail"][-600:]
    return res
