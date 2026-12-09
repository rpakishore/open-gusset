"""Run a JSONL of gusset cases in parallel, one ccx process per core, append results.

Each input line: {"id", "kind": "elastic"|"nonlinear", "t", "W", "L", "theta", "frame",
"brace", "fy"}. Output lines carry the input plus the analysis result, timings (ccx CPU
seconds: the "core time") and the hand method. Restartable: ids already in the output are
skipped. Writes <out>.done when every case has a line.

With --coarse, cases without a "mesh_override" get the default element size x 1.6
(rounded to 0.001 mm), the mesh behind data/runs/nonlinear.jsonl.

Usage: uv run python -m open_gusset.batch cases.jsonl results.jsonl [--workers N] [--coarse]
"""

from __future__ import annotations

import argparse
import json
import os
import time
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from . import model as G
from .hand import hand_method


def one(case: dict) -> dict:
    t0 = time.perf_counter()
    out = dict(case)
    try:
        gp = G.make_param(
            case["t"],
            case["W"],
            case["L"],
            case["theta"],
            frame=case["frame"],
            brace=case["brace"],
            fy=case.get("fy", 350.0),
            mesh=case.get("mesh_override"),
            name=str(case["id"]),
        )
        out["hand"] = hand_method(gp)
        out["mesh"] = gp.mesh
        r = G.analyse(gp, nonlinear=case["kind"] == "nonlinear")
        out.update(r)
    except Exception as exc:  # noqa: BLE001 - recorded, not raised: one bad case must not stop the batch
        out["error"] = f"{type(exc).__name__}: {exc}"
        out["trace"] = traceback.format_exc()[-800:]
    out["total_wall_s"] = time.perf_counter() - t0
    out["host_cpus"] = os.cpu_count()
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("cases")
    p.add_argument("out")
    p.add_argument("--workers", type=int, default=os.cpu_count() or 1)
    p.add_argument("--coarse", action="store_true", help=f"default element size x {G.COARSE}")
    a = p.parse_args()
    cases = [json.loads(x) for x in Path(a.cases).read_text().splitlines() if x.strip()]
    if a.coarse:
        for c in cases:
            if c.get("mesh_override") is None:
                c["mesh_override"] = round(G.COARSE * G.default_mesh(c["W"], c["L"]), 3)
    done = set()
    if Path(a.out).exists():
        done = {json.loads(x)["id"] for x in Path(a.out).read_text().splitlines() if x.strip()}
    todo = [c for c in cases if c["id"] not in done]
    # Longest first (nonlinear, then thin plates) so the pool drains evenly.
    todo.sort(key=lambda c: (c["kind"] != "nonlinear", c["t"]))
    print(f"{len(cases)} cases, {len(done)} done, {len(todo)} to run on {a.workers} workers", flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(a.workers) as ex, open(a.out, "a") as f:
        futs = {ex.submit(one, c): c["id"] for c in todo}
        for i, fu in enumerate(as_completed(futs), 1):
            r = fu.result()
            f.write(json.dumps(r) + "\n")
            f.flush()
            msg = f"[{i}/{len(todo)} {time.time() - t0:.0f}s] {r['id']} {r['kind']} Pcr={r.get('Pcr_kN')} Pu={r.get('Pu_kN')} cpu={r.get('buck_cpu_s', 0) + r.get('nl_cpu_s', 0):.1f}s"
            print(msg + (f" ERROR {r['error'][:200]}" if "error" in r else ""), flush=True)
    Path(a.out + ".done").write_text(f"{time.time() - t0:.1f}\n")


if __name__ == "__main__":
    main()
