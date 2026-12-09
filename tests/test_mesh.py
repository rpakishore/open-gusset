"""The mesh is deterministic and matches the mesh behind the committed results.

Node and element counts depend on the Gmsh version (4.15.2, pinned in uv.lock). A different
Gmsh can mesh the same geometry differently and fail these tests without any code change.
"""

import json
from pathlib import Path

import numpy as np
import pytest

from open_gusset import model
from open_gusset.specimens import build

DATA = Path(__file__).parents[1] / "data"

pytestmark = pytest.mark.usefixtures("need_gmsh")


def test_mesh_is_deterministic():
    gp = build("GP1", mesh=16.0)
    a, b = model.mesh(gp), model.mesh(gp)
    for x, y in zip(a, b, strict=True):
        np.testing.assert_array_equal(x, y)


def rows(path):
    return [json.loads(x) for x in (DATA / path).read_text().splitlines() if x.strip()]


@pytest.mark.parametrize("name", ["GP1", "SP2"])
def test_specimen_mesh_matches_committed_run(name):
    # The coarse-mesh file holds one run per brace-axis position; together they must match.
    ref = {(r["nodes"], r["elements"]) for r in rows("specimens/coarse-mesh-both-axes.jsonl") if r["name"] == name}
    got = set()
    for axis in ("corner", "mid"):
        tags, _, conn, patch, frame = model.mesh(build(name, mesh=build(name).mesh * model.COARSE, axis=axis))
        got.add((len(tags), len(conn)))
        assert len(patch) > 0 and len(frame) > 0
    assert got == ref


def test_synthetic_mesh_matches_committed_run():
    for r in rows("runs/nonlinear.jsonl")[:5]:
        gp = model.make_param(r["t"], r["W"], r["L"], r["theta"], frame=r["frame"], mesh=r["mesh"])
        tags, _, conn, _, _ = model.mesh(gp)
        assert (len(tags), len(conn)) == (r["nodes"], r["elements"]), r["id"]


def test_all_elements_face_plus_z():
    tags, xyz, conn, _, _ = model.mesh(build("GP3", mesh=16.0))
    pos = {int(t): i for i, t in enumerate(tags)}
    for row in conn:
        p = xyz[[pos[int(k)] for k in row[:4]], :2]
        area = 0.5 * sum(p[i, 0] * p[(i + 1) % 4, 1] - p[(i + 1) % 4, 0] * p[i, 1] for i in range(4))
        assert area > 0
