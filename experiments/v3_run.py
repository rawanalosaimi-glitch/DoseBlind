"""V3 experiment: certificate-guided supplementary shift vs strong baselines.

Usage:
  python -m experiments.v3_run --split v3_dev --shape physical --n 200 --out results/v3/dev   (feasibility / development)
  python -m experiments.v3_run --protocol                                                    (frozen confirmatory run)

Equal budget: every one-shift strategy adds exactly ONE whole-array translation chosen from the
same feasible candidate set; every two-shift strategy adds exactly TWO.  "single" (no extra
measurement) is the reference; "oracle" reads ground truth (evaluation-only upper bound).
"""
from __future__ import annotations

import os
os.environ.setdefault("OMP_NUM_THREADS", "1")

import argparse
import json
import multiprocessing as mp
import time

import joblib
import numpy as np
import pandas as pd
from scipy.stats import binomtest

from ai.selection import recommend, half_shift
from experiments.common import EXP, ROOT, sample_config
from experiments.run_experiments import cluster_tests
from observability.certificate import compute_certificate, greedy_shifts, predicted_detection
from simulation.core import Observation, make_scenario, measure
from simulation.metrics import evaluate

ONE = ["random", "fixed_half", "heuristic_geom", "ai_v2", "certificate", "oracle"]   # exactly 1 extra shift
TWO = ["fixed_thirds", "certificate_two"]                                              # exactly 2 extra shifts
POLICIES = ["spacing_rule", "cert_alloc_1", "cert_alloc_2"]                            # 0-2 extra shifts per plan
STRATS = ["single"] + ONE + TWO + POLICIES
# Frozen on development data (results/v3/dev): certificate thresholds for the allocation policies
T_ALLOC_1 = 0.80   # operating point whose mean budget on dev was <= 1 extra measurement
T_ALLOC_2 = 0.92   # operating point whose dev sensitivity matched "always two shifts"
SPACING_RULE = {5.0: 0, 7.0: 1, 10.0: 2}   # best plan-agnostic rule at ~1 extra on dev


def allocate(cert, S, s, T):
    """Smallest k in {0,1,2} whose fixed pattern reaches predicted library detection >= T."""
    pats = fixed_patterns(S, s)
    for k in (0, 1, 2):
        if cert.expected_detection([cert.index_of(x) for x in pats[k]]) >= T:
            return k
    return 2


def fixed_patterns(S, s):
    sn = lambda t: tuple(S[_nearest(S, t)])
    return {0: [], 1: [sn((s / 2, s / 2))], 2: [sn((s / 3, 2 * s / 3)), sn((2 * s / 3, s / 3))]}


_MODEL = None


def _init(path):
    global _MODEL
    _MODEL = joblib.load(path)


def _nearest(shifts, t):
    return int(np.argmin(np.abs(shifts - np.asarray(t)).sum(1)))


