"""Held-out comparison of supplementary-measurement strategies.

Usage:  python -m experiments.run_experiments [--n-test N] [--n-stress N] [--model PATH]

Every two-measurement strategy uses exactly ONE supplementary whole-array
translation from the same feasible candidate set (equal budget).  The
"single" strategy uses one measurement in total and is reported as the
reference, not as an equal-budget competitor.  The "oracle" uses ground truth
and is an evaluation-only upper bound that cannot be deployed.
"""
from __future__ import annotations

import os
os.environ.setdefault("OMP_NUM_THREADS", "1")  # avoid thread oversubscription in worker pools

import argparse
import json
import os
import time
import multiprocessing as mp

import joblib
import numpy as np
import pandas as pd
from scipy.stats import binomtest, chi2

from ai.selection import recommend
from experiments.common import EXP, ROOT, sample_config
from simulation.core import Observation, make_scenario, measure
from simulation.metrics import evaluate

STRATS = ["single", "random", "fixed_half", "heuristic_geom", "heuristic_resid", "ai", "ai_gated", "oracle"]
SPLITS = [("test", "gaussian"), ("stress", "stripe"), ("confirm", "gaussian"), ("confirm_stress", "stripe")]
_MODEL = None


def _init(path):
    global _MODEL
    _MODEL = joblib.load(path)


def run_one(args):
    split, i, shape = args
    cfg = sample_config(split, i, shape)
    scn = make_scenario(cfg)
    m0 = measure(scn, (0.0, 0.0))
    obs = Observation(scn.plan, [m0])
    idx = np.flatnonzero(scn.plan.reference >= cfg.low_dose_cut)
    oracle_w = (np.abs(scn.truth.deviation_map.flat[idx]) >= cfg.tolerance).astype(np.float32)
    rows, devrows = [], []
    det_by = {}
    for st in STRATS:
        t = time.perf_counter()
        rec = recommend(obs, st, model=_MODEL, risk_override=oracle_w if st == "oracle" else None)
        rt = (time.perf_counter() - t) * 1000
        ms = [m0] if rec.shift is None else [m0, measure(scn, rec.shift)]
        ev = evaluate(scn, ms)
        det_by[st] = ev.pop("detected_vector")
        rows.append({"split": split, "scenario": i, "seed": cfg.seed, "shape": shape,
                     "field_type": cfg.field_type, "field_size_mm": round(cfg.field_size, 1),
                     "spacing_mm": cfg.detector.spacing, "det_size_mm": cfg.detector.size,
                     "noise_rel_pct": round(cfg.detector.noise_rel * 100, 3),
                     "strategy": st, "n_measurements": len(ms),
                     "shift_x_mm": None if rec.shift is None else rec.shift[0],
                     "shift_y_mm": None if rec.shift is None else rec.shift[1],
                     "status": rec.status, "runtime_ms": round(rt, 2), **ev})
    for j, d in enumerate(scn.truth.deviations):
        devrows.append({"split": split, "scenario": i, "shape": shape, "field_type": cfg.field_type,
                        "spacing_mm": cfg.detector.spacing, "det_size_mm": cfg.detector.size,
                        "noise_rel_pct": round(cfg.detector.noise_rel * 100, 3),
                        "n_dev_in_scenario": len(scn.truth.deviations), "dev_index": j,
                        "x_mm": round(d.x, 2), "y_mm": round(d.y, 2), "sigma_mm": round(d.sigma, 2),
                        "amplitude_pct": round(d.amplitude, 2), "hot": int(d.amplitude > 0),
                        **{f"det_{st}": int(det_by[st][j]) for st in STRATS}})
    return rows, devrows


