"""Per-point feature extraction from an :class:`Observation` (no ground truth).

Every feature is computable in a clinic after the initial array measurement:
the reference (planned) dose, the detector geometry, the measured residuals
and the stated noise model.  See docs/Feature_Definitions.md.
"""
from __future__ import annotations

from typing import Tuple

import numpy as np
from scipy.ndimage import laplace
from scipy.spatial import cKDTree

from simulation.core import Observation

FEATURE_NAMES = [
    "dist_nn_mm",          # distance to nearest valid detector centre
    "dist_nn_rel",         # same / spacing
    "ref_dose",            # planned dose (% of max)
    "ref_grad",            # |grad D_ref| (%/mm)
    "ref_curv",            # |laplacian D_ref| (%/mm^2)
    "res_nn",              # signed residual of nearest detector (%)
    "absres_nn",           # |residual| of nearest detector
    "z_nn",                # |residual| / expected noise sd (nearest)
    "idw_res4",            # inverse-distance-weighted residual of 4 nearest
    "absidw_res4",         # |idw_res4|
    "max_absres4",         # max |residual| among 4 nearest
    "max_z4",              # max z among 4 nearest
    "std_res4",            # sd of residuals among 4 nearest
    "mean_absres8",        # mean |residual| among 8 nearest
    "n_flags_local",       # flagged detectors within 1.5 spacing
    "spacing_mm",
    "det_size_mm",
    "noise_rel_pct",
    "size_over_spacing",
]


def compute_features(obs: Observation, mask: np.ndarray | None = None) -> Tuple[np.ndarray, np.ndarray]:
    """Return (F, idx): feature matrix for grid points ``idx`` (flat indices).

    ``mask`` selects points; default = points with reference dose >= low-dose cut.
    Uses all measurements in ``obs`` (normally only the initial one).
    """
    plan = obs.plan
    cfg = plan.config
    det = cfg.detector
    g = plan.grid
    ref = plan.reference
    if mask is None:
        mask = ref >= cfg.low_dose_cut
    idx = np.flatnonzero(mask)
    X, Y = g.mesh()
    pts = np.column_stack([X.flat[idx], Y.flat[idx]])

    pos = np.vstack([m.positions[m.valid] for m in obs.measurements])
    res = np.concatenate([m.residual[m.valid] for m in obs.measurements])
    exp_ = np.concatenate([m.expected[m.valid] for m in obs.measurements])
    sd = np.sqrt((det.noise_rel * exp_) ** 2 + det.noise_abs ** 2)
    z = np.abs(res) / sd
    flag = np.abs(res) >= cfg.tolerance

    F = np.zeros((len(idx), len(FEATURE_NAMES)), dtype=np.float32)
    gy, gx = np.gradient(ref, g.res)
    grad = np.hypot(gx, gy)
    curv = np.abs(laplace(ref)) / g.res ** 2
    s = det.spacing
    if len(pos) < 8:  # degenerate: almost no valid detectors
        F[:, 0] = s
        F[:, 1] = 1.0
    else:
        tree = cKDTree(pos)
        dist8, nn8 = tree.query(pts, k=8)
        d4, n4 = dist8[:, :4], nn8[:, :4]
        w = 1.0 / np.maximum(d4, 0.5)
        idw = (w * res[n4]).sum(1) / w.sum(1)
        F[:, 0] = dist8[:, 0]
        F[:, 1] = dist8[:, 0] / s
        F[:, 5] = res[nn8[:, 0]]
        F[:, 6] = np.abs(res[nn8[:, 0]])
        F[:, 7] = z[nn8[:, 0]]
        F[:, 8] = idw
        F[:, 9] = np.abs(idw)
        F[:, 10] = np.abs(res[n4]).max(1)
        F[:, 11] = z[n4].max(1)
        F[:, 12] = res[n4].std(1)
        F[:, 13] = np.abs(res[nn8]).mean(1)
        if flag.any():
            ft = cKDTree(pos[flag])
            F[:, 14] = np.array([len(l) for l in ft.query_ball_point(pts, 1.5 * s)])
    F[:, 2] = ref.flat[idx]
    F[:, 3] = grad.flat[idx]
    F[:, 4] = curv.flat[idx]
    F[:, 15] = s
    F[:, 16] = det.size
    F[:, 17] = det.noise_rel * 100
    F[:, 18] = det.size / s
    return F, idx
