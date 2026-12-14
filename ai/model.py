"""Trainable risk model: bootstrap ensemble of gradient-boosted trees + isotonic calibration.

Predicts p(x) = P(|D_del(x) - D_ref(x)| >= tau | features available after the
initial measurement), learned from SYNTHETIC scenarios.  The ensemble spread
(sd of member probabilities) is reported as an epistemic-uncertainty proxy.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.isotonic import IsotonicRegression

from .features import FEATURE_NAMES, compute_features
from simulation.core import Observation


@dataclass
class RiskModel:
    members: List[HistGradientBoostingClassifier]
    calibrator: IsotonicRegression | None
    feature_names: List[str] = field(default_factory=lambda: list(FEATURE_NAMES))
    meta: Dict = field(default_factory=dict)

    def predict_raw(self, F: np.ndarray):
        P = np.stack([m.predict_proba(F)[:, 1] for m in self.members])
        return P.mean(0), P.std(0)

    def predict(self, F: np.ndarray):
        p, sd = self.predict_raw(F)
        if self.calibrator is not None:
            p = self.calibrator.predict(p)
        return np.clip(p, 0, 1), sd

    def risk_map(self, obs: Observation):
        """Return (p_map, sd_map, mask) on the dose grid (NaN outside mask)."""
        F, idx = compute_features(obs)
        p, sd = self.predict(F)
        n = obs.plan.grid.n
        pm = np.full(n * n, np.nan)
        sm = np.full(n * n, np.nan)
        pm[idx] = p
        sm[idx] = sd
        mask = np.zeros(n * n, bool)
        mask[idx] = True
        return pm.reshape(n, n), sm.reshape(n, n), mask.reshape(n, n)


def fit_ensemble(F: np.ndarray, y: np.ndarray, groups: np.ndarray, n_members: int = 5,
                 params: Dict | None = None, seed: int = 0) -> List[HistGradientBoostingClassifier]:
    """Bootstrap over *scenarios* (groups) so members see different scenario sets."""
    params = params or {}
    rng = np.random.default_rng(seed)
    ug = np.unique(groups)
    members = []
    for k in range(n_members):
        pick = rng.choice(ug, size=len(ug), replace=True)
        counts = np.bincount(np.searchsorted(ug, pick), minlength=len(ug))
        w = counts[np.searchsorted(ug, groups)].astype(float)
        keep = w > 0
        clf = HistGradientBoostingClassifier(random_state=seed * 100 + k, **params)
        clf.fit(F[keep], y[keep], sample_weight=w[keep])
        members.append(clf)
    return members
