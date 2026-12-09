"""Parsers read the committed CalculiX output of a small plate (t 10, W 150, L 160, 45 deg, 30 mm mesh).

The fixtures came from `model.analyse(make_param(10, 150, 160, 45, mesh=30), nonlinear=True)` with
CalculiX 2.21. buckle.dat is cut after the mode 1 block; the parser reads no further.
"""

import itertools
import os
import shutil
from pathlib import Path

import pytest

from open_gusset import model

FIX = Path(__file__).parent / "fixtures"
CCX = os.environ.get("CCX", "ccx")


def tiny() -> model.Gusset:
    return model.make_param(10.0, 150.0, 160.0, 45.0, mesh=30.0, name="tiny")


def test_parse_buckle():
    factors, mode = model.parse_buckle(FIX / "buckle.dat")
    assert factors == [19076.0, 32538.73, 45130.67]
    assert len(mode) == 553  # every node of the mesh
    assert max(abs(v[2]) for v in mode.values()) == pytest.approx(1.631744e-03)


def test_parse_curve():
    curve = model.parse_curve(FIX / "nonlinear.dat", theta=45.0)
    assert len(curve) == 27
    assert curve[0] == pytest.approx((0.02, 165.06), abs=0.01)
    assert curve[-1] == pytest.approx((1.0, 1227.68), abs=0.01)
    assert all(b[0] > a[0] for a, b in itertools.pairwise(curve))


def test_fixture_mesh_matches():
    tags, *_ = model.mesh(tiny())
    assert len(tags) == 553


@pytest.mark.skipif(shutil.which(CCX) is None, reason="CalculiX (ccx) not installed")
def test_elastic_buckling_reproduces_fixture():
    r = model.analyse(tiny())
    assert r["buck_ok"]
    assert r["Pcr_kN"] == pytest.approx(19076.0, rel=1e-4)


def test_inputs_match_original_code(tmp_path):
    # SHA-256 of the CalculiX inputs the original research code wrote for this plate.
    import hashlib

    gp = tiny()
    model.write_inp(gp, tmp_path / "e.inp", "elastic")
    _, mode = model.parse_buckle(FIX / "buckle.dat")
    model.write_inp(gp, tmp_path / "n.inp", "nonlinear", imperfection=mode, amp=1.1, disp=1.0)
    sha = {k: hashlib.sha256((tmp_path / f"{k}.inp").read_bytes()).hexdigest() for k in "en"}
    assert sha["e"] == "a879d610a3528a1fa5a3b1b436b7a7bd5b740f95c455c64a0b7961d5948900ff"
    assert sha["n"] == "3285a4e5eaaeedf1d1dd167bc0a4a247a5b4be304b711005195f884520e3e618"
