"""Yam and Cheng (1993) gusset plate compression tests, Univ. of Alberta SER 194.

Geometry, material and loads come from the report (Fig. 2.3, Tables 3.1, 3.2, 4.1, 8.1);
see docs/sources.md. The brace axis through the plate corner is an inference: the drawing's
bolt dimension line points at the corner, and it reproduces the published Whitmore widths.
Tests "without restraint": the frame sways out of plane against a brace held by tension
rods, so the brace end translates out of plane relative to the welded frame edges and does
not rotate. The plate is welded to the stub beam and column: clamped edges.

Usage: uv run python -m open_gusset.specimens [GP1 GP2 ...] [--coarse] [--axis corner|mid]
       [--amp-ratio 100] [--out results.jsonl]
Primary comparison (chosen before any run): GP1.
"""

from __future__ import annotations

import argparse
import json
import math
import time

from . import model as G
from .hand import hand_method

R2 = math.sqrt(2)
# name: (outline size, t, Fy, E, measured Pu kN, Whitmore kN, Thornton kN as published)
SPEC = {
    "GP1": ("GP", 13.3, 295.0, 207_600.0, 1956.0, 1216.0, 1142.0),
    "GP2": ("GP", 9.8, 305.0, 210_200.0, 1356.0, 930.0, 828.0),
    "GP3": ("GP", 6.5, 275.0, 196_000.0, 742.0, 555.0, 459.0),
    "SP1": ("SP", 13.3, 295.0, 207_600.0, 1606.0, 1852.0, 1228.0),
    "SP2": ("SP", 9.8, 305.0, 210_200.0, 1010.0, 1416.0, 640.0),
}


def build(name: str, mesh: float | None = None, axis: str = "corner") -> G.Gusset:
    """axis "corner": brace axis through the plate corner (the inference; it reproduces the
    published Thornton loads best). "mid": through the chamfer midpoint (sensitivity)."""
    kind, t, fy, e, *_ = SPEC[name]
    if kind == "GP":
        a, b, rows = 500.0, 400.0, 4
    else:
        a, b, rows = 850.0, 700.0, 6
    poly = [(0.0, 0.0), (a, 0.0), (a, b - 125.0), (a - 125.0, b), (0.0, b)]
    wp = (0.0, 0.0) if axis == "corner" else (a - b, 0.0)
    # The chamfer (x + y = a + b - 125) is square to the 45 deg axis x - y = wp[0].
    s_edge = (a + b - 125.0 - wp[0]) / R2
    first = s_edge - 50.0
    lc = 70.0 * (rows - 1)
    s_w = first - lc  # last bolt row (frame side): the Whitmore section
    return G.Gusset(
        t=t,
        theta=45.0,
        poly=poly,
        wp=wp,
        s_w=s_w,
        lc=lc,
        g=68.0,
        patch_s=(s_w - 50.0, s_edge),  # splice: 50 mm end distance, runs past the chamfer
        patch_n=74.0,  # 148 mm wide splice (WT125x22.5 flange or 148 mm plate)
        frame="clamped",
        brace="sway",
        fy=fy,
        e=e,
        mesh=mesh or (10.0 if kind == "GP" else 12.5),
        name=name,
    )


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("names", nargs="*", default=["GP1"])
    p.add_argument("--amp-ratio", type=float, default=100.0, help="imperfection = Lavg / this")
    p.add_argument("--mesh", type=float, help="element size, mm (default 10 GP, 12.5 SP)")
    p.add_argument("--coarse", action="store_true", help=f"default element size x {G.COARSE} (ignored with --mesh)")
    p.add_argument("--axis", default="corner", choices=["corner", "mid"])
    p.add_argument("--out", default="specimens.jsonl")
    a = p.parse_args()
    for name in a.names:
        gp = build(name, a.mesh, a.axis)
        if a.coarse and a.mesh is None:
            gp.mesh *= G.COARSE
        hm = hand_method(gp)
        t0 = time.perf_counter()
        r = G.analyse(gp, nonlinear=True, amp=hm["Lavg"] / a.amp_ratio)
        r["total_wall_s"] = time.perf_counter() - t0
        pu_test = SPEC[name][4]
        r.update(
            test_Pu_kN=pu_test,
            pub_whitmore_kN=SPEC[name][5],
            pub_thornton_kN=SPEC[name][6],
            amp_ratio=a.amp_ratio,
            mesh=gp.mesh,
            axis=a.axis,
        )
        r["hand"] = hm
        r["Whitmore_yield_kN"] = hm["Py_kN"]
        if r.get("Pu_kN"):
            r["err_pct"] = 100 * (r["Pu_kN"] / pu_test - 1)
        with open(a.out, "a") as f:
            f.write(json.dumps(r) + "\n")
        print(
            f"{name}: FE Pu {r.get('Pu_kN', float('nan')):.0f} kN vs test {pu_test:.0f} ({r.get('err_pct', float('nan')):+.1f}%), "
            f"Pcr {r.get('Pcr_kN', float('nan')):.0f}, S16/Thornton {hm['Cr_kN']:.0f} (pub {SPEC[name][6]:.0f}), Whitmore yield {hm['Py_kN']:.0f} (pub {SPEC[name][5]:.0f}), "
            f"nl cpu {r.get('nl_cpu_s', 0):.0f} s, peak at end {r.get('Pu_at_end')}, ok {r.get('nl_ok')}",
            flush=True,
        )


if __name__ == "__main__":
    main()
