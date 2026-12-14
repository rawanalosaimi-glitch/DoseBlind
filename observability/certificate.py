"""V3 core: plan-specific Blind-Spot Certificate and certificate-guided supplementary shift.

Question answered (BEFORE any measurement, from the plan + detector geometry only):
  "Which physically plausible delivery errors - per MLC leaf row, bank and jaw - would
   THIS detector-array measurement of THIS plan most likely miss, and which single
   supplementary array translation closes most of those blind spots?"

Method (no machine learning; deterministic forward modelling + Gaussian noise model):
1. Hypothesis library H: single-leaf errors (every leaf band that contains a field edge,
   both banks, delta in +-{0.5, 1, 2, 3} mm) and jaw errors (both jaws, same deltas),
   generated with the SAME edge-displacement model as :mod:`simulation.physical`.
2. Each hypothesis' dose-difference map is averaged over the detector's sensitive area
   (separable box filter) and sampled at the detector centres of a candidate measurement.
3. A detector flags hypothesis h with probability
       p_k = Phi((|dR_k| - tau) / sd_k)   for detectors inside the hypothesis footprint
   (|dR_k| >= tau/2, expected reading >= low-dose cut), with
       sd_k = sqrt((noise_rel * R_k)^2 + noise_abs^2)  (the declared detector noise model).
4. P_detect(h | measurement set) = 1 - prod_k (1 - p_k); independent noise between
   measurements gives P(base + shift) = 1 - Q_base * Q_shift with Q = prod(1 - p).
5. Minimum detectable error (MDE95) of a location = smallest |delta| in the library that is
   detected with P >= 0.95 for BOTH signs.  A *blind spot* is a location whose MDE95 is
   > 1 mm (the commonly used MLC leaf-position tolerance; tolerance chosen BEFORE testing).
6. Certificate-guided shift = argmax over the feasible candidate translations of the mean
   library detection probability of (base + candidate).  Greedy repetition gives k > 1 shifts.

The certificate uses only PlanInfo (reference dose, grid, configuration): no ground truth,
no measured data.  It is a *prediction about the measurement*, validated empirically
against the simulator in experiments/v3_run.py (calibration endpoint).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Tuple

import numpy as np
from scipy.ndimage import convolve1d
from scipy.special import ndtr

from simulation.core import PlanInfo, candidate_shifts, detector_positions
from simulation.physical import PlanGeometry, shifted, LEAF_WIDTH

LIB_DELTAS = (0.5, 1.0, 2.0, 3.0)   # mm, both signs
TARGET_P = 0.95
BLIND_SPOT_MM = 1.0                  # location is a blind spot if MDE95 > 1 mm


def box_kernel(size_mm: float, res: float) -> np.ndarray:
    """1-D weights of a box of width size_mm on a grid of pitch res (exact pixel overlap)."""
    a = max(size_mm / res, 1e-6)
    half = a / 2.0
    r = int(np.ceil(half + 0.5))
    c = np.arange(-r, r + 1, dtype=float)
    w = np.clip(np.minimum(c + 0.5, half) - np.maximum(c - 0.5, -half), 0, None)
    return w / w.sum()


def area_average(stack: np.ndarray, size_mm: float, res: float) -> np.ndarray:
    k = box_kernel(size_mm, res)
    return convolve1d(convolve1d(stack, k, axis=-1, mode="nearest"), k, axis=-2, mode="nearest")


def sample_stack(stack: np.ndarray, plan: PlanInfo, pos: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Bilinear samples of stack[..., iy, ix] at positions (N,2); returns (values, inside)."""
    g = plan.grid
    inside = (np.abs(pos[:, 0]) <= g.half_width) & (np.abs(pos[:, 1]) <= g.half_width)
    fx = (np.clip(pos[:, 0], -g.half_width, g.half_width) + g.half_width) / g.res
    fy = (np.clip(pos[:, 1], -g.half_width, g.half_width) + g.half_width) / g.res
    i0 = np.clip(np.floor(fx).astype(int), 0, g.n - 2)
    j0 = np.clip(np.floor(fy).astype(int), 0, g.n - 2)
    tx, ty = fx - i0, fy - j0
    v = ((1 - tx) * (1 - ty) * stack[..., j0, i0] + tx * (1 - ty) * stack[..., j0, i0 + 1]
         + (1 - tx) * ty * stack[..., j0 + 1, i0] + tx * ty * stack[..., j0 + 1, i0 + 1])
    return v, inside


@dataclass
class Library:
    meta: List[dict]          # one dict per hypothesis: type, loc, side, delta, y (band centre)
    H: np.ndarray             # (n_h, n, n) area-averaged dose-difference maps
    Rref: np.ndarray          # (n, n) area-averaged reference dose
    locations: List[tuple]    # unique (type, loc, side)


