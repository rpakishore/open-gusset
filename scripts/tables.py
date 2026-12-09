"""Print every number the docs quote, as Markdown tables, straight from data/.

Usage: uv run python scripts/tables.py
"""

import json

import numpy as np
from _common import NAMES, SPEC, rows, specimen_runs, summary

from open_gusset.hand import hand_method
from open_gusset.specimens import build
from open_gusset.surrogate import classify

runs = specimen_runs()
planned = {r["name"]: r for r in rows("specimens/planned-mesh.jsonl")}

print("## Alberta specimens, coarse mesh, corner axis\n")
print("| Specimen | t (mm) | Test Pu (kN) | FE Pu (kN) | FE vs test | S16/Thornton (kN) | Published Thornton (kN) |")
print("|---|---|---|---|---|---|---|")
for n in NAMES:
    r = runs[(n, "corner")]
    print(
        f"| {n} | {SPEC[n].t} | {r['test_Pu_kN']:.0f} | {r['Pu_kN']:.0f} | {r['err_pct']:+.1f}% "
        f"| {r['hand']['Cr_kN']:.0f} | {SPEC[n].pub_thornton_kN:.0f} |"
    )
for axis in ("corner", "mid"):
    e = np.array([runs[(n, axis)]["err_pct"] for n in NAMES])
    print(
        f"\n{axis}: mean abs error {np.mean(np.abs(e)):.2f}%, within 10%: {int(np.sum(np.abs(e) <= 10))} of 5, "
        f"FE/test mean {np.mean(1 + e / 100):.2f}"
    )
s16_test = [runs[(n, "corner")]["hand"]["Cr_kN"] / SPEC[n].test_kN for n in NAMES]
print(f"S16 / test mean {np.mean(s16_test):.2f}, range {min(s16_test):.2f}-{max(s16_test):.2f}")

print("\n## Hand method against published loads (SER 194)\n")
print("| Specimen | Whitmore yield (kN) | Published | Thornton S16 (kN) | Published |")
print("|---|---|---|---|---|")
for n in NAMES:
    h = hand_method(build(n))
    print(
        f"| {n} | {h['Py_kN']:.0f} | {SPEC[n].pub_whitmore_kN:.0f} | {h['Cr_kN']:.0f} | {SPEC[n].pub_thornton_kN:.0f} |"
    )

print("\n## Mesh: planned vs coarse (specimens)\n")
print("| Specimen | Planned mesh (mm) | Pu (kN) | vs test | Coarse mesh (mm) | Pu (kN) | vs test |")
print("|---|---|---|---|---|---|---|")
for n in NAMES:
    p, c = planned[n], runs[(n, "corner")]
    print(
        f"| {n} | {p['mesh']:g} | {p['Pu_kN']:.0f} | {p['err_pct']:+.1f}% | {c['mesh']:g} | {c['Pu_kN']:.0f} "
        f"| {c['err_pct']:+.1f}% |"
    )

print("\n## GP1 sensitivity (planned mesh unless stated)\n")
print("| Case | Pu (kN) | vs test | Peak before the end of the run |")
print("|---|---|---|---|")
for r in rows("specimens/gp1-sensitivity.jsonl"):
    case = f"mesh {r['mesh']:g} mm" if r["mesh"] != 10.0 else f"imperfection Lavg/{r['amp_ratio']:g}"
    print(f"| {case} | {r['Pu_kN']:.0f} | {r['err_pct']:+.1f}% | {'no' if r['Pu_at_end'] else 'yes'} |")

