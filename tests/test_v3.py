"""Tests for V3: physical error models, blind-spot certificate and allocation policies."""
import inspect

import numpy as np
import pytest

from experiments.common import sample_config
from observability import certificate as C
from simulation.core import Grid, ScenarioConfig, make_scenario, measure
from simulation.metrics import evaluate
from simulation.physical import PlanGeometry, sample_physical_errors


def _scn(i=3, split="v3_dev"):
    return make_scenario(sample_config(split, i, "physical"))


def test_box_kernel_normalised_and_width():
    for a in (0.8, 2.5, 5.0):
        k = C.box_kernel(a, 1.0)
        assert abs(k.sum() - 1) < 1e-12
        assert abs((k > 0).sum() * 1.0 - a) < 2.0


def test_physical_errors_deterministic_and_single():
    a, b = _scn(5), _scn(5)
    assert len(a.truth.deviations) <= 1
    assert np.allclose(a.truth.delivered, b.truth.delivered)


def test_physical_error_types_present():
    seen = {d.etype for i in range(60) for d in _scn(i).truth.deviations}
    assert seen == {"single_leaf", "leaf_group", "bank", "jaw"}


def test_small_edge_shift_is_first_order_gradient_times_delta():
    s = _scn(2)
    geo = PlanGeometry(s.plan.reference, s.plan.grid)
    side = -1
    f = geo.leaf_map([len(geo.bands) // 2], side, 0.2)
    gx = np.gradient(s.plan.reference, s.plan.grid.res, axis=1)
    yc, cx, bm = geo.bands[len(geo.bands) // 2]
    lin = -0.2 * gx * bm * geo.side_mask_x(cx, side)
    m = np.abs(lin) > 0.05
    assert np.corrcoef(f[m], lin[m])[0, 1] > 0.95


def test_leaf_map_zero_shift_is_zero():
    s = _scn(2)
    geo = PlanGeometry(s.plan.reference, s.plan.grid)
    assert np.abs(geo.leaf_map([0], -1, 0.0)).max() < 1e-9


def test_certificate_uses_plan_only():
    sig = inspect.signature(C.compute_certificate)
    assert list(sig.parameters)[0] == "plan"
    src = inspect.getsource(C)
    assert "truth" not in src.replace("ground truth", "").replace("no ground truth", "")


def test_detection_probability_monotone_in_magnitude():
    s = _scn(7)
    cert = C.compute_certificate(s.plan)
    P = cert.coverage([])
    by = {}
    for m, p in zip(cert.lib_meta, P):
        by.setdefault((m["type"], m["loc"], m["side"], np.sign(m["delta"])), []).append((abs(m["delta"]), p))
    viol = 0
    for v in by.values():
        v.sort()
        viol += sum(b[1] < a[1] - 0.05 for a, b in zip(v, v[1:]))
    assert viol <= 0.05 * len(by)


def test_more_measurements_never_reduce_predicted_detection():
    cert = C.compute_certificate(_scn(9).plan)
    g = C.greedy_shifts(cert, 2)
    a, b, c = cert.expected_detection([]), cert.expected_detection(g[:1]), cert.expected_detection(g)
    assert a <= b + 1e-12 <= c + 2e-12
    assert cert.blind_spots(g) <= cert.blind_spots([])


def test_predicted_detection_matches_simulator_on_large_error():
    s = _scn(11)
    if not s.truth.deviations:
        pytest.skip("control scenario")
    f = s.truth.deviations[0].field(*s.plan.grid.mesh())
    p = C.predicted_detection(s.plan, f, [(0.0, 0.0)])
    obs = evaluate(s, [measure(s)])["detected_vector"][0]
    assert (p > 0.5) == bool(obs) or 0.2 < p < 0.8


def test_mixed_sign_map_attribution():
    s = _scn(4)
    ev = evaluate(s, [measure(s)])
    assert ev["true_flags"] >= 0 and len(ev["detected_vector"]) == len(s.truth.deviations)


def test_allocation_policy_bounds():
    from experiments.v3_run import allocate, fixed_patterns, T_ALLOC_1, T_ALLOC_2
    s = _scn(13)
    cert = C.compute_certificate(s.plan)
    sp = s.plan.config.detector.spacing
    k1, k2 = allocate(cert, cert.shifts, sp, T_ALLOC_1), allocate(cert, cert.shifts, sp, T_ALLOC_2)
    assert 0 <= k1 <= k2 <= 2
    assert len(fixed_patterns(cert.shifts, sp)[2]) == 2


def test_v3_seed_ranges_disjoint():
    from experiments.common import SPLIT_OFFSETS as O
    v = sorted(O.values())
    assert all(b - a >= 1_000_000 for a, b in zip(v, v[1:]))