# ---------------------------------------------------------------- statistics
def boot_ci(values_by_scn, fn, B, rng):
    """Cluster bootstrap over scenarios: returns (estimate, lo, hi)."""
    keys = list(values_by_scn.keys())
    est = fn([values_by_scn[k] for k in keys])
    bs = []
    for _ in range(B):
        pick = rng.integers(len(keys), size=len(keys))
        bs.append(fn([values_by_scn[keys[p]] for p in pick]))
    bs = np.array([b for b in bs if b == b])
    return est, float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def summarise(df, dv, B, seed):
    rng = np.random.default_rng(seed)
    out = {}
    single_det = dv.set_index(["scenario", "dev_index"])["det_single"]
    for st in STRATS:
        s = df[df.strategy == st]
        d = dv[["scenario", f"det_{st}", "det_single"]]
        by = {k: g[[f"det_{st}", "det_single"]].to_numpy() for k, g in d.groupby("scenario")}
        sens = lambda L: (np.concatenate(L)[:, 0].mean() if len(L) else np.nan)
        rescue = lambda L: (lambda A: A[A[:, 1] == 0, 0].mean() if (A[:, 1] == 0).any() else np.nan)(np.concatenate(L))
        fl = {k: g[["true_flags", "false_flags"]].to_numpy()[0] for k, g in s.groupby("scenario")}
        prec = lambda L: (lambda A: A[:, 0].sum() / max(A.sum(), 1))(np.array(L))
        ctrl = s[s.n_deviations == 0]
        ctrl_by = {k: v for k, v in zip(ctrl.scenario, ctrl.any_flag)}
        fpr = lambda L: float(np.mean(L)) if len(L) else np.nan
        e_s, l_s, h_s = boot_ci(by, sens, B, rng)
        e_r, l_r, h_r = boot_ci(by, rescue, B, rng)
        e_p, l_p, h_p = boot_ci(fl, prec, B, rng)
        e_f, l_f, h_f = boot_ci(ctrl_by, fpr, B, rng) if len(ctrl_by) else (np.nan,) * 3
        n_meas = int(s.n_measurements.iloc[0])
        out[st] = {
            "measurements_per_scenario": n_meas,
            "sensitivity": [e_s, l_s, h_s],
            "missed_rate": [1 - e_s, 1 - h_s, 1 - l_s],
            "rescue_rate_of_initially_missed": [e_r, l_r, h_r],
            "flag_precision": [e_p, l_p, h_p],
            "control_false_alarm_rate": [e_f, l_f, h_f],
            "control_specificity": [1 - e_f, 1 - h_f, 1 - l_f] if e_f == e_f else [np.nan] * 3,
            "mean_false_flags_per_scenario": float(s.false_flags.mean()),
            "mean_oot_sampled_fraction": float(s.oot_sampled_fraction.mean()),
            "extra_deviations_detected_per_100_supplementary_measurements":
                (float(100 * (dv[f"det_{st}"].sum() - dv["det_single"].sum()) / len(s)) if n_meas == 2 else 0.0),
            "median_selection_runtime_ms": float(s.runtime_ms.median()),
            "n_scenarios": int(len(s)), "n_deviations": int(len(dv)), "n_control_scenarios": int(len(ctrl)),
        }
        if st == "ai":
            out[st]["status_counts"] = s.status.value_counts().to_dict()
    # paired comparisons AI vs others.  Deviations are clustered within scenarios
    # (one scenario = one supplementary shift shared by all of its deviations), so the
    # per-deviation exact McNemar test assumes independence that does not hold.  It is
    # kept for reference; the cluster-aware tests are the ones used for inference.
    paired = {}
    for st in ["fixed_half", "random", "heuristic_geom", "heuristic_resid", "single", "ai_gated"]:
        a, b = dv["det_ai"].to_numpy(), dv[f"det_{st}"].to_numpy()
        by = {k: g[["det_ai", f"det_{st}"]].to_numpy() for k, g in dv.groupby("scenario")}
        diff = lambda L: (lambda A: A[:, 0].mean() - A[:, 1].mean())(np.concatenate(L))
        e, lo, hi = boot_ci(by, diff, B, rng)
        n01, n10 = int(((a == 0) & (b == 1)).sum()), int(((a == 1) & (b == 0)).sum())
        p = float(binomtest(n10, n10 + n01, 0.5).pvalue) if n10 + n01 > 0 else 1.0
        paired[f"ai_minus_{st}"] = {"sensitivity_difference": [e, lo, hi],
                                    "ai_only_detected": n10, "other_only_detected": n01,
                                    "mcnemar_exact_p_independence_assumed": p,
                                    **cluster_tests(dv, "det_ai", f"det_{st}", seed)}
    # Holm adjustment across the four pre-specified secondary comparisons
    sec = ["random", "heuristic_geom", "heuristic_resid", "single"]
    ps = sorted((paired[f"ai_minus_{k}"]["cluster_signflip_p"], k) for k in sec)
    run = 0.0
    for j, (pv, k) in enumerate(ps):
        run = max(run, min(1.0, (len(ps) - j) * pv))
        paired[f"ai_minus_{k}"]["cluster_signflip_p_holm"] = run
    # gated policy vs half-shift
    a, b = dv["det_ai_gated"].to_numpy(), dv["det_fixed_half"].to_numpy()
    by = {k: g[["det_ai_gated", "det_fixed_half"]].to_numpy() for k, g in dv.groupby("scenario")}
    diff = lambda L: (lambda A: A[:, 0].mean() - A[:, 1].mean())(np.concatenate(L))
    e, lo, hi = boot_ci(by, diff, B, rng)
    paired["ai_gated_minus_fixed_half"] = {"sensitivity_difference": [e, lo, hi],
                                           "ai_gated_only_detected": int(((a == 1) & (b == 0)).sum()),
                                           "other_only_detected": int(((a == 0) & (b == 1)).sum()),
                                           **cluster_tests(dv, "det_ai_gated", "det_fixed_half", seed)}
    return out, paired


