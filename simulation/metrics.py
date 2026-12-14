"""Evaluation metrics (uses ground truth - NEVER imported by ai/ inference code).

Definitions (see docs/Mathematical_Model.md, section 6):

* Out-of-tolerance region  T = { x : |D_del(x) - D_ref(x)| >= tau }.
* Footprint of deviation j  F_j = { x : |d_j(x)| >= tau/2 }.
* A detector *flag* is raised when |M_k - E_k| >= tau and E_k >= low-dose cut.
* A flag is a *true flag* if its centre lies within (a/2 + 1 mm) of any
  footprint F_j with the same sign as the residual; otherwise it is a
  *false flag*.
* Deviation j is *detected* if at least one true flag is attributed to it.
"""
from __future__ import annotations

from typing import Dict, List

import numpy as np
from scipy.ndimage import distance_transform_edt

from .core import Measurement, Scenario


def _footprints(scn: Scenario):
    g = scn.plan.grid
    X, Y = g.mesh()
    tau = scn.plan.config.tolerance
    out = []
    for d in scn.truth.deviations:
        f = d.field(X, Y)
        if d.kind == "map":  # V3 physical errors may contain hot AND cold parts
            parts = []
            for sg in (1.0, -1.0):
                mk = sg * f >= tau / 2.0
                if mk.any():
                    parts.append((sg, distance_transform_edt(~mk) * g.res))
            out.append(parts)
            continue
        mask = np.abs(f) >= tau / 2.0
        if not mask.any():  # degenerate: keep the peak pixel
            mask = np.zeros_like(mask)
            iy = int(np.clip(round((d.y + g.half_width) / g.res), 0, g.n - 1))
            ix = int(np.clip(round((d.x + g.half_width) / g.res), 0, g.n - 1))
            mask[iy, ix] = True
        dist = distance_transform_edt(~mask) * g.res  # mm to footprint
        out.append([(np.sign(d.amplitude), dist)])
    return out


def _lookup(dist: np.ndarray, scn: Scenario, pos: np.ndarray) -> np.ndarray:
    g = scn.plan.grid
    ix = np.clip(np.rint((pos[:, 0] + g.half_width) / g.res).astype(int), 0, g.n - 1)
    iy = np.clip(np.rint((pos[:, 1] + g.half_width) / g.res).astype(int), 0, g.n - 1)
    return dist[iy, ix]


def evaluate(scn: Scenario, measurements: List[Measurement]) -> Dict[str, float]:
    cfg = scn.plan.config
    tau = cfg.tolerance
    radius = cfg.detector.size / 2.0 + 1.0
    fps = _footprints(scn)
    n_dev = len(fps)
    detected = np.zeros(n_dev, dtype=bool)
    true_flags = false_flags = 0
    for m in measurements:
        fl = m.flags(tau)
        if not fl.any():
            continue
        pos = m.positions[fl]
        sgn = np.sign(m.residual[fl])
        attributed = np.zeros(len(pos), dtype=bool)
        for j, parts in enumerate(fps):
            for sj, dist in parts:
                hit = (_lookup(dist, scn, pos) <= radius) & (sgn == sj)
                if hit.any():
                    detected[j] = True
                attributed |= hit
        true_flags += int(attributed.sum())
        false_flags += int((~attributed).sum())
    # sampled fraction of the out-of-tolerance area
    g = scn.plan.grid
    oot = np.abs(scn.truth.deviation_map) >= tau
    if oot.any():
        allpos = np.vstack([m.positions for m in measurements])
        X, Y = g.mesh()
        from scipy.spatial import cKDTree
        dmin, _ = cKDTree(allpos).query(np.column_stack([X[oot], Y[oot]]))
        sampled = float(np.mean(dmin <= radius))
    else:
        sampled = np.nan
    return {
        "n_deviations": n_dev,
        "n_detected": int(detected.sum()),
        "true_flags": true_flags,
        "false_flags": false_flags,
        "any_flag": int(true_flags + false_flags > 0),
        "oot_area_mm2": float(oot.sum() * g.res ** 2),
        "oot_sampled_fraction": sampled,
        "detected_vector": detected.tolist(),
    }
