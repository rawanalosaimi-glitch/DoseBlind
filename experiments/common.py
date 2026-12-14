"""Shared experiment utilities: scenario sampling and dataset splits.

Splits are by COMPLETE scenario using disjoint seed ranges, so no pixel of a
test scenario is ever seen during training, model selection or calibration.
"""
from __future__ import annotations

import json
import os
from typing import Dict

import numpy as np

from simulation.core import (FIELD_TYPES, DetectorConfig, DeviationConfig, Observation,
                             ScenarioConfig, make_scenario, measure)
from ai.features import compute_features

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPLIT_OFFSETS = {"train": 0, "val": 1_000_000, "test": 2_000_000, "stress": 3_000_000,
                 "confirm": 6_000_000, "confirm_stress": 7_000_000,
                 # V3 (physically informed errors, blind-spot certificate) - fresh, never-used ranges
                 "v3_dev": 10_000_000, "v3_confirm": 11_000_000, "v3_confirm_gauss": 12_000_000,
                 "v3_confirm_stripe": 13_000_000}

with open(os.path.join(ROOT, "configs", "experiment.json")) as fh:
    EXP = json.load(fh)


def sample_config(split: str, i: int, shape: str = "gaussian") -> ScenarioConfig:
    seed = SPLIT_OFFSETS[split] + i
    r = np.random.default_rng([seed, 42])
    d = EXP["distributions"]
    spacing = float(r.choice(d["spacing_mm"]))
    sizes = [s for s in d["detector_size_mm"] if s <= spacing / 1.4]
    det = DetectorConfig(spacing=spacing, size=float(r.choice(sizes)),
                         noise_rel=float(r.uniform(*d["noise_rel"])),
                         extent=d["array_extent_mm"])
    dev = DeviationConfig(n_min=0, n_max=d["n_deviations_max"],
                          sigma_range=tuple(d["sigma_mm"]),
                          extended_prob=d["extended_prob"],
                          extended_sigma_range=tuple(d["extended_sigma_mm"]),
                          amp_range=tuple(d["amplitude_pct"]),
                          edge_prob=d["edge_prob"], shape=shape)
    return ScenarioConfig(field_type=str(r.choice(FIELD_TYPES)),
                          field_size=float(r.uniform(*d["field_size_mm"])),
                          seed=seed, detector=det, deviations=dev,
                          tolerance=EXP["tolerance_pct"])


def missed_labels(scn, m0, idx):
    """Label = 1 where an out-of-tolerance deviation exists that the initial
    measurement did NOT detect (ground truth; used for TRAINING LABELS ONLY)."""
    from simulation.metrics import evaluate
    det = evaluate(scn, [m0])["detected_vector"]
    X, Y = scn.plan.grid.mesh()
    tau = scn.plan.config.tolerance
    y = np.zeros(len(idx), dtype=np.int8)
    for d, found in zip(scn.truth.deviations, det):
        if not found:
            y |= (np.abs(d.field(X.flat[idx], Y.flat[idx])) >= tau).astype(np.int8)
    return y


def scenario_rows(split: str, i: int, max_neg: int | None = None, shape: str = "gaussian"):
    """Features + labels for one scenario (labels use ground truth: TRAINING ONLY)."""
    cfg = sample_config(split, i, shape)
    scn = make_scenario(cfg)
    m0 = measure(scn, (0.0, 0.0))
    obs = Observation(scn.plan, [m0])
    F, idx = compute_features(obs)
    y = missed_labels(scn, m0, idx)
    if max_neg is not None:
        r = np.random.default_rng([cfg.seed, 99])
        neg = np.flatnonzero(y == 0)
        keep = np.concatenate([np.flatnonzero(y == 1),
                               r.choice(neg, size=min(max_neg, len(neg)), replace=False)])
        F, y = F[keep], y[keep]
    return F, y
