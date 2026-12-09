"""The hand method reproduces the Whitmore loads published in SER 194 (Tables 3.1 and 4.1)."""

import json
from pathlib import Path

import pytest

from open_gusset.hand import hand_method
from open_gusset.specimens import SPEC, build

DATA = Path(__file__).parents[1] / "data"


@pytest.mark.parametrize("name", list(SPEC))
def test_whitmore_yield_matches_published(name):
    published = SPEC[name][5]
    assert hand_method(build(name))["Py_kN"] == pytest.approx(published, rel=0.005)


def test_whitmore_width_gp():
    # 68 mm gauge + 2 x 210 mm connection length x tan 30
    assert hand_method(build("GP1"))["whitmore"] == pytest.approx(310.5, abs=0.1)


def test_hand_method_matches_committed_runs():
    # Each committed specimen run stores the hand method it was run with (one row per brace axis).
    rows = [json.loads(x) for x in (DATA / "specimens/coarse-mesh-both-axes.jsonl").read_text().splitlines()]
    for r in rows:
        got = [hand_method(build(r["name"], axis=a)) for a in ("corner", "mid")]
        match = [g for g in got if g["Cr_kN"] == pytest.approx(r["hand"]["Cr_kN"], rel=1e-9)]
        assert len(match) == 1, r["name"]
        for key in ("whitmore", "L1", "L2", "L3", "Lavg", "Pe_kN", "Py_kN"):
            assert match[0][key] == pytest.approx(r["hand"][key], rel=1e-9), (r["name"], key)