print("\n## Synthetic plates\n")
s = summary()
nl = rows("runs/nonlinear.jsonl")
nlp = {r["id"]: r for r in rows("runs/nonlinear-planned-mesh.jsonl")}
d = [100 * (r["Pu_kN"] / nlp[r["id"]]["Pu_kN"] - 1) for r in nl if nlp[r["id"]].get("Pu_kN")]
print(f"coarse vs planned Pu: {len(d)} pairs, mean {np.mean(d):+.2f}%, max {max(d):+.2f}%, min {min(d):+.2f}%")
failed = [r["id"] for r in nlp.values() if not r.get("Pu_kN")]
print(f"planned mesh runs without a curve: {failed}")
kinds = {k: sum(classify(r) == k for r in nl) for k in ("limit", "plateau", "rising", "failed")}
print(f"coarse nonlinear end states: {kinds}")
x = s["nonlinear"]["s16_over_fe"]
print(f"S16/FE: mean {x['mean']:.2f}, COV {x['cov']:.2f}, range {x['min']:.2f}-{x['max']:.2f}")
print(f"S16/FE clamped {s['nonlinear']['s16_over_fe_clamped']:.2f}, pinned {s['nonlinear']['s16_over_fe_pinned']:.2f}")
y = s["nonlinear"]["fe_over_whitmore_yield"]
print(f"FE/Whitmore yield: mean {y['mean']:.2f}, range {y['min']:.2f}-{y['max']:.2f}")
pc = [r["Pu_kN"] / r["Pcr_kN"] for r in nl]
print(f"plates with Pu > Pcr: {[(r['id'], round(v, 2)) for r, v in zip(nl, pc, strict=True) if v > 1]}")
for k in ("mlp-log", "mlp-raw"):
    m = s[k]
    print(
        f"{k}: test MAPE {m['test_mape']:.2f}%, p90 {m['test_p90_ape']:.1f}%, max {m['test_max_ape']:.1f}%, "
        f"train {m['train_mape']:.2f}%, hidden {m['hidden']}, alpha {m['alpha']}"
    )
h = s["hand_K065"]
print(
    f"hand K=0.65 elastic: MAPE {h['test_mape']:.1f}%, Pe/Pcr mean {h['ratio_mean']:.2f}, COV {h['ratio_cov']:.2f}, "
    f"clamped {h['mape_clamped']:.0f}%, pinned {h['mape_pinned']:.0f}%"
)
k = s["hand_Kfit"]
print(f"hand K fitted: clamped {k['K']['clamped']:.2f}, pinned {k['K']['pinned']:.2f}, MAPE {k['test_mape']:.0f}%")
el = rows("runs/elastic.jsonl")
pcr = [r["Pcr_kN"] for r in el]
print(
    f"elastic Pcr range {min(pcr):.0f} kN to {max(pcr) / 1000:.0f} MN; median nodes {np.median([r['nodes'] for r in el]):.0f}"
)
cases = rows("cases/nonlinear.jsonl") + rows("cases/elastic.jsonl")
for key in ("t", "W", "L", "theta"):
    v = [c[key] for c in cases]
    print(f"{key}: {min(v)} to {max(v)}")
print(json.dumps({"frame": {f: sum(c["frame"] == f for c in cases) for f in ("clamped", "pinned")}}))

print("\n## Timing, Intel i7-12700, one model per core, 6 at once\n")
print("| Plate | t (mm) | Coarse mesh (mm) | CPU s | Planned mesh (mm) | CPU s | Planned / coarse |")
print("|---|---|---|---|---|---|---|")
tc = {r["id"]: r for r in rows("runs/timing-i7-12700-coarse.jsonl")}
tp = {r["id"]: r for r in rows("runs/timing-i7-12700-planned.jsonl")}
cpu = {}
for k in sorted(tc):
    a, b = tc[k], tp[k]
    ca, cb = a["buck_cpu_s"] + a["nl_cpu_s"], b["buck_cpu_s"] + b["nl_cpu_s"]
    cpu[k] = (ca, cb)
    print(f"| {k} | {a['t']} | {a['mesh']:.1f} | {ca:.0f} | {b['mesh']:.1f} | {cb:.0f} | {cb / ca:.2f} |")
ca = np.array([v[0] for v in cpu.values()])
ratio = np.array([v[1] / v[0] for v in cpu.values()])
print(
    f"coarse: {ca.min() / 60:.1f} to {ca.max() / 60:.1f} min, median {np.median(ca) / 60:.1f}; "
    f"planned / coarse {ratio.min():.1f} to {ratio.max():.1f}"
)
