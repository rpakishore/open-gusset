"""End-to-end check that the published model still reproduces: GP1, coarse mesh, brace axis
through the corner, elastic buckling only. Pcr 11546.47 kN is the value in
data/specimens/coarse-mesh-both-axes.jsonl. Runs in seconds; needs Gmsh and ccx.
"""

import pytest

from open_gusset import model
from open_gusset.specimens import build


@pytest.mark.usefixtures("need_gmsh", "need_ccx")
def test_gp1_coarse_elastic_buckling_reproduces():
    gp = build("GP1", mesh=build("GP1").mesh * model.COARSE, axis="corner")
    r = model.analyse(gp)
    assert r["buck_ok"], r.get("error")
    assert r["Pcr_kN"] == pytest.approx(11546, rel=0.005)
