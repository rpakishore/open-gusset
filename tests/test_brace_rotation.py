"""The pinned brace end (brace_rot="free"), a sensitivity option: the footprint may tilt out of
plane about the in-plane axis across the brace. Default inputs must not change."""

import pytest

from open_gusset import model
from open_gusset.specimens import build

pytestmark = pytest.mark.usefixtures("need_gmsh")


def _inp(tmp_path, kind, rot):
    gp = build("GP1", mesh=16.0)
    gp.brace_rot = rot
    model.write_inp(gp, tmp_path / f"{kind}-{rot}.inp", kind, imperfection=None)
    return (tmp_path / f"{kind}-{rot}.inp").read_text()


def test_nonlinear_free_rotation_ties_w_to_a_line(tmp_path):
    fixed, free = _inp(tmp_path, "nonlinear", "fixed"), _inp(tmp_path, "nonlinear", "free")
    n_fixed = fixed.count("\n2\n")  # three 2-term ties per footprint node except the master
    nodes = n_fixed // 3
    # Free: in-plane ties unchanged; out of plane, every node but the master and the tilt node
    # follows the line through them (3 terms, or 2 where it sits level with one of them).
    assert free.count("\n3\n") + (free.count("\n2\n") - 2 * nodes) == nodes - 1
    assert free.count("\n3\n") > 0.8 * nodes


def test_elastic_free_rotation_frees_one_rotation(tmp_path):
    fixed, free = _inp(tmp_path, "elastic", "fixed"), _inp(tmp_path, "elastic", "free")
    rot = int(fixed.split("*NODE, NSET=NROT\n")[1].split(",")[0])
    assert f"{rot}, 1, 3" in fixed
    assert f"{rot}, 1, 1" in free and f"{rot}, 3, 3" in free and f"{rot}, 1, 3" not in free


@pytest.mark.usefixtures("need_ccx")
def test_free_rotation_lowers_elastic_buckling_load():
    loads = {}
    for rot in ("fixed", "free"):
        gp = build("GP1", mesh=16.0)
        gp.brace_rot = rot
        r = model.analyse(gp)
        assert r["buck_ok"], r.get("error")
        loads[rot] = r["Pcr_kN"]
    assert loads["free"] < 0.5 * loads["fixed"]
