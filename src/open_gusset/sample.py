"""Draw the synthetic gusset cases (Latin hypercube, fixed seed) and check each builds.

Ranges (mm, deg): t 6-25, Whitmore width W 150-500, Thornton L1 100-450, brace angle 30-60.
Edge restraint: frame edges clamped or pinned (half each, alternating); brace end sway
(free out of plane, no rotation), the governing case in the Alberta tests. Fy 350 MPa.

Usage: uv run python -m open_gusset.sample OUTDIR  -> OUTDIR/elastic.jsonl (200), OUTDIR/nonlinear.jsonl (50)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import qmc

from . import model as G

LO = np.array([6.0, 150.0, 100.0, 30.0])
HI = np.array([25.0, 500.0, 450.0, 60.0])


def draw(n: int, seed: int, kind: str, prefix: str) -> list[dict]:
    out: list[dict] = []
    eng = qmc.LatinHypercube(d=4, seed=seed)
    while len(out) < n:
        x = qmc.scale(eng.random(n), LO, HI)
        for row in x:
            if len(out) >= n:
                break
            t, w, l, th = (round(float(v), 2) for v in row)
            case = {
                "id": f"{prefix}{len(out):03d}",
                "kind": kind,
                "t": t,
                "W": w,
                "L": l,
                "theta": th,
                "frame": "clamped" if len(out) % 2 == 0 else "pinned",
                "brace": "sway",
                "fy": 350.0,
            }
            try:
                G.make_param(t, w, l, th)
            except ValueError:
                continue
            out.append(case)
    return out


def main() -> None:
    d = Path(sys.argv[1])
    d.mkdir(parents=True, exist_ok=True)
    for kind, n, seed, prefix in (("elastic", 200, 2, "e"), ("nonlinear", 50, 3, "n")):
        cases = draw(n, seed, kind, prefix)
        (d / f"{kind}.jsonl").write_text("".join(json.dumps(c) + "\n" for c in cases))
        print(kind, len(cases))


if __name__ == "__main__":
    main()