def run_one(args):
    split, i, shape = args
    cfg = sample_config(split, i, shape)
    scn = make_scenario(cfg)
    m0 = measure(scn, (0.0, 0.0))
    obs = Observation(scn.plan, [m0])
    t0 = time.perf_counter()
    cert = compute_certificate(scn.plan)           # plan-only: no measurement, no ground truth
    g2 = greedy_shifts(cert, 2)
    S = cert.shifts
    s = cfg.detector.spacing
    pats = fixed_patterns(S, s)
    k1, k2 = allocate(cert, S, s, T_ALLOC_1), allocate(cert, S, s, T_ALLOC_2)
    t_cert = (time.perf_counter() - t0) * 1000
    hi = _nearest(S, half_shift(obs, S))
    choice = {
        "single": [],
        "random": [tuple(recommend(obs, "random").shift)],
        "fixed_half": [tuple(S[hi])],
        "heuristic_geom": [tuple(recommend(obs, "heuristic_geom").shift)],
        "ai_v2": [tuple(recommend(obs, "ai", model=_MODEL).shift)],
        "certificate": [tuple(S[g2[0]])],
        "fixed_thirds": pats[2],
        "certificate_two": [tuple(S[g2[0]]), tuple(S[g2[1]])],
        "spacing_rule": pats[SPACING_RULE.get(s, 1)],
        "cert_alloc_1": pats[k1],
        "cert_alloc_2": pats[k2],
    }
    idx = np.flatnonzero(scn.plan.reference >= cfg.low_dose_cut)
    w = (np.abs(scn.truth.deviation_map.flat[idx]) >= cfg.tolerance).astype(np.float32)
    choice["oracle"] = [tuple(recommend(obs, "oracle", risk_override=w).shift)]
    rows, devrows, det_by = [], [], {}
    for st in STRATS:
        ms = [m0] + [measure(scn, sh) for sh in choice[st]]
        ev = evaluate(scn, ms)
        det_by[st] = ev.pop("detected_vector")
        rows.append({"split": split, "scenario": i, "seed": cfg.seed, "shape": shape, "field_type": cfg.field_type,
                     "spacing_mm": s, "det_size_mm": cfg.detector.size,
                     "noise_rel_pct": round(cfg.detector.noise_rel * 100, 3), "strategy": st,
                     "n_measurements": len(ms), "shifts": json.dumps(choice[st]), **ev})
    ci = [_nearest(S, sh) for sh in choice["certificate"]]
    cert_row = {"split": split, "scenario": i, "certificate_ms": round(t_cert, 1),
                "n_hypotheses": len(cert.lib_meta),
                "pred_lib_detection_base": cert.expected_detection([]),
                "pred_lib_detection_half": cert.expected_detection([hi]),
                "pred_lib_detection_cert": cert.expected_detection(ci),
                "pred_lib_detection_thirds": cert.expected_detection([cert.index_of(x) for x in pats[2]]),
                "pred_lib_detection_cert_two": cert.expected_detection(g2),
                "blind_spots_base": cert.blind_spots([]), "blind_spots_half": cert.blind_spots([hi]),
                "blind_spots_cert": cert.blind_spots(ci), "blind_spots_cert_two": cert.blind_spots(g2),
                "blind_spots_thirds": cert.blind_spots([cert.index_of(x) for x in pats[2]]),
                "n_locations": len(cert.mde_table([])), "alloc_1_extra": k1, "alloc_2_extra": k2}
    for j, d in enumerate(scn.truth.deviations):
        f = d.field(*scn.plan.grid.mesh())
        r = {"split": split, "scenario": i, "shape": shape, "field_type": cfg.field_type, "spacing_mm": s,
             "det_size_mm": cfg.detector.size, "noise_rel_pct": round(cfg.detector.noise_rel * 100, 3),
             "n_dev_in_scenario": len(scn.truth.deviations), "dev_index": j,
             "etype": d.etype or d.kind, "delta_mm": round(d.delta, 3), "peak_abs_pct": round(float(np.abs(f).max()), 2),
             "relevant": int(np.abs(f).max() >= cfg.tolerance),
             **{f"det_{st}": int(det_by[st][j]) for st in STRATS}}
        if shape == "physical":   # calibration of the certificate's forward model (truth used for EVALUATION only)
            r["pred_single"] = predicted_detection(scn.plan, f, [(0.0, 0.0)])
            r["pred_certificate"] = predicted_detection(scn.plan, f, [(0.0, 0.0)] + choice["certificate"])
            r["pred_fixed_half"] = predicted_detection(scn.plan, f, [(0.0, 0.0)] + choice["fixed_half"])
            # naive comparator: noise-free geometric coverage (any detector whose area-averaged |dD| >= tau)
            from observability.certificate import area_average, sample_stack
            from simulation.core import detector_positions
            Hs = area_average(f[None].astype(np.float32), cfg.detector.size, scn.plan.grid.res)
            Rr = area_average(scn.plan.reference.astype(np.float32), cfg.detector.size, scn.plan.grid.res)
            P0 = detector_positions(cfg.detector, (0.0, 0.0))
            v, ins = sample_stack(Hs, scn.plan, P0); r0, _ = sample_stack(Rr, scn.plan, P0)
            r["naive_single"] = float(np.any((np.abs(v[0]) >= cfg.tolerance) & ins & (r0 >= cfg.low_dose_cut)))
        devrows.append(r)
    return rows, devrows, cert_row


