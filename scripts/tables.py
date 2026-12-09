"""Print every number the docs quote, as Markdown tables, straight from data/.

Usage: uv run python scripts/tables.py
"""

import csv
import json

import numpy as np
from _common import DATA, NAMES, SPEC, all_runs, regimes, rows, specimen_runs, stats, summary

from open_gusset.hand import hand_method
from open_gusset.specimens import PRIMARY_AXIS, build
from open_gusset.surrogate import classify

runs = specimen_runs()
planned = {r["name"]: r for r in rows("specimens/planned-mesh.jsonl")}


def stat_row(label, fe, hand):
    a, b = stats(fe), stats(hand)
    return (
        f"| {label} | {a['n']} | {a['mean']:.2f} | {a['cov']:.2f} | {a['mae_pct']:.1f}% | {a['within10']} | {a['within15']} "
        f"| {b['mean']:.2f} | {b['cov']:.2f} | {b['mae_pct']:.1f}% | {b['within10']} | {b['within15']} |"
    )


STAT_HEAD = (
    "| Group | Tests | FE/test mean | COV | Mean abs error | Within 10% | Within 15% "
    "| Hand/test mean | COV | Mean abs error | Within 10% | Within 15% |\n|---|---|---|---|---|---|---|---|---|---|---|---|"
)
v2runs = all_runs()
print("## Version 2: all 22 tests, chamfer-midpoint axis\n")
print(
    "| Test | Series | t (mm) | Brace end | Angle | Test (kN) | FE (kN) | FE vs test | Limit point | Hand (kN) | Hand / test |"
)
print("|---|---|---|---|---|---|---|---|---|---|---|")
for n, sp in SPEC.items():
    r = v2runs[(n, PRIMARY_AXIS)]
    lp = "yes" if r.get("Pu_valid", not r.get("Pu_at_end")) else "no"
    print(
        f"| {n} | {regimes(n)['Series']} | {sp.t} | {regimes(n)['Brace end']} | {regimes(n)['Brace angle']} "
        f"| {sp.test_kN:g} | {r['Pu_kN']:.0f} | {100 * (r['Pu_kN'] / sp.test_kN - 1):+.1f}% | {lp} "
        f"| {r['hand']['Cr_kN']:.0f} | {r['hand']['Cr_kN'] / sp.test_kN:.2f} |"
    )


def ratios(names, axis=PRIMARY_AXIS):
    fe = [v2runs[(n, axis)]["Pu_kN"] / SPEC[n].test_kN for n in names]
    hd = [v2runs[(n, axis)]["hand"]["Cr_kN"] / SPEC[n].test_kN for n in names]
    return fe, hd


print("\n## Version 2 statistics by regime, chamfer-midpoint axis\n")
print(STAT_HEAD)
print(stat_row("All", *ratios(list(SPEC))))
for regime in ("Brace end", "Brace angle", "Thickness", "Series", "Specimen history"):
    for g in dict.fromkeys(regimes(n)[regime] for n in SPEC):
        print(stat_row(f"{regime}: {g}", *ratios([n for n in SPEC if regimes(n)[regime] == g])))
ser194 = [n for n in SPEC if SPEC[n].series != "HC"]
print(stat_row("SER 194 only", *ratios(ser194)))
print(stat_row("The first five", *ratios(list(NAMES))))
print("\n## Version 2 statistics, SER 194 tests, corner axis (sensitivity)\n")
print(STAT_HEAD)
print(stat_row("SER 194, corner axis", *ratios(ser194, "corner")))
print(stat_row("SER 194, chamfer midpoint", *ratios(ser194)))
print(
    stat_row(
        "All 22, corner axis for SER 194",
        *(
            [
                a + b
                for a, b in zip(
                    ratios(ser194, "corner"), ratios([n for n in SPEC if SPEC[n].series == "HC"]), strict=True
                )
            ]
        ),
    )
)
print()

print("## Published FE of the same tests: Yam and Cheng, SER 207 Table 2.1 (ANSYS, plastic bifurcation)\n")
ser207 = list(csv.DictReader((DATA / "specimens" / "ser207-table2.1.csv").open()))
e207 = np.array([float(r["ansys_kN"]) / float(r["test_kN"]) - 1 for r in ser207])
e_ours = np.array([v2runs[(r["name"], PRIMARY_AXIS)]["Pu_kN"] / float(r["test_kN"]) - 1 for r in ser207])
print("| Test | Test (kN) | SER 207 FE (kN) | SER 207 vs test | This model vs test |\n|---|---|---|---|---|")
for r, a, b in zip(ser207, e207, e_ours, strict=True):
    print(f"| {r['name']} | {r['test_kN']} | {r['ansys_kN']} | {100 * a:+.1f}% | {100 * b:+.1f}% |")
