"""Supplementary-measurement selection strategies (identical budget: ONE extra
whole-array translation chosen from the same feasible candidate set).

Strategies receive an :class:`Observation` only (no ground truth), except the
clearly-labelled ``oracle`` reference, which is an *upper bound that cannot be
deployed* and is evaluated for context only.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional, Tuple

import numpy as np

from simulation.core import Observation, candidate_shifts
from .features import compute_features

STRATEGIES = ["single", "random", "fixed_half", "heuristic_geom", "heuristic_resid", "ai", "ai_gated"]
LOW_EVIDENCE_P = 0.10      # max calibrated risk below this -> "low evidence"
LOW_GAIN_RATIO = 1.05      # best/half-shift objective below this -> "not distinguishable"
PRIOR_WEIGHT = 0.01        # weight of the geometric tie-breaker in the AI objective


def coverage_kernel(obs: Observation, shifts: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """K[c, i] in [0,1]: how well candidate c's detectors sample grid point i.

    K = exp(-d^2 / (2 rho^2)), d = distance to the nearest detector of the
    translated lattice, rho = 2 mm + a/2 (a = detector side).  Points beyond
    the array extent get K = 0.  Returns (K, idx) for points with
    D_ref >= low-dose cut.
    """
    plan = obs.plan
    det = plan.config.detector
    g = plan.grid
    idx = np.flatnonzero(plan.reference >= plan.config.low_dose_cut)
    X, Y = g.mesh()
    x, y = X.flat[idx], Y.flat[idx]
    s = det.spacing
    kmax = int(np.floor(det.extent / 2 / s + 1e-9))
    rho = 2.0 + det.size / 2
    K = np.empty((len(shifts), len(idx)), dtype=np.float32)
    for c, (tx, ty) in enumerate(shifts):
        ux = np.mod(x - tx, s); dx = np.minimum(ux, s - ux)
        uy = np.mod(y - ty, s); dy = np.minimum(uy, s - uy)
        k = np.exp(-(dx ** 2 + dy ** 2) / (2 * rho ** 2))
        inside = (np.abs(x - tx) <= kmax * s + s / 2) & (np.abs(y - ty) <= kmax * s + s / 2)
        K[c] = k * inside
    return K, idx


def heuristic_risk(obs: Observation, use_residuals: bool) -> np.ndarray:
    """Hand-crafted (non-learned) risk on points with D_ref >= cut."""
    F, _ = compute_features(obs)
    d_rel, grad = F[:, 1], F[:, 3]
    g_ref = np.median(grad[grad > 0]) if np.any(grad > 0) else 1.0
    h = d_rel * (1.0 + grad / g_ref)
    if use_residuals:
        h = h * (1.0 + F[:, 9] / obs.plan.config.tolerance)
    return h


def half_shift(obs: Observation, shifts: np.ndarray) -> np.ndarray:
    s = obs.plan.config.detector.spacing
    target = np.array([s / 2, s / 2])
    return shifts[np.argmin(np.abs(shifts - target).sum(1))]


@dataclass
class Recommendation:
    strategy: str
    shift: Optional[Tuple[float, float]]
    scores: Optional[np.ndarray] = None
    candidates: Optional[np.ndarray] = None
    status: str = "ok"            # ok | low_evidence | not_distinguishable
    message: str = ""
    max_risk: float = float("nan")
    expected_hits: float = float("nan")


def recommend(obs: Observation, strategy: str, model=None,
              rng: Optional[np.random.Generator] = None,
              risk_override: Optional[np.ndarray] = None) -> Recommendation:
    """Choose ONE supplementary translation for ``strategy``.

    ``risk_override`` (per-point weights on the D_ref>=cut points) is used only
    by the evaluation-only oracle.
    """
    cfg = obs.plan.config
    shifts = candidate_shifts(cfg)
    if strategy == "single":
        return Recommendation("single", None)
    if strategy == "ai_gated":
        # Conservative policy: follow the AI only when its status is "ok";
        # otherwise fall back to the standard half-spacing shift.
        rec = recommend(obs, "ai", model=model)
        rec.strategy = "ai_gated"
        if rec.status != "ok":
            rec.shift = tuple(map(float, half_shift(obs, shifts)))
            rec.message += " Gated policy: the standard half-spacing shift is used instead."
        return rec
    if strategy == "random":
        rng = rng or np.random.default_rng(cfg.seed + 12345)
        return Recommendation("random", tuple(shifts[rng.integers(len(shifts))]), candidates=shifts)
    if strategy == "fixed_half":
        return Recommendation("fixed_half", tuple(half_shift(obs, shifts)), candidates=shifts)

    K, _ = coverage_kernel(obs, shifts)
    if strategy == "heuristic_geom":
        w = heuristic_risk(obs, use_residuals=False)
    elif strategy == "heuristic_resid":
        w = heuristic_risk(obs, use_residuals=True)
    elif strategy == "ai":
        if model is None:
            raise ValueError("AI strategy needs a trained model")
        F, _ = compute_features(obs)
        p, _ = model.predict(F)
        # small geometric prior (distance to nearest detector / spacing) acts only as a
        # tie-breaker when the learned missed-deviation risk is ~0 everywhere
        w = p + PRIOR_WEIGHT * F[:, 1]
    elif strategy == "oracle":
        w = risk_override
    else:
        raise ValueError(strategy)
    scores = K @ w.astype(np.float32)
    best = int(np.argmax(scores))
    rec = Recommendation(strategy, tuple(map(float, shifts[best])), scores, shifts)
    if strategy == "ai":
        rec.max_risk = float(np.max(p)) if len(p) else 0.0
        rec.expected_hits = float(scores[best])
        hs = half_shift(obs, shifts)
        hs_i = int(np.flatnonzero((shifts == hs).all(1))[0])
        ratio = scores[best] / max(scores[hs_i], 1e-9)
        if rec.max_risk < LOW_EVIDENCE_P:
            rec.status = "low_evidence"
            rec.message = ("Predicted missed-deviation risk is low everywhere (max p = %.2f). There is no "
                           "region-specific evidence: the choice is driven by the geometric tie-breaker and a "
                           "standard half-spacing shift is an equally reasonable option." % rec.max_risk)
        elif ratio < LOW_GAIN_RATIO:
            rec.status = "not_distinguishable"
            rec.message = ("The best candidate is not clearly better than the standard half-spacing shift "
                           "(objective ratio %.2f). Treat as inconclusive." % ratio)
        else:
            rec.message = ("Risk-weighted coverage of the recommended translation is %.2fx that of the "
                           "half-spacing shift." % ratio)
    return rec
