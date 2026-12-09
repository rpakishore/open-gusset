"""Surrogate for the elastic buckling load, and the hand-method comparison.

Split (fixed before training): ids e000-e149 train, e150-e199 held out.
Models (hyperparameters picked by 5-fold CV on the training set only, then a 10-seed
ensemble refit on all 150):
- mlp-raw: inputs t, W, L, theta, clamped (standardised); target Pcr (standardised).
- mlp-log: inputs log t, log W, log L, theta, clamped; target log Pcr.
Hand method on the same held-out plates: elastic Thornton strip, Pe = pi^2 E A / (K Lavg / r)^2
with K = 0.65 (the S16 / Thornton practice), and the same with the K that best fits the
training set (one K per restraint type, a fair calibration).
Nonlinear: S16 Cr (n = 1.34, phi = 1, Thornton strip, K = 0.65) against FE Pu, plus timings.

Usage: uv run python -m open_gusset.surrogate results.jsonl [more.jsonl ...] --out summary.json
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
from sklearn.model_selection import KFold
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler


def mape(y, p) -> float:
    y, p = np.asarray(y), np.asarray(p)
    return float(np.mean(np.abs(p / y - 1)) * 100)


def classify(r) -> str:
    """limit: the load fell >= 1% after its peak. plateau: over the last quarter of the
    applied shortening the load changed < 1% (a yield plateau: elastic-perfectly plastic
    steel, so the plateau is the capacity). rising: neither, capacity not reached."""
    c = r.get("curve")
    if not c:
        return "failed"
    peak = max(p[1] for p in c)
    if c[-1][1] < 0.99 * peak:
        return "limit"
    d_end = c[-1][0]
    ref = min(c, key=lambda p: abs(p[0] - 0.75 * d_end))
    return "plateau" if abs(c[-1][1] - ref[1]) < 0.01 * peak else "rising"


def feats(rows, log: bool) -> np.ndarray:
    x = []
    for r in rows:
        t, w, length = r["t"], r["W"], r["L"]
        if log:
            t, w, length = math.log(t), math.log(w), math.log(length)
        x.append([t, w, length, r["theta"], 1.0 if r["frame"] == "clamped" else 0.0])
    return np.array(x)


class Ens:
    def __init__(self, log: bool, hidden, alpha, seeds=10):
        self.log, self.hidden, self.alpha, self.seeds = log, hidden, alpha, seeds

    def fit(self, rows, y):
        x = feats(rows, self.log)
        self.sx = StandardScaler().fit(x)
        tgt = np.log(y) if self.log else np.asarray(y, float)
        self.my, self.sy = tgt.mean(), tgt.std()
        z = (tgt - self.my) / self.sy
        self.models = [
            MLPRegressor(
                hidden_layer_sizes=self.hidden, alpha=self.alpha, solver="lbfgs", max_iter=5000, random_state=s
            ).fit(self.sx.transform(x), z)
            for s in range(self.seeds)
        ]
        return self

    def predict(self, rows):
        x = self.sx.transform(feats(rows, self.log))
        z = np.mean([m.predict(x) for m in self.models], axis=0)
        out = z * self.sy + self.my
        return np.exp(out) if self.log else out


GRID = [((16,), 1e-3), ((32, 32), 1e-4), ((32, 32), 1e-3), ((32, 32), 1e-2), ((64, 64), 1e-3), ((64, 64, 64), 1e-3)]


def pick(rows, y, log: bool):
    scores = []
    for hidden, alpha in GRID:
        errs = []
        for tr, va in KFold(5, shuffle=True, random_state=0).split(rows):
            m = Ens(log, hidden, alpha, seeds=3).fit([rows[i] for i in tr], y[tr])
            errs.append(mape(y[va], m.predict([rows[i] for i in va])))
        scores.append((float(np.mean(errs)), hidden, alpha))
    scores.sort(key=lambda s: s[0])
    return scores


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("results", nargs="+")
    p.add_argument("--out", default="summary.json")
    a = p.parse_args()
    rows = [json.loads(x) for f in a.results for x in Path(f).read_text().splitlines() if x.strip()]
    el = sorted([r for r in rows if r["kind"] == "elastic"], key=lambda r: r["id"])
    nl = sorted([r for r in rows if r["kind"] == "nonlinear"], key=lambda r: r["id"])
    summ: dict = {"elastic_cases": len(el), "nonlinear_cases": len(nl)}
    bad = [r["id"] for r in el if not r.get("Pcr_kN")]
    summ["elastic_failed"] = bad
    el = [r for r in el if r.get("Pcr_kN")]
    train = [r for r in el if int(r["id"][1:]) < 150]
    test = [r for r in el if int(r["id"][1:]) >= 150]
    ytr = np.array([r["Pcr_kN"] for r in train])
    yte = np.array([r["Pcr_kN"] for r in test])
    summ["n_train"], summ["n_test"] = len(train), len(test)
    for log in (False, True):
        name = "mlp-log" if log else "mlp-raw"
        cv = pick(train, ytr, log)
        _, hidden, alpha = cv[0]
        m = Ens(log, hidden, alpha).fit(train, ytr)
        pr = m.predict(test)
        ape = np.abs(pr / yte - 1) * 100
        summ[name] = {
            "cv": [(round(s, 2), list(h), al) for s, h, al in cv],
            "hidden": list(hidden),
            "alpha": alpha,
            "test_mape": mape(yte, pr),
            "test_max_ape": float(ape.max()),
            "test_p90_ape": float(np.percentile(ape, 90)),
            "train_mape": mape(ytr, m.predict(train)),
        }
        print(name, json.dumps(summ[name]))
    # Hand method, elastic.
    pe = np.array([r["hand"]["Pe_kN"] for r in test])
    summ["hand_K065"] = {
        "test_mape": mape(yte, pe),
        "ratio_mean": float(np.mean(pe / yte)),
        "ratio_cov": float(np.std(pe / yte) / np.mean(pe / yte)),
    }
    for fr in ("clamped", "pinned"):
        idx = [i for i, r in enumerate(test) if r["frame"] == fr]
        summ["hand_K065"][f"mape_{fr}"] = mape(yte[idx], pe[idx])
    # Best single K per frame type on the training set (Pe scales with 1/K^2).
    cal = {}
    for fr in ("clamped", "pinned"):
        tr = [r for r in train if r["frame"] == fr]
        ratio = np.array([r["hand"]["Pe_kN"] / r["Pcr_kN"] for r in tr])  # = (Kfit/0.65)^2 per case
        k = 0.65 * math.sqrt(float(np.exp(np.mean(np.log(ratio)))))
        cal[fr] = k
    pe_cal = np.array([r["hand"]["Pe_kN"] * (0.65 / cal[r["frame"]]) ** 2 for r in test])
    summ["hand_Kfit"] = {"K": cal, "test_mape": mape(yte, pe_cal)}
    print("hand", json.dumps(summ["hand_K065"]), json.dumps(summ["hand_Kfit"]))
    # Timings.
    bc = np.array([r["buck_cpu_s"] for r in el])
    summ["elastic_cpu_s"] = {
        "mean": float(bc.mean()),
        "median": float(np.median(bc)),
        "max": float(bc.max()),
        "nodes_median": float(np.median([r["nodes"] for r in el])),
    }
    # Nonlinear.
    for r in nl:
        r["pu_kind"] = classify(r)
    nl_ok = [r for r in nl if r.get("Pu_kN")]
    cpu = np.array([r.get("buck_cpu_s", 0) + r.get("nl_cpu_s", 0) for r in nl])
    wall = np.array([r.get("total_wall_s", 0) for r in nl])
    valid = [r for r in nl_ok if r["pu_kind"] in ("limit", "plateau")]
    summ["nonlinear"] = {
        "n": len(nl),
        "with_curve": len(nl_ok),
        "valid_peak": len(valid),
        "kinds": {k: sum(1 for r in nl if r["pu_kind"] == k) for k in ("limit", "plateau", "rising", "failed")},
        "ccx_completed": sum(1 for r in nl if r.get("nl_ok")),
        "cpu_min": {
            "mean": float(cpu.mean() / 60),
            "median": float(np.median(cpu) / 60),
            "max": float(cpu.max() / 60),
            "over_5": int((cpu > 300).sum()),
        },
        "wall_min": {"mean": float(wall.mean() / 60), "max": float(wall.max() / 60)},
    }
    if valid:
        fe = np.array([r["Pu_kN"] for r in valid])
        cr = np.array([r["hand"]["Cr_kN"] for r in valid])
        py = np.array([r["hand"]["Py_kN"] for r in valid])
        summ["nonlinear"]["s16_over_fe"] = {
            "mean": float(np.mean(cr / fe)),
            "cov": float(np.std(cr / fe) / np.mean(cr / fe)),
            "min": float(np.min(cr / fe)),
            "max": float(np.max(cr / fe)),
            "mape": mape(fe, cr),
        }
        summ["nonlinear"]["fe_over_whitmore_yield"] = {
            "mean": float(np.mean(fe / py)),
            "min": float(np.min(fe / py)),
            "max": float(np.max(fe / py)),
        }
        for fr in ("clamped", "pinned"):
            sel = [i for i, r in enumerate(valid) if r["frame"] == fr]
            if sel:
                summ["nonlinear"][f"s16_over_fe_{fr}"] = float(np.mean(cr[sel] / fe[sel]))
    summ["nonlinear"]["invalid"] = [
        {
            "id": r["id"],
            "nl_ok": r.get("nl_ok"),
            "Pu_at_end": r.get("Pu_at_end"),
            "points": r.get("nl_points"),
            "err": (r.get("error") or r.get("nl_tail") or "")[-160:],
        }
        for r in nl
        if r["pu_kind"] not in ("limit", "plateau")
    ]
    print("nonlinear", json.dumps(summ["nonlinear"]))
    Path(a.out).write_text(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