def boot(vals_by, fn, B, rng):
    keys = list(vals_by)
    est = fn([vals_by[k] for k in keys])
    bs = [fn([vals_by[keys[p]] for p in rng.integers(len(keys), size=len(keys))]) for _ in range(B)]
    bs = np.array([b for b in bs if b == b])
    return [float(est), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def analyse(df, dv, cr, B=2000, seed=2026, primary_pop="relevant"):
    rng = np.random.default_rng(seed)
    out = {"n_scenarios": int(df.scenario.nunique()), "n_errors": int(len(dv)),
           "n_relevant_errors": int(dv.relevant.sum()),
           "n_error_free_controls": int((df[df.strategy == "single"].n_deviations == 0).sum()), "strategies": {}}
    pop = dv[dv.relevant == 1] if primary_pop == "relevant" else dv
    for st in STRATS:
        by = {k: g[f"det_{st}"].to_numpy() for k, g in pop.groupby("scenario")}
        sens = lambda L: float(np.concatenate(L).mean()) if len(L) else float("nan")
        s = df[df.strategy == st]
        ctrl = s[s.n_deviations == 0]
        cb = {k: np.array([v]) for k, v in zip(ctrl.scenario, ctrl.any_flag)}
        out["strategies"][st] = {
            "measurements": float(s.n_measurements.mean()),
            "extra_measurements_per_plan": float(s.n_measurements.mean() - 1),
            "extra_measurements_distribution": {int(k): int(v) for k, v in (s.n_measurements - 1).value_counts().sort_index().items()},
            "sensitivity": boot(by, sens, B, rng),
            "missed_errors": int((pop[f"det_{st}"] == 0).sum()),
            "control_false_alarm_rate": boot(cb, sens, B, rng) if len(cb) else None,
            "mean_false_flags_per_scenario": float(s.false_flags.mean()),
            "by_type": {t: float(g[f"det_{st}"].mean()) for t, g in pop.groupby("etype")}}
    comps = {}
    pairs = [("cert_alloc_1", "fixed_half"),            # PRIMARY (pre-registered)
             ("cert_alloc_2", "fixed_thirds"),          # secondary: non-inferiority at lower cost
             ("cert_alloc_1", "spacing_rule"),          # secondary: vs best simple rule
             ("certificate", "fixed_half"), ("certificate", "heuristic_geom"), ("certificate", "ai_v2"),
             ("certificate", "random"), ("certificate_two", "fixed_thirds"), ("fixed_half", "single")]
    for a, b in pairs:
        by = {k: (g[f"det_{a}"].to_numpy() - g[f"det_{b}"].to_numpy()) for k, g in pop.groupby("scenario")}
        diff = boot(by, lambda L: float(np.concatenate(L).mean()), B, rng)
        nb = int(((pop[f"det_{a}"] == 1) & (pop[f"det_{b}"] == 0)).sum())
        nc = int(((pop[f"det_{a}"] == 0) & (pop[f"det_{b}"] == 1)).sum())
        ex = binomtest(nb, nb + nc, 0.5).pvalue if nb + nc else 1.0
        ct = cluster_tests(pop, f"det_{a}", f"det_{b}", seed)
        comps[f"{a}_minus_{b}"] = {"difference": diff, "b_a_only": nb, "c_b_only": nc,
                                   "exact_mcnemar_p": float(ex), **ct}
    out["paired"] = comps
    if "pred_single" in dv:
        cal = {}
        for col, obs_col in [("pred_single", "det_single"), ("pred_certificate", "det_certificate"),
                             ("pred_fixed_half", "det_fixed_half"), ("naive_single", "det_single")]:
            p, y = dv[col].to_numpy(), dv[obs_col].to_numpy()
            bins = np.array([0, .05, .2, .5, .8, .95, 1.0001])
            tab = []
            for lo, hi in zip(bins[:-1], bins[1:]):
                m = (p >= lo) & (p < hi)
                if m.any():
                    tab.append({"bin": [float(lo), float(min(hi, 1))], "n": int(m.sum()),
                                "mean_pred": float(p[m].mean()), "observed": float(y[m].mean())})
            from sklearn.metrics import roc_auc_score
            auc = float(roc_auc_score(y, p)) if 0 < y.sum() < len(y) else float("nan")
            cal[col] = {"brier": float(np.mean((p - y) ** 2)), "auc": auc, "mean_pred": float(p.mean()),
                        "observed": float(y.mean()), "ece": float(sum(t["n"] * abs(t["mean_pred"] - t["observed"]) for t in tab) / len(p)),
                        "table": tab}
        out["calibration"] = cal
    if cr is not None and len(cr):
        out["certificate"] = {k: float(cr[k].mean()) for k in cr.columns if k.startswith(("pred_", "blind_", "n_loc", "certificate_ms"))}
        out["certificate"]["median_ms"] = float(cr.certificate_ms.median())
    return out


def run(split, shape, n, out, workers, model_path):
    os.makedirs(out, exist_ok=True)
    t = time.time()
    with mp.get_context("spawn").Pool(workers, initializer=_init, initargs=(model_path,)) as pool:
        res = pool.map(run_one, [(split, i, shape) for i in range(n)], chunksize=4)
    df = pd.DataFrame([r for a, _, _ in res for r in a])
    dv = pd.DataFrame([r for _, b, _ in res for r in b])
    cr = pd.DataFrame([c for _, _, c in res])
    df.to_csv(os.path.join(out, "scenarios.csv"), index=False)
    dv.to_csv(os.path.join(out, "errors.csv"), index=False)
    cr.to_csv(os.path.join(out, "certificates.csv"), index=False)
    summ = analyse(df, dv, cr)
    summ.update({"split": split, "shape": shape, "runtime_s": round(time.time() - t, 1)})
    with open(os.path.join(out, "summary.json"), "w") as fh:
        json.dump(summ, fh, indent=1)
    return summ


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--split"); ap.add_argument("--shape", default="physical"); ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--out"); ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--model", default=os.path.join(ROOT, "models", "risk_model.joblib"))
    ap.add_argument("--protocol", action="store_true")
    a = ap.parse_args()
    if a.protocol:
        proto = json.load(open(os.path.join(ROOT, "configs", "v3_protocol.json")))
        for name, spec in proto["sets"].items():
            s = run(spec["split"], spec["shape"], spec["n"], os.path.join(ROOT, "results", "v3", name), a.workers, a.model)
            print(name, json.dumps({k: v["sensitivity"] for k, v in s["strategies"].items()}))
    else:
        s = run(a.split, a.shape, a.n, a.out, a.workers, a.model)
        print(json.dumps({k: [round(x, 3) for x in v["sensitivity"]] for k, v in s["strategies"].items()}, indent=0))
        print(json.dumps({k: (round(v["difference"][0], 3), round(v["exact_mcnemar_p"], 4)) for k, v in s["paired"].items()}))
        if "calibration" in s: print(json.dumps({k: (round(v["brier"], 3), round(v["ece"], 3), round(v["auc"], 3), round(v["mean_pred"], 3), round(v["observed"], 3)) for k, v in s["calibration"].items()}))
        print(json.dumps({k: (round(v["measurements"], 2), {t: round(x, 3) for t, x in v["by_type"].items()}) for k, v in s["strategies"].items()}))
        print(json.dumps(s.get("certificate", {}), indent=0)); print("runtime", s["runtime_s"], "n_rel", s["n_relevant_errors"])
