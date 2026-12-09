"""Gusset plate compression tests from the University of Alberta, as FE models.

Two report series (see docs/sources.md for every value, page and quote):

- Yam and Cheng (1993), Structural Engineering Report 194 (SER 194): plates welded to a stub
  beam and column. GP 500 x 400 and SP 850 x 700 plates with a 45 deg brace, AP 500 x 400
  plates with a 30 deg brace, MP3B (a GP3 plate tested in the second test frame, with no
  beam or column moment). "R" marks the tests "with restraint".
- Hu and Cheng (1987), MSc thesis, University of Alberta, the test programme behind SER 153:
  thin plates (3.11 and 6.7 mm), 850 x 550 or 850 x 700, welded to edge plates bolted to the
  test frame. Each plate was tested twice: "Free" (the frame sways) and "Fixed" (it does not).

Boundary conditions: the frame edges are clamped (welded plates). "sway": the brace end
translates out of plane relative to the frame but does not rotate (tests "without
restraint", "Free" and the second SER 194 test frame). "nonsway": the brace end is also held
out of plane (tests "with restraint" and "Fixed").

Brace axis: through the chamfer midpoint, square to the chamfer, so the bolt group sits
centred on the chamfer. Hu's Fig. 3.1 draws it there, and Yam and Cheng's own FE mesh of the
GP plates (SER 207 Fig. 2.2) centres the bolts on the chamfer. The first version of this model
put the axis through the plate corner instead; that axis is now the sensitivity run for the
SER 194 plates. On Hu's plates the corner axis puts bolts outside the plate, so it is not run.
docs/validation-protocol.md fixes these rules.

Usage: uv run python -m open_gusset.specimens [GP1 AP2 C1-Free ...] [--coarse] [--axis primary|corner|mid]
       [--amp-ratio 100] [--out results.jsonl] [--workers N]
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import math
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

from . import model as G
from .hand import hand_method


@dataclasses.dataclass(frozen=True)
class Outline:
    """A rectangular corner gusset, a x b (beam x column), with one chamfer at the free corner,
    from (a, b - cy) to (a - cx, b), square to the brace axis; plus the bolted splice."""

    a: float
    b: float
    cx: float
    cy: float
    theta: float  # brace angle from the beam, deg
    rows: int  # bolt rows along the brace axis
    pitch: float  # bolt row spacing
    gauge: float  # distance between the two bolt lines
    e_chamfer: float  # chamfer edge to the first bolt row, along the axis
    e_splice: float  # last bolt row (frame side) to the end of the splice
    splice_w: float  # splice width
    mesh: float  # planned element size, mm (the coarse mesh is this x 1.6)

    @property
    def poly(self) -> list[tuple[float, float]]:
        return [(0.0, 0.0), (self.a, 0.0), (self.a, self.b - self.cy), (self.a - self.cx, self.b), (0.0, self.b)]


# GP/SP/AP: SER 194 Fig. 2.3 (outline, bolts) and Fig. 2.4 (148 mm splice). HC: Hu Fig. 3.1
# (outline, axis) and Fig. 3.2 (185 mm splice, 135 mm gauge, 36 mm end distances).
OUTLINES = {
    "GP": Outline(500, 400, 125, 125, 45, 4, 70, 68, 50, 50, 148, 10.0),
    "SP": Outline(850, 700, 125, 125, 45, 6, 70, 68, 50, 50, 148, 12.5),
    "AP": Outline(500, 400, 125, 216.5, 30, 4, 70, 68, 50, 50, 148, 10.0),
    "HC550": Outline(850, 550, 130, 130, 45, 6, 75, 135, 36, 36, 185, 12.5),
    "HC700": Outline(850, 700, 130, 130, 45, 6, 75, 135, 36, 36, 185, 12.5),
}


@dataclasses.dataclass(frozen=True)
class Specimen:
    outline: str
    t: float  # mm, measured
    fy: float  # MPa, static yield, measured
    e: float  # MPa, measured
    test_kN: float  # measured peak load
    brace: str  # sway | nonsway
    series: str  # GP, SP, AP, MP or HC
    pub_whitmore_kN: float | None = None  # as published in the test report
    pub_thornton_kN: float | None = None  # as published, K = 0.65
    note: str = ""

    @property
    def axes(self) -> tuple[str, ...]:
        """Brace-axis positions run for this test: the primary one first."""
        return ("mid",) if self.series == "HC" else ("mid", "corner")


# Material: SER 194 Table 3.2; Hu (1987) Table 4.1. Loads: SER 194 Tables 3.1, 4.1, 5.1, 8.1;
# Hu (1987) Table 5.1.
_GP13, _GP10, _GP6 = (13.3, 295.0, 207_600.0), (9.8, 305.0, 210_200.0), (6.5, 275.0, 196_000.0)
_HC6, _HC3 = (6.7, 505.0, 211_000.0), (3.11, 240.0, 197_000.0)

SPEC: dict[str, Specimen] = {
    # SER 194, without restraint (sway): the original five
    "GP1": Specimen("GP", *_GP13, 1956.0, "sway", "GP", 1216.0, 1142.0),
    "GP2": Specimen("GP", *_GP10, 1356.0, "sway", "GP", 930.0, 828.0),
    "GP3": Specimen("GP", *_GP6, 742.0, "sway", "GP", 555.0, 459.0),
    "SP1": Specimen("SP", *_GP13, 1606.0, "sway", "SP", 1852.0, 1228.0),
    "SP2": Specimen("SP", *_GP10, 1010.0, "sway", "SP", 1416.0, 640.0),
    # SER 194, with restraint (nonsway). GP: new plates. SP: the same plates, straightened
    # after the test without restraint.
    "GP1R": Specimen("GP", *_GP13, 2057.0, "nonsway", "GP", 1216.0, 1142.0),
    "GP2R": Specimen("GP", *_GP10, 1487.0, "nonsway", "GP", 930.0, 828.0),
    "GP3R": Specimen("GP", *_GP6, 790.0, "nonsway", "GP", 555.0, 459.0),
    "SP1R": Specimen("SP", *_GP13, 1760.0, "nonsway", "SP", 1852.0, 1228.0, "second test on SP1"),
    "SP2R": Specimen("SP", *_GP10, 1477.0, "nonsway", "SP", 1416.0, 640.0, "second test on SP2"),
    # SER 194, 30 deg brace, second test frame (the brace sways)
    "AP1": Specimen("AP", *_GP13, 1720.0, "sway", "AP", 1216.0, 1147.0),
    "AP2": Specimen("AP", *_GP10, 1210.0, "sway", "AP", 930.0, 833.0),
    "AP3": Specimen("AP", *_GP6, 728.0, "sway", "AP", 555.0, 469.0),
    # SER 194, GP3 plate in the second test frame with zero beam and column moment
    "MP3B": Specimen("GP", *_GP6, 821.0, "sway", "MP"),
    # Hu (1987): each plate tested Free, then Fixed. Whitmore loads as published (Table 5.1).
    "C1-Free": Specimen("HC550", *_HC6, 441.7, "sway", "HC", 1922.0),
    "C2-Free": Specimen("HC550", *_HC3, 122.4, "sway", "HC", 424.0),
    "C3-Free": Specimen("HC700", *_HC6, 380.1, "sway", "HC", 1922.0),
    "C4-Free": Specimen("HC700", *_HC3, 89.6, "sway", "HC", 424.0),
    "C1-Fixed": Specimen("HC550", *_HC6, 914.0, "nonsway", "HC", 1922.0, note="second test on C1"),
    "C2-Fixed": Specimen("HC550", *_HC3, 140.6, "nonsway", "HC", 424.0, note="second test on C2"),
    "C3-Fixed": Specimen("HC700", *_HC6, 678.2, "nonsway", "HC", 1922.0, note="second test on C3"),
    "C4-Fixed": Specimen("HC700", *_HC3, 145.5, "nonsway", "HC", 424.0, note="second test on C4"),
}
ORIGINAL = ("GP1", "GP2", "GP3", "SP1", "SP2")  # the five tests of the first version
PRIMARY_AXIS = "mid"
EXTEND = 3.0  # shortening multiplier for a run that ends while the load still rises


def brace_wp(o: Outline, axis: str) -> tuple[float, float]:
    """Work point of the brace axis. corner: the plate corner. mid: the axis through the chamfer
    midpoint, taken where it crosses the beam line y = 0."""
    if axis == "corner":
        return (0.0, 0.0)
    if axis != "mid":
        raise ValueError(axis)
    mx, my = o.a - o.cx / 2, o.b - o.cy / 2
    # Rounded so that 45 deg gives exactly a - b - (cx - cy) / 2, the value the first runs used.
    return (round(mx - my / math.tan(math.radians(o.theta)), 9), 0.0)


def build(name: str, mesh: float | None = None, axis: str = "primary") -> G.Gusset:
    """The FE model of one test. axis: "primary" (the chamfer midpoint), "mid" or "corner"."""
    sp = SPEC[name]
    o = OUTLINES[sp.outline]
    if axis == "primary":
        axis = PRIMARY_AXIS
    wp = brace_wp(o, axis)
    th = math.radians(o.theta)
    u = np.array([math.cos(th), math.sin(th)])
    # The chamfer is square to the axis, so both chamfer ends sit at the same axis coordinate.
    c1, c2 = np.array([o.a, o.b - o.cy]), np.array([o.a - o.cx, o.b])
    d = c1 - np.asarray(wp)
    # At 45 deg, (dx + dy) / sqrt 2 is the arithmetic of the first runs: it reproduces their
    # meshes to the last bit (a dot product with u differs in the last digit and Gmsh notices).
    s_edge = float((d[0] + d[1]) / math.sqrt(2)) if o.theta == 45 else float(d @ u)
    assert abs(s_edge - float((c2 - np.asarray(wp)) @ u)) < 0.05, "chamfer not square to the brace axis"
    lc = o.pitch * (o.rows - 1)
    s_w = s_edge - o.e_chamfer - lc  # last bolt row (frame side): the Whitmore section
    return G.Gusset(
        t=sp.t,
        theta=o.theta,
        poly=o.poly,
        wp=wp,
        s_w=s_w,
        lc=lc,
        g=o.gauge,
        patch_s=(s_w - o.e_splice, s_edge),  # the splice runs past the chamfer onto the brace
        patch_n=o.splice_w / 2,
        frame="clamped",
        brace=sp.brace,
        fy=sp.fy,
        e=sp.e,
        mesh=mesh or o.mesh,
        name=name,
    )


def run_one(
    name: str, axis: str = "primary", coarse: bool = True, amp_ratio: float = 100.0, brace_rot: str = "fixed"
) -> dict:
    """Elastic buckling plus the nonlinear run, with the protocol's settings.

    A run whose load is still rising at the end of the default shortening (4 Fy Lavg / E, at
    least 1 mm) is run once more with EXTEND times that shortening. The record keeps both.
    """
    sp = SPEC[name]
    gp = build(name, axis=axis)
    gp.brace_rot = brace_rot  # "free" only in sensitivity runs
    if coarse:
        gp.mesh *= G.COARSE
    hm = hand_method(gp)
    t0 = time.perf_counter()
    amp = hm["Lavg"] / amp_ratio
    r = G.analyse(gp, nonlinear=True, amp=amp)
    if r.get("Pu_at_end") and r.get("nl_ok"):
        first = {k: r.get(k) for k in ("Pu_kN", "disp_mm", "nl_cpu_s", "nl_ok")}
        r = G.analyse(gp, nonlinear=True, amp=amp, disp=EXTEND * r["disp_mm"])
        r["first_run"] = first
    r["total_wall_s"] = time.perf_counter() - t0
    r.update(
        axis=PRIMARY_AXIS if axis == "primary" else axis,
        series=sp.series,
        brace=sp.brace,
        brace_rot=brace_rot,
        theta=gp.theta,
        t=sp.t,
        test_Pu_kN=sp.test_kN,
        pub_whitmore_kN=sp.pub_whitmore_kN,
        pub_thornton_kN=sp.pub_thornton_kN,
        amp_ratio=amp_ratio,
        mesh=gp.mesh,
        hand=hm,
        Whitmore_yield_kN=hm["Py_kN"],
    )
    if r.get("Pu_kN"):
        r["err_pct"] = 100 * (r["Pu_kN"] / sp.test_kN - 1)
    return r


def _job(args: tuple) -> dict:
    return run_one(*args)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("names", nargs="*", default=["GP1"])
    p.add_argument("--amp-ratio", type=float, default=100.0, help="imperfection = Lavg / this")
    p.add_argument("--coarse", action="store_true", help=f"planned element size x {G.COARSE}")
    p.add_argument(
        "--axis",
        default="primary",
        choices=["primary", "corner", "mid", "protocol"],
        help="protocol: every axis the protocol runs for that test",
    )
    p.add_argument("--brace-rot", default="fixed", choices=["fixed", "free"], help="free: sensitivity only")
    p.add_argument("--workers", type=int, default=1, help="models run at once, one core each")
    p.add_argument("--out", default="specimens.jsonl")
    a = p.parse_args()
    jobs = [
        (n, ax, a.coarse, a.amp_ratio, a.brace_rot)
        for n in a.names
        for ax in (SPEC[n].axes if a.axis == "protocol" else [a.axis])
    ]
    with ProcessPoolExecutor(a.workers) as ex:
        for fut in as_completed([ex.submit(_job, j) for j in jobs]):
            r = fut.result()
            with open(a.out, "a") as f:
                f.write(json.dumps(r) + "\n")
            hm = r["hand"]
            print(
                f"{r['name']} ({r['axis']}): FE Pu {r.get('Pu_kN', float('nan')):.0f} kN vs test {r['test_Pu_kN']:.0f} "
                f"({r.get('err_pct', float('nan')):+.1f}%), Pcr {r.get('Pcr_kN', float('nan')):.0f}, "
                f"S16/Thornton {hm['Cr_kN']:.0f} (pub {r['pub_thornton_kN']}), Whitmore yield {hm['Py_kN']:.0f} "
                f"(pub {r['pub_whitmore_kN']}), nl cpu {r.get('nl_cpu_s', 0):.0f} s, peak at end {r.get('Pu_at_end')}, "
                f"ok {r.get('nl_ok')}",
                flush=True,
            )


if __name__ == "__main__":
    main()
