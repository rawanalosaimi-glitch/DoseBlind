"""Train the DoseBlind AI risk model.

Usage:  python -m experiments.train_model [--quick]

* Training data  : scenarios train[0..n_train)      (subsampled negatives)
* Model selection: first half of val scenarios      (average precision)
* Calibration    : second half of val scenarios     (isotonic regression)
* Test           : test scenarios, used ONCE for the reported pixel metrics
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import time

import joblib
import numpy as np
import sklearn
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from ai.features import FEATURE_NAMES
from ai.model import RiskModel, fit_ensemble
from experiments.common import EXP, ROOT, scenario_rows


def build(split, n, max_neg=None):
    Fs, ys, gs = [], [], []
    for i in range(n):
        F, y = scenario_rows(split, i, max_neg)
        Fs.append(F); ys.append(y); gs.append(np.full(len(y), i))
    return np.vstack(Fs), np.concatenate(ys), np.concatenate(gs)


def main(quick=False):
    t0 = time.time()
    n_tr, n_va, n_te = (EXP["n_train"], EXP["n_val"], EXP["n_test"]) if not quick else (60, 30, 30)
    Ftr, ytr, gtr = build("train", n_tr, EXP["max_negatives_per_train_scenario"])
    Fva, yva, gva = build("val", n_va)
    Fte, yte, _ = build("test", n_te)
    print(f"rows train={len(ytr)} (pos {ytr.mean():.3f}) val={len(yva)} test={len(yte)}  [{time.time()-t0:.0f}s]")

    sel = gva < n_va // 2      # model-selection half
    cal = ~sel                 # calibration half
    results = {}
    members_by = {}
    for name, params in EXP["model_candidates"].items():
        t = time.time()
        mem = fit_ensemble(Ftr, ytr, gtr, EXP["ensemble_members"], params, seed=EXP["global_seed"])
        p = np.mean([m.predict_proba(Fva[sel])[:, 1] for m in mem], 0)
        results[name] = {"val_average_precision": float(average_precision_score(yva[sel], p)),
                         "val_roc_auc": float(roc_auc_score(yva[sel], p)), "fit_seconds": time.time() - t}
        members_by[name] = mem
        print(name, results[name])
    # transparent linear baseline (not used for selection decisions)
    lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))
    lr.fit(Ftr, ytr)
    p = lr.predict_proba(Fva[sel])[:, 1]
    results["logistic_regression_baseline"] = {
        "val_average_precision": float(average_precision_score(yva[sel], p)),
        "val_roc_auc": float(roc_auc_score(yva[sel], p))}
    best = max(EXP["model_candidates"], key=lambda k: results[k]["val_average_precision"])
    members = members_by[best]

    p_cal_raw = np.mean([m.predict_proba(Fva[cal])[:, 1] for m in members], 0)
    iso = IsotonicRegression(out_of_bounds="clip", y_min=0, y_max=1).fit(p_cal_raw, yva[cal])
    model = RiskModel(members, iso, meta={})

    # one-time test evaluation
    p_te, sd_te = model.predict(Fte)
    p_te_raw, _ = model.predict_raw(Fte)
    bins = np.linspace(0, 1, 11)
    which = np.clip(np.digitize(p_te, bins) - 1, 0, 9)
    reliability = [{"bin": f"{bins[b]:.1f}-{bins[b+1]:.1f}", "n": int((which == b).sum()),
                    "mean_pred": float(p_te[which == b].mean()) if (which == b).any() else None,
                    "obs_freq": float(yte[which == b].mean()) if (which == b).any() else None}
                   for b in range(10)]
    perm = {}
    rng = np.random.default_rng(0)
    sub = rng.choice(len(yte), size=min(60000, len(yte)), replace=False)
    base_ap = average_precision_score(yte[sub], model.predict(Fte[sub])[0])
    for j, f in enumerate(FEATURE_NAMES):
        Fp = Fte[sub].copy(); Fp[:, j] = rng.permutation(Fp[:, j])
        perm[f] = float(base_ap - average_precision_score(yte[sub], model.predict(Fp)[0]))
    test = {"n_points": int(len(yte)), "prevalence": float(yte.mean()),
            "roc_auc": float(roc_auc_score(yte, p_te)),
            "average_precision": float(average_precision_score(yte, p_te)),
            "brier_calibrated": float(brier_score_loss(yte, p_te)),
            "brier_uncalibrated": float(brier_score_loss(yte, p_te_raw)),
            "mean_ensemble_sd": float(sd_te.mean()),
            "reliability": reliability,
            "permutation_importance_delta_AP": dict(sorted(perm.items(), key=lambda kv: -kv[1]))}
    print("TEST", {k: v for k, v in test.items() if k not in ("reliability", "permutation_importance_delta_AP")})

    meta = {"selected_model": best, "candidates": results, "test_pixel_metrics": test,
            "n_train_scenarios": n_tr, "n_val_scenarios": n_va, "n_test_scenarios": n_te,
            "train_rows": int(len(ytr)), "train_positive_fraction": float(ytr.mean()),
            "label": "grid point lies inside an out-of-tolerance region (|d_j| >= 3 % of D_ref,max) of a deviation j that the initial measurement did NOT detect",
            "features": FEATURE_NAMES, "params": EXP["model_candidates"][best],
            "ensemble_members": EXP["ensemble_members"], "quick": quick,
            "python": platform.python_version(), "sklearn": sklearn.__version__,
            "numpy": np.__version__, "train_seconds": time.time() - t0}
    model.meta = meta
    os.makedirs(os.path.join(ROOT, "models"), exist_ok=True)
    out = os.path.join(ROOT, "models", "risk_model.joblib" if not quick else "risk_model_quick.joblib")
    joblib.dump(model, out, compress=3)
    with open(os.path.join(ROOT, "models", "training_report.json" if not quick else "training_report_quick.json"), "w") as fh:
        json.dump(meta, fh, indent=2)
    print("saved", out, f"total {time.time()-t0:.0f}s")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    main(ap.parse_args().quick)
