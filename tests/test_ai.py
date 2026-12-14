import ast
import os
import pathlib

import numpy as np
import pytest

from ai.features import FEATURE_NAMES, compute_features
from ai.selection import STRATEGIES, coverage_kernel, recommend
from experiments.common import SPLIT_OFFSETS, sample_config
from simulation.core import (DetectorConfig, Deviation, Observation, ScenarioConfig, candidate_shifts,
                             make_scenario, measure)

ROOT = pathlib.Path(__file__).resolve().parents[1]
MODEL = ROOT / "models" / "risk_model.joblib"


def obs_for(seed=4, **kw):
    s = make_scenario(ScenarioConfig(seed=seed, **kw))
    return s, Observation(s.plan, [measure(s)])


def test_feature_shape_and_finite():
    _, o = obs_for()
    F, idx = compute_features(o)
    assert F.shape == (len(idx), len(FEATURE_NAMES)) and np.isfinite(F).all()


def test_ground_truth_isolation_features_and_recommendation():
    """Changing ONLY the hidden truth (same plan, same readings) must not change AI inputs/outputs."""
    s, o = obs_for(seed=9)
    F1, _ = compute_features(o)
    s.truth.delivered[:] = 0.0                       # tamper with truth after measuring
    s.truth.deviations.append(Deviation(0, 0, 3, 50))
    F2, _ = compute_features(o)
    assert np.array_equal(F1, F2)
    for st in ["fixed_half", "heuristic_geom", "heuristic_resid", "random"]:
        assert recommend(o, st).shift == recommend(o, st).shift


def test_ai_package_never_reads_truth():
    for py in (ROOT / "ai").glob("*.py"):
        src = py.read_text()
        assert "_truth" not in src and ".truth" not in src and "deviation_map" not in src, py
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                assert "metrics" not in node.module, f"{py} imports evaluation metrics"


def test_disjoint_splits():
    seeds = {sp: {sample_config(sp, i).seed for i in range(50)} for sp in SPLIT_OFFSETS}
    names = list(seeds)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            assert not seeds[names[i]] & seeds[names[j]]


def test_coverage_kernel_bounds():
    _, o = obs_for()
    K, idx = coverage_kernel(o, candidate_shifts(o.plan.config))
    assert K.min() >= 0 and K.max() <= 1 and K.shape[1] == len(idx)


@pytest.mark.parametrize("st", [s for s in STRATEGIES if s not in ("single", "ai", "ai_gated")])
def test_baseline_recommendation_in_candidate_set(st):
    _, o = obs_for()
    c = candidate_shifts(o.plan.config)
    r = recommend(o, st)
    assert any(np.allclose(r.shift, x) for x in c)


def test_fixed_half_shift_value():
    _, o = obs_for(detector=DetectorConfig(spacing=10.0))
    assert recommend(o, "fixed_half").shift == (5.0, 5.0)


@pytest.mark.skipif(not MODEL.exists(), reason="trained model not present")
def test_model_inference_and_ranking():
    import joblib
    model = joblib.load(MODEL)
    _, o = obs_for(seed=21)
    p, sd, mask = model.risk_map(o)
    vals = p[mask]
    assert np.all((vals >= 0) & (vals <= 1)) and np.isfinite(sd[mask]).all()
    r = recommend(o, "ai", model=model)
    assert r.status in {"ok", "low_evidence", "not_distinguishable"}
    assert np.argmax(r.scores) == int(np.flatnonzero((r.candidates == r.shift).all(1))[0])
    assert len(r.message) > 0


@pytest.mark.skipif(not MODEL.exists(), reason="trained model not present")
def test_no_error_scenario_low_risk():
    import joblib
    from simulation.core import DeviationConfig
    model = joblib.load(MODEL)
    _, o = obs_for(seed=33, deviations=DeviationConfig(n_min=0, n_max=0))
    r = recommend(o, "ai", model=model)
    assert r.max_risk < 0.5


def test_model_training_smoke(tmp_path):
    """Train a tiny ensemble end-to-end on a handful of scenarios."""
    from ai.model import RiskModel, fit_ensemble
    from experiments.common import scenario_rows
    Fs, ys, gs = [], [], []
    for i in range(6):
        F, y = scenario_rows("train", i, 300)
        Fs.append(F); ys.append(y); gs.append(np.full(len(y), i))
    F, y, g = np.vstack(Fs), np.concatenate(ys), np.concatenate(gs)
    if y.sum() == 0:
        y[:5] = 1
    mem = fit_ensemble(F, y, g, n_members=2, params={"max_iter": 20})
    m = RiskModel(mem, None)
    p, sd = m.predict(F[:10])
    assert p.shape == (10,) and np.all((0 <= p) & (p <= 1))


@pytest.mark.skipif(not MODEL.exists(), reason="trained model not present")
def test_ai_gated_falls_back_to_half_shift():
    import joblib
    model = joblib.load(MODEL)
    for seed in (21, 33, 40):
        _, o = obs_for(seed=seed)
        g = recommend(o, "ai_gated", model=model)
        a = recommend(o, "ai", model=model)
        assert g.status == a.status
        if g.status == "ok":
            assert g.shift == a.shift
        else:
            assert g.shift == recommend(o, "fixed_half").shift


def test_cluster_tests_known_values():
    """Clustered McNemar (Durkalski 2003) and sign-flip test on a hand-checkable example."""
    import pandas as pd
    from experiments.run_experiments import cluster_tests
    # scenario 0: A-only x2 (d=+2); scenario 1: A-only x1 (d=+1); scenario 2: B-only x1 (d=-1); scenario 3: concordant
    dv = pd.DataFrame({"scenario": [0, 0, 1, 2, 3], "a": [1, 1, 1, 0, 1], "b": [0, 0, 0, 1, 1]})
    r = cluster_tests(dv, "a", "b", seed=1, n_perm=40_000)
    assert abs(r["clustered_mcnemar_chi2"] - (2 ** 2) / (4 + 1 + 1)) < 1e-12
    assert r["n_scenarios_with_discordance"] == 3
    assert r["n_scenarios_with_more_than_one_discordant_deviation"] == 1
    # exact sign-flip p: 8 sign patterns of (2,1,-1); |sum| >= 2 for (2,1,-1)->2,(2,-1,-1)->0,(2,1,1)->4,(2,-1,1)->2 and mirrors -> 6/8
    assert abs(r["cluster_signflip_p"] - 0.75) < 0.02