def build_library(plan: PlanInfo, deltas=LIB_DELTAS) -> Library:
    geo = PlanGeometry(plan.reference, plan.grid)
    det = plan.config.detector
    maps, meta = [], []
    for d in deltas:
        for sgn in (1.0, -1.0):
            dl = sgn * d
            shx = shifted(plan.reference, plan.grid, dl, "x")
            for b, (yc, cx, bm) in enumerate(geo.bands):
                for side in (-1, 1):
                    maps.append(geo.leaf_map([b], side, dl, sh=shx))
                    meta.append({"type": "leaf", "loc": b, "y": yc, "side": side, "delta": dl})
            for side in (-1, 1):
                maps.append(geo.jaw_map(side, dl))
                meta.append({"type": "jaw", "loc": -1, "y": float("nan"), "side": side, "delta": dl})
    H = area_average(np.asarray(maps, dtype=np.float32), det.size, plan.grid.res)
    Rref = area_average(plan.reference.astype(np.float32), det.size, plan.grid.res)
    locs = sorted({(m["type"], m["loc"], m["side"]) for m in meta})
    return Library(meta, H, Rref, locs)


def miss_probability(lib: Library, plan: PlanInfo, pos: np.ndarray, H: Optional[np.ndarray] = None) -> np.ndarray:
    """Q[h] = probability that NO detector at ``pos`` flags hypothesis h (noise model)."""
    cfg, det = plan.config, plan.config.detector
    H = lib.H if H is None else H
    R0, inside = sample_stack(lib.Rref, plan, pos)
    dR, _ = sample_stack(H, plan, pos)                       # (n_h, n_p)
    valid = inside & (R0 >= cfg.low_dose_cut)
    sd = np.sqrt((det.noise_rel * np.clip(R0 + dR, 0, None)) ** 2 + det.noise_abs ** 2)
    a = np.abs(dR)
    p = ndtr((a - cfg.tolerance) / sd) * (a >= cfg.tolerance / 2.0) * valid[None, :]
    return np.exp(np.log1p(-np.clip(p, 0, 1 - 1e-12)).sum(axis=1))


def predicted_detection(plan: PlanInfo, dmap: np.ndarray, shifts: List[Tuple[float, float]]) -> float:
    """Certificate-model detection probability of an ARBITRARY dose-difference map
    (used only for the calibration endpoint, where the true error map is known)."""
    det = plan.config.detector
    H = area_average(dmap[None].astype(np.float32), det.size, plan.grid.res)
    lib = Library([], H, area_average(plan.reference.astype(np.float32), det.size, plan.grid.res), [])
    q = 1.0
    for s in shifts:
        q *= float(miss_probability(lib, plan, detector_positions(det, s))[0])
    return 1.0 - q


@dataclass
class Certificate:
    lib_meta: List[dict]
    shifts: np.ndarray            # candidate translations (C,2)
    Q0: np.ndarray                # (n_h,) miss prob of the base measurement
    Qc: np.ndarray                # (C, n_h) miss prob of each candidate translation alone
    weights: np.ndarray
    chosen: List[Tuple[float, float]] = field(default_factory=list)

    def coverage(self, extra: List[int]) -> np.ndarray:
        q = self.Q0.copy()
        for c in extra:
            q = q * self.Qc[c]
        return 1.0 - q            # P_detect per hypothesis

    def expected_detection(self, extra: List[int]) -> float:
        return float(np.average(self.coverage(extra), weights=self.weights))

    def mde_table(self, extra: List[int]) -> List[dict]:
        """MDE95 per location (leaf band x bank, jaw side)."""
        P = self.coverage(extra)
        rows = {}
        for m, p in zip(self.lib_meta, P):
            key = (m["type"], m["loc"], m["side"])
            r = rows.setdefault(key, {"type": m["type"], "loc": m["loc"], "y": m["y"], "side": m["side"], "p": {}})
            r["p"][m["delta"]] = p
        out = []
        for r in rows.values():
            mde = float("inf")
            for d in sorted({abs(k) for k in r["p"]}):
                if min(r["p"].get(d, 0), r["p"].get(-d, 0)) >= TARGET_P:
                    mde = d
                    break
            out.append({"type": r["type"], "loc": r["loc"], "y": r["y"], "side": r["side"], "mde95": mde,
                        "p1mm": min(r["p"].get(1.0, 0), r["p"].get(-1.0, 0))})
        return out

    def blind_spots(self, extra: List[int]) -> int:
        return int(sum(r["mde95"] > BLIND_SPOT_MM for r in self.mde_table(extra)))

    def index_of(self, shift) -> int:
        return int(np.argmin(np.abs(self.shifts - np.asarray(shift)).sum(1)))


def compute_certificate(plan: PlanInfo, shifts: Optional[np.ndarray] = None) -> Certificate:
    det = plan.config.detector
    shifts = candidate_shifts(plan.config) if shifts is None else shifts
    lib = build_library(plan)
    Q0 = miss_probability(lib, plan, detector_positions(det, (0.0, 0.0)))
    Qc = np.stack([miss_probability(lib, plan, detector_positions(det, tuple(s))) for s in shifts])
    w = np.ones(len(lib.meta))
    return Certificate(lib.meta, shifts, Q0, Qc, w)


def greedy_shifts(cert: Certificate, k: int = 1) -> List[int]:
    chosen: List[int] = []
    for _ in range(k):
        q = cert.Q0.copy()
        for c in chosen:
            q = q * cert.Qc[c]
        gain = ((1.0 - q[None, :] * cert.Qc) * cert.weights[None, :]).sum(1)
        gain[chosen] = -np.inf
        chosen.append(int(np.argmax(gain)))
    return chosen
