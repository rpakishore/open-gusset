"""The specimen geometry reproduces the published hand-method numbers and drawings.

Whitmore loads: SER 194 Tables 3.1, 4.1, 5.1 and Hu (1987) Table 5.1. Thornton length of
Hu's plates: Dowswell (2006) Table 3. Bolt end distances: SER 194 Fig. 2.3, Hu Figs. 3.1, 3.2.
"""

import json
from pathlib import Path

import numpy as np
import pytest

from open_gusset.hand import hand_method
from open_gusset.model import _inside
from open_gusset.specimens import OUTLINES, SPEC, build

DATA = Path(__file__).parents[1] / "data"
# Hu's 850 x 550 plates: the Whitmore section runs past the beam edge, so the hand method
# clips it; Hu's Table 5.1 uses the full width.
CLIPPED = {n for n, s in SPEC.items() if s.outline == "HC550"}


@pytest.mark.parametrize("name", [n for n, s in SPEC.items() if s.pub_whitmore_kN and n not in CLIPPED])
def test_whitmore_yield_matches_published(name):
    published = SPEC[name].pub_whitmore_kN
    assert hand_method(build(name))["Py_kN"] == pytest.approx(published, rel=0.005)


@pytest.mark.parametrize("name", sorted(CLIPPED))
def test_whitmore_full_width_matches_published(name):
    gp = build(name)
    assert gp.whitmore * gp.t * gp.fy / 1000 == pytest.approx(SPEC[name].pub_whitmore_kN, rel=0.005)
    assert hand_method(gp)["whitmore"] < gp.whitmore


def test_whitmore_width_gp():
    # 68 mm gauge + 2 x 210 mm connection length x tan 30
    assert hand_method(build("GP1"))["whitmore"] == pytest.approx(310.5, abs=0.1)


def test_whitmore_width_hu():
    # 135 mm gauge + 2 x 375 mm connection length x tan 30 = 568 mm (Dowswell: 22.36 in.)
    assert build("C3-Free").whitmore == pytest.approx(568.0, abs=0.1)


def test_thornton_length_hu_matches_dowswell():
    # Dowswell (2006) Table 3: lavg = 14.50 in. for C3 and C4 (850 x 700)
    for name in ("C3-Free", "C4-Fixed"):
        assert hand_method(build(name))["Lavg"] == pytest.approx(14.50 * 25.4, abs=0.5)


@pytest.mark.parametrize("name", list(SPEC))
def test_primary_axis_keeps_drawn_bolt_end_distance(name):
    # Every bolt lies inside the plate, and the nearest one sits the drawn end distance from
    # the chamfer (50 mm SER 194, 36 mm Hu).
    gp, o = build(name), OUTLINES[SPEC[name].outline]
    nearest = np.inf
    for k in range(o.rows):
        for n in (-o.gauge / 2, o.gauge / 2):
            p = gp.at(gp.s_w + k * o.pitch, n)
            assert _inside(gp.poly, *p), (name, k, n)
            for a, b in zip(gp.poly, gp.poly[1:] + gp.poly[:1], strict=True):
                a, b = np.asarray(a), np.asarray(b)
                t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
                nearest = min(nearest, float(np.linalg.norm(p - (a + t * (b - a)))))
    assert nearest == pytest.approx(o.e_chamfer, abs=0.01)


def test_corner_axis_puts_a_bolt_outside_sp_plates():
    # The first version's axis through the plate corner: one first-row bolt of an SP plate
    # falls 1.2 mm outside the plate. One reason the protocol moved to the chamfer midpoint.
    gp, o = build("SP1", axis="corner"), OUTLINES["SP"]
    first_row = [gp.at(gp.s_w + (o.rows - 1) * o.pitch, n) for n in (-o.gauge / 2, o.gauge / 2)]
    assert not all(_inside(gp.poly, *p) for p in first_row)


def test_hand_method_matches_committed_runs():
    # Each committed specimen run stores the hand method it was run with (one row per brace axis).
    rows = [json.loads(x) for x in (DATA / "specimens/coarse-mesh-both-axes.jsonl").read_text().splitlines()]
    for r in rows:
        got = [hand_method(build(r["name"], axis=a)) for a in ("corner", "mid")]
        match = [g for g in got if g["Cr_kN"] == pytest.approx(r["hand"]["Cr_kN"], rel=1e-9)]
        assert len(match) == 1, r["name"]
        for key in ("whitmore", "L1", "L2", "L3", "Lavg", "Pe_kN", "Py_kN"):
            assert match[0][key] == pytest.approx(r["hand"][key], rel=1e-9), (r["name"], key)
