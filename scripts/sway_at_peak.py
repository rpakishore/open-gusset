"""How far the brace end has swayed out of plane at the FE peak, and when the FE load first
reaches the test peak. Writes data/specimens/sway-at-peak.jsonl. Needs CalculiX.

Protocol settings (coarse mesh, chamfer-midpoint axis, Lavg / 100). The sway is the
out-of-plane displacement of the footprint master node; it is zero for a brace end held out
of plane. Hu's Free tests stopped when the frame reached 50 mm of roller travel.

Usage: uv run python scripts/sway_at_peak.py [names ...]
"""

import json
import re
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from _common import DATA

from open_gusset import model as G
from open_gusset.hand import hand_method
from open_gusset.specimens import SPEC, build

NAMES = sys.argv[1:] or ["C1-Free", "C2-Free", "C3-Free", "C4-Free", "GP3", "SP2"]


def one(name: str) -> dict:
    gp = build(name)
    gp.mesh *= G.COARSE
    with tempfile.TemporaryDirectory() as tmp:
        r = G.analyse(gp, workdir=Path(tmp), nonlinear=True, amp=hand_method(gp)["Lavg"] / 100, keep=True)
        txt = (Path(tmp) / "nl.dat").read_text()
    pat = r"displacements \(vx,vy,vz\) for set NMASTER[^\n]*\n\s*\n\s*\d+\s+\S+\s+\S+\s+(\S+)"
    w = [abs(float(m.group(1))) for m in re.finditer(pat, txt)]
    curve, test = r["curve"], SPEC[name].test_kN
    k_peak = max(range(len(curve)), key=lambda i: curve[i][1])
    k_test = next((i for i, p in enumerate(curve) if p[1] >= test), None)
    return {
        "name": name,
        "Pu_kN": r["Pu_kN"],
        "test_kN": test,
        "sway_at_peak_mm": w[k_peak],
        "sway_at_test_load_mm": None if k_test is None else w[k_test],
    }


if __name__ == "__main__":
    with ProcessPoolExecutor(min(len(NAMES), 11)) as ex:
        out = list(ex.map(one, NAMES))  # all or nothing: the file is written only if every run worked
    (DATA / "specimens" / "sway-at-peak.jsonl").write_text("".join(json.dumps(d) + "\n" for d in out))
    for d in out:
        print(d)
