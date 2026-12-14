import inspect

import numpy as np
import pytest

from simulation.core import (FIELD_TYPES, DetectorConfig, DeviationConfig, Grid, Observation, ScenarioConfig,
                             candidate_shifts, detector_positions, detector_response, make_scenario, measure)
from simulation.metrics import evaluate


def cfg(**kw):
    d = dict(field_type="rectangular", seed=3)
    d.update(kw)
    return ScenarioConfig(**d)


@pytest.mark.parametrize("ft", FIELD_TYPES)
def test_reference_dose_normalised_and_finite(ft):
    s = make_scenario(cfg(field_type=ft))
    ref = s.plan.reference
    assert ref.shape == (Grid().n, Grid().n)
    assert np.isfinite(ref).all() and ref.min() >= 0
    assert ref.max() == pytest.approx(100.0)


def test_reproducibility_same_seed():
    a, b = make_scenario(cfg(seed=11)), make_scenario(cfg(seed=11))
    assert np.array_equal(a.plan.reference, b.plan.reference)
    assert np.array_equal(a.truth.delivered, b.truth.delivered)
    assert np.array_equal(measure(a).measured, measure(b).measured)


def test_different_seed_differs():
    a, b = make_scenario(cfg(seed=1)), make_scenario(cfg(seed=2))
    assert not np.array_equal(a.truth.delivered, b.truth.delivered)


def test_grid_coordinates():
    g = Grid()
    c = g.coords
    assert c[0] == -60 and c[-1] == 60 and len(c) == 121
    X, Y = g.mesh()
    assert X[0, 5] == c[5] and Y[5, 0] == c[5]


def test_detector_averaging_uniform_and_linear():
    g = Grid()
    X, Y = g.mesh()
    pos = np.array([[0.0, 0.0], [10.3, -7.7]])
    assert np.allclose(detector_response(np.full((g.n, g.n), 50.0), g, pos, 5.0), 50.0)
    lin = 2.0 * X + 1.0  # area-average of a linear field equals its centre value
    assert np.allclose(detector_response(lin, g, pos, 5.0), 2 * pos[:, 0] + 1, atol=1e-6)


def test_detector_averaging_smooths_peak():
    g = Grid()
    X, Y = g.mesh()
    peak = 100 * np.exp(-(X ** 2 + Y ** 2) / (2 * 1.5 ** 2))
    small = detector_response(peak, g, np.array([[0.0, 0.0]]), 0.8)[0]
    big = detector_response(peak, g, np.array([[0.0, 0.0]]), 5.0)[0]
    assert big < small < 100.5  # larger detector -> stronger volume (area) averaging


def test_array_translation_is_rigid():
    det = DetectorConfig(spacing=7.0)
    p0, p1 = detector_positions(det), detector_positions(det, (2.0, 3.0))
    assert p0.shape == p1.shape
    assert np.allclose(p1 - p0, [2.0, 3.0])
    assert np.allclose(np.diff(np.unique(p0[:, 0])), 7.0)


def test_noise_statistics():
    s = make_scenario(cfg(detector=DetectorConfig(noise_rel=0.01, noise_abs=0.0), deviations=DeviationConfig(n_min=0, n_max=0)))
    m = measure(s)
    r = m.residual[m.expected > 90] / m.expected[m.expected > 90]
    assert 0.005 < r.std() < 0.02
    s0 = make_scenario(cfg(detector=DetectorConfig(noise_rel=0.0, noise_abs=0.0), deviations=DeviationConfig(n_min=0, n_max=0)))
    assert np.allclose(measure(s0).residual, 0.0, atol=1e-9)


def test_no_error_noise_free_has_no_flags():
    s = make_scenario(cfg(detector=DetectorConfig(noise_rel=0.0, noise_abs=0.0), deviations=DeviationConfig(n_min=0, n_max=0)))
    ev = evaluate(s, [measure(s)])
    assert ev["n_deviations"] == 0 and ev["false_flags"] == 0 and ev["any_flag"] == 0


def test_large_deviation_on_detector_is_detected():
    s = make_scenario(cfg(detector=DetectorConfig(noise_rel=0.0, noise_abs=0.0),
                          deviations=DeviationConfig(n_min=1, n_max=1, sigma_range=(8, 8.0001), extended_prob=0,
                                                     amp_range=(10, 10.0001))))
    assert evaluate(s, [measure(s)])["n_detected"] == 1


@pytest.mark.parametrize("bad", [dict(spacing=1.0), dict(spacing=30.0), dict(size=12.0), dict(noise_rel=0.5),
                                 dict(spacing=5.0, size=6.0)])
def test_input_validation(bad):
    with pytest.raises(ValueError):
        make_scenario(cfg(detector=DetectorConfig(**bad)))


def test_invalid_field_type():
    with pytest.raises(ValueError):
        make_scenario(cfg(field_type="banana"))


@pytest.mark.parametrize("sp,sz,noise", [(2.0, 0.1, 0.0), (20.0, 10.0, 0.1), (5.0, 5.0, 0.0)])
def test_extreme_parameters_run(sp, sz, noise):
    s = make_scenario(cfg(detector=DetectorConfig(spacing=sp, size=sz, noise_rel=noise)))
    m = measure(s, (sp / 2, sp / 2))
    assert np.isfinite(m.measured).all()
    evaluate(s, [m])


def test_candidate_shifts_feasible():
    c = candidate_shifts(cfg(detector=DetectorConfig(spacing=7.0)))
    assert len(c) == 7 * 7 - 1
    assert c.min() >= 0 and c.max() < 7.0
    assert not ((c[:, 0] == 0) & (c[:, 1] == 0)).any()
    c2 = candidate_shifts(cfg(detector=DetectorConfig(spacing=10.0), max_shift=3.0))
    assert c2.max() < 3.0


def test_measurement_noise_identical_for_identical_shift():
    s = make_scenario(cfg(seed=5))
    assert np.array_equal(measure(s, (3.0, 2.0)).measured, measure(s, (3.0, 2.0)).measured)


def test_observation_has_no_truth_fields():
    fields = set(Observation.__dataclass_fields__)
    assert fields == {"plan", "measurements"}
    from simulation.core import PlanInfo
    assert set(PlanInfo.__dataclass_fields__) == {"grid", "reference", "config"}