for label, e in (("SER 207", e207), ("this model", e_ours)):
    print(
        f"{label}: mean abs error {100 * np.mean(np.abs(e)):.1f}%, within 10%: {int(np.sum(np.abs(e) <= 0.1))} of {len(e)}"
    )
print()

print("## Sensitivity runs (not protocol results), chamfer-midpoint axis\n")
pinned = {r["name"]: r for r in rows("specimens/sensitivity-pinned-brace.jsonl")}
amp25 = {r["name"]: r for r in rows("specimens/sensitivity-imperfection-lavg25.jsonl")}
assert all(r["brace_rot"] == "free" for r in pinned.values()) and all(r["amp_ratio"] == 25 for r in amp25.values())
print(
    "| Test | Protocol FE vs test | Pinned brace end | Imperfection Lavg / 25 | Pcr protocol (kN) | Pcr pinned (kN) |"
)
print("|---|---|---|---|---|---|")
for n in SPEC:
    base = v2runs[(n, PRIMARY_AXIS)]
    a25 = f"{amp25[n]['err_pct']:+.1f}%" if n in amp25 else ""
    print(
        f"| {n} | {base['err_pct'] if 'err_pct' in base else 100 * (base['Pu_kN'] / SPEC[n].test_kN - 1):+.1f}% "
        f"| {pinned[n]['err_pct']:+.1f}% | {a25} | {base['Pcr_kN']:.0f} | {pinned[n]['Pcr_kN']:.0f} |"
    )
hu = [n for n in SPEC if SPEC[n].series == "HC"]
print()
print("| Sensitivity | Tests | FE/test mean | COV | Mean abs error | Within 10% | Within 15% |")
print("|---|---|---|---|---|---|---|")
for label, names, src in (
    ("SER 194, pinned brace end", ser194, pinned),
    ("Hu, pinned brace end", hu, pinned),
    ("Hu, imperfection Lavg / 25", hu, amp25),
):
    a = stats([src[n]["Pu_kN"] / SPEC[n].test_kN for n in names])
    print(
        f"| {label} | {a['n']} | {a['mean']:.2f} | {a['cov']:.2f} | {a['mae_pct']:.1f}% | {a['within10']} | {a['within15']} |"
    )
print("\nSway of the brace end (protocol runs; Hu's Free tests had 50 mm of roller travel):")
for r in rows("specimens/sway-at-peak.jsonl"):
    at_test = "never reached" if r["sway_at_test_load_mm"] is None else f"{r['sway_at_test_load_mm']:.1f} mm"
    print(
        f"- {r['name']}: at the FE peak {r['sway_at_peak_mm']:.1f} mm; when the FE load reaches the test peak {at_test}"
    )
hu_csv = list(csv.DictReader((DATA / "specimens" / "hu-table5.1.csv").open()))
print("\n| Hu test | Test (kN) | Hu's elastic FE, BASP (kN) | This model's Pcr (kN) | Ratio |\n|---|---|---|---|---|")
for r in hu_csv:
    pcr = v2runs[(r["name"], PRIMARY_AXIS)]["Pcr_kN"]
    print(f"| {r['name']} | {r['test_kN']} | {r['basp_kN']} | {pcr:.0f} | {pcr / float(r['basp_kN']):.2f} |")
print()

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

print("\n## Hand method against published loads (SER 194), both brace axes\n")
print("| Test | Whitmore yield (kN) | Published | Cr, chamfer midpoint (kN) | Cr, corner (kN) | Published Thornton |")
print("|---|---|---|---|---|---|")
for n in [m for m in SPEC if SPEC[m].pub_thornton_kN and not m.endswith("R")]:
    h, hc = hand_method(build(n)), hand_method(build(n, axis="corner"))
    pt = SPEC[n].pub_thornton_kN
    print(
        f"| {n} | {h['Py_kN']:.0f} | {SPEC[n].pub_whitmore_kN:.0f} | {h['Cr_kN']:.0f} ({100 * (h['Cr_kN'] / pt - 1):+.1f}%) "
        f"| {hc['Cr_kN']:.0f} ({100 * (hc['Cr_kN'] / pt - 1):+.1f}%) | {pt:.0f} |"
    )
hr = [v2runs[(n, PRIMARY_AXIS)]["hand"]["Cr_kN"] / SPEC[n].test_kN for n in SPEC]
hs = [v2runs[(n, PRIMARY_AXIS)]["hand"]["Cr_kN"] / SPEC[n].test_kN for n in ser194]
print(
    f"hand / test, all 22: mean {np.mean(hr):.2f}, range {min(hr):.2f}-{max(hr):.2f}; 1.00 or more (rounded): "
    f"{[n for n, x in zip(SPEC, hr, strict=True) if x >= 0.995]}"
)
print(f"hand / test, SER 194: mean {np.mean(hs):.2f}, range {min(hs):.2f}-{max(hs):.2f}")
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