def cluster_tests(dv, col_a, col_b, seed, n_perm=200_000):
    """Cluster-aware paired tests with the scenario as the unit.

    * Durkalski et al. (2003) clustered McNemar statistic:
      X2 = (sum_k b_k - sum_k c_k)^2 / sum_k (b_k - c_k)^2,  chi-square(1) reference.
    * Scenario-level paired sign-flip (randomisation) test on d_k = b_k - c_k.
    """
    g = dv.assign(_b=((dv[col_a] == 1) & (dv[col_b] == 0)).astype(int),
                  _c=((dv[col_a] == 0) & (dv[col_b] == 1)).astype(int)).groupby("scenario")[["_b", "_c"]].sum()
    d = (g._b - g._c).to_numpy()
    nz = d[d != 0]
    n_disc_scn = int(len(nz))
    multi = int(((g._b + g._c) > 1).sum())
    if len(nz) == 0:
        return {"clustered_mcnemar_p": 1.0, "cluster_signflip_p": 1.0, "n_scenarios_with_discordance": 0,
                "n_scenarios_with_more_than_one_discordant_deviation": 0}
    x2 = float(nz.sum() ** 2 / (nz ** 2).sum())
    r = np.random.default_rng([seed, 7])
    obs = abs(nz.sum())
    cnt = 0
    for _ in range(n_perm // 20_000):
        sg = r.choice([-1, 1], size=(20_000, len(nz)))
        cnt += int((np.abs(sg @ nz) >= obs - 1e-9).sum())
    return {"clustered_mcnemar_chi2": x2, "clustered_mcnemar_p": float(chi2.sf(x2, 1)),
            "cluster_signflip_p": (cnt + 1) / (n_perm + 1),
            "n_scenarios_with_discordance": n_disc_scn,
            "n_scenarios_with_more_than_one_discordant_deviation": multi}


def status_analysis(df, dv):
    """How often is the AI recommendation conclusive, and what does it do when it is not?"""
    ai = df[df.strategy == "ai"].set_index("scenario")
    hf = df[df.strategy == "fixed_half"].set_index("scenario")
    same = ((ai.shift_x_mm == hf.shift_x_mm) & (ai.shift_y_mm == hf.shift_y_mm))
    out = {"n_scenarios": int(len(ai)), "by_status": {}}
    dvs = dv.merge(ai[["status"]], left_on="scenario", right_index=True)
    for stt in ["ok", "low_evidence", "not_distinguishable"]:
        m = ai.status == stt
        g = dvs[dvs.status == stt]
        miss = g[g.det_single == 0]
        out["by_status"][stt] = {
            "n_scenarios": int(m.sum()), "fraction_of_scenarios": float(m.mean()),
            "ai_shift_identical_to_half_shift": int(same[m].sum()),
            "n_deviations": int(len(g)), "n_initially_missed": int(len(miss)),
            "sensitivity": {k: (float(g[f"det_{k}"].mean()) if len(g) else None) for k in STRATS},
            "rescue_rate": {k: (float(miss[f"det_{k}"].mean()) if len(miss) else None) for k in STRATS},
        }
    out["n_inconclusive"] = int((ai.status != "ok").sum())
    out["fraction_inconclusive"] = float((ai.status != "ok").mean())
    out["ai_shift_identical_to_half_shift_overall"] = int(same.sum())
    return out


def stratified(dv):
    dv = dv.copy()
    dv["sigma_bin"] = pd.cut(dv.sigma_mm, [0, 2.5, 4, 6, 20], labels=["1.5-2.5", "2.5-4", "4-6", "6-14 (extended)"])
    dv["amp_bin"] = pd.cut(dv.amplitude_pct.abs(), [0, 6, 9, 13], labels=["4-6", "6-9", "9-12"])
    dv["noise_bin"] = pd.cut(dv.noise_rel_pct, [0, 0.55, 0.8, 1.01], labels=["0.3-0.55", "0.55-0.8", "0.8-1.0"])
    dv["type"] = np.where(dv.hot == 1, "hot", "cold")
    tabs = {}
    for col in ["spacing_mm", "det_size_mm", "noise_bin", "field_type", "sigma_bin", "amp_bin", "type", "n_dev_in_scenario"]:
        g = dv.groupby(col, observed=True)
        t = g[[f"det_{s}" for s in STRATS]].mean().round(3)
        t.insert(0, "n_deviations", g.size())
        tabs[col] = t.reset_index().to_dict(orient="records")
    return tabs


def main(n_test, n_stress, model_path, workers):
    t0 = time.time()
    jobs = [(sp, i, shape) for sp, shape in SPLITS
            for i in range(n_test if shape == "gaussian" else n_stress)]
    with mp.get_context("spawn").Pool(workers, initializer=_init, initargs=(model_path,)) as pool:
        res = pool.map(run_one, jobs, chunksize=4)
    rows = [r for rr, _ in res for r in rr]
    devs = [d for _, dd in res for d in dd]
    df, dv = pd.DataFrame(rows), pd.DataFrame(devs)
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    df.to_csv(os.path.join(ROOT, "results", "experiment_results.csv"), index=False)
    dv.to_csv(os.path.join(ROOT, "results", "deviation_results.csv"), index=False)
    B = EXP["bootstrap_resamples"]
    summary = {"generated_unix": int(time.time()), "runtime_seconds": None,
               "model": os.path.relpath(model_path, ROOT),
               "note": "Synthetic simulation results; not clinical evidence. 'oracle' uses ground truth and is not deployable.",
               "budget_note": "single = 1 measurement; all other strategies = 2 measurements (initial + 1 supplementary).",
               "ci_method": (f"95% percentile cluster bootstrap over scenarios, B={B}. Paired tests: "
                             "clustered McNemar (Durkalski et al. 2003) and scenario-level sign-flip test "
                             "(primary); per-deviation exact McNemar reported for reference only because "
                             "deviations in the same scenario share one shift and are not independent."),
               "splits": {"test": "development-test set (seed offset 2e6): used in the failed v1 run and a "
                                  "quick check that informed v2 design decisions -> NOT independent",
                          "stress": "development stress set (seed offset 3e6): seen in v1 -> NOT independent",
                          "confirm": "confirmatory set (seed offset 6e6): generated and evaluated once, after "
                                     "all design decisions were frozen (docs/Confirmatory_Protocol.md)",
                          "confirm_stress": "confirmatory stress set (seed offset 7e6), same protocol"}}
    for split, _ in SPLITS:
        d, v = df[df.split == split], dv[dv.split == split]
        if len(d) == 0:
            continue
        s, p = summarise(d, v, B, EXP["global_seed"])
        summary[split] = {"n_scenarios": int(d.scenario.nunique()), "n_deviations": int(len(v)),
                          "strategies": s, "paired_ai_vs": p}
        summary[split]["stratified_sensitivity"] = stratified(v)
        summary[split]["ai_status_analysis"] = status_analysis(d, v)
    summary["runtime_seconds"] = round(time.time() - t0, 1)
    with open(os.path.join(ROOT, "results", "summary_metrics.json"), "w") as fh:
        json.dump(summary, fh, indent=2, default=float)
    cfg_out = {"experiment": EXP, "n_test": n_test, "n_stress": n_stress, "strategies": STRATS,
               "splits": [sp for sp, _ in SPLITS],
               "stress_test": "elongated stripe deviations (1-2 mm half-width, 15-35 mm long), a shape never seen in training",
               "model_path": os.path.relpath(model_path, ROOT)}
    with open(os.path.join(ROOT, "results", "experiment_config.json"), "w") as fh:
        json.dump(cfg_out, fh, indent=2)
    print(json.dumps({k: {st: [round(x, 3) for x in summary[k]["strategies"][st]["sensitivity"]]
                          for st in STRATS} for k, _ in SPLITS if k in summary}, indent=1))
    print("done in", summary["runtime_seconds"], "s")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-test", type=int, default=EXP["n_test"])
    ap.add_argument("--n-stress", type=int, default=EXP["n_stress"])
    ap.add_argument("--model", default=os.path.join(ROOT, "models", "risk_model.joblib"))
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 2)
    a = ap.parse_args()
    main(a.n_test, a.n_stress, a.model, a.workers)
