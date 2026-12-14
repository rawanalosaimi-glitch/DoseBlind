"""DoseBlind AI - simplified 2D planar-dose QA simulation engine.

Coordinate system
-----------------
* Planar measurement plane perpendicular to the beam axis (e.g. a phantom plane).
* x (crossplane) and y (inplane) in millimetres, origin at the field centre
  (isocentre projection).  Dose grids are indexed ``D[iy, ix]`` with
  ``x = X_MIN + ix * res`` and ``y = Y_MIN + iy * res``.
* Dose unit: percent of the prescription-normalised reference maximum
  ("% of D_ref,max").  All synthetic reference maps are normalised so that
  their maximum is 100 %.  These are SYNTHETIC test patterns, not treatment
  plans.

Information isolation
---------------------
:class:`Scenario` splits into
* ``scenario.plan`` (:class:`PlanInfo`)  - information a physicist has
  BEFORE measuring (reference dose, grid, configuration), and
* ``scenario._truth`` (:class:`GroundTruth`) - the simulated delivered dose and
  the list of injected deviations.  Only :func:`measure` (the simulated
  physical detector) and the evaluation code in :mod:`simulation.metrics`
  may read it.  The AI model and every selection strategy receive an
  :class:`Observation`, which contains no ground truth.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import List, Optional, Tuple

import numpy as np
from scipy.special import erf

# ----------------------------------------------------------------------------
# Grid
# ----------------------------------------------------------------------------
X_MIN, X_MAX = -60.0, 60.0  # mm


@dataclass(frozen=True)
class Grid:
    res: float = 1.0          # mm per pixel
    half_width: float = 60.0  # mm

    @property
    def n(self) -> int:
        return int(round(2 * self.half_width / self.res)) + 1

    @property
    def coords(self) -> np.ndarray:
        return -self.half_width + self.res * np.arange(self.n)

    def mesh(self) -> Tuple[np.ndarray, np.ndarray]:
        c = self.coords
        return np.meshgrid(c, c)  # X[iy, ix], Y[iy, ix]


# ----------------------------------------------------------------------------
# Configuration
# ----------------------------------------------------------------------------
FIELD_TYPES = ["rectangular", "circular", "wedged", "multi_region", "high_gradient"]


@dataclass
class DetectorConfig:
    """Illustrative detector-array settings (not a model of a specific product)."""
    spacing: float = 7.0            # centre-to-centre pitch (mm)
    size: float = 0.8               # side of square sensitive area (mm)
    extent: float = 100.0           # array side length (mm)
    noise_rel: float = 0.01         # 1 sd relative reading noise (fraction)
    noise_abs: float = 0.1          # 1 sd absolute noise (% of D_ref,max)

    def validate(self) -> None:
        if not (2.0 <= self.spacing <= 20.0):
            raise ValueError("spacing must be within 2-20 mm")
        if not (0.1 <= self.size <= min(10.0, self.spacing)):
            raise ValueError("detector size must be 0.1-10 mm and not exceed spacing")
        if not (0.0 <= self.noise_rel <= 0.1):
            raise ValueError("relative noise must be within 0-10 %")
        if not (20.0 <= self.extent <= 120.0):
            raise ValueError("array extent must be within 20-120 mm")


@dataclass
class DeviationConfig:
    n_min: int = 0
    n_max: int = 3
    sigma_range: Tuple[float, float] = (1.5, 6.0)      # mm (localised)
    extended_prob: float = 0.15                         # chance of an extended deviation
    extended_sigma_range: Tuple[float, float] = (6.0, 14.0)
    amp_range: Tuple[float, float] = (4.0, 12.0)        # % of D_ref,max (absolute value)
    hot_prob: float = 0.5
    edge_prob: float = 0.3                              # place near field edge
    shape: str = "gaussian"                             # 'gaussian' | 'stripe' (stress test)


@dataclass
class ScenarioConfig:
    field_type: str = "rectangular"
    field_size: float = 60.0     # nominal field side / diameter (mm)
    penumbra_sigma: float = 3.0  # mm (erf edge, ~ 80-20 % width of 1.68*sigma*... see docs)
    seed: int = 0
    detector: DetectorConfig = field(default_factory=DetectorConfig)
    deviations: DeviationConfig = field(default_factory=DeviationConfig)
    tolerance: float = 3.0       # dose-difference action threshold (% of D_ref,max)
    low_dose_cut: float = 10.0   # ignore detectors whose expected reading < 10 %
    max_shift: Optional[float] = None  # permitted |translation| per axis (mm); None -> spacing
    shift_step: float = 1.0      # candidate translation step (mm)


# ----------------------------------------------------------------------------
# Reference dose models
# ----------------------------------------------------------------------------
def _edge(u: np.ndarray, sigma: float) -> np.ndarray:
    """Error-function penumbra: 1 inside (u<0), 0 outside, 50 % at u=0."""
    return 0.5 * (1.0 - erf(u / (np.sqrt(2.0) * sigma)))


def _rect(X, Y, cx, cy, wx, wy, sig):
    return (_edge(np.abs(X - cx) - wx / 2, sig) * _edge(np.abs(Y - cy) - wy / 2, sig))


def reference_dose(cfg: ScenarioConfig, grid: Grid, rng: np.random.Generator) -> np.ndarray:
    """Synthetic reference dose map (max normalised to 100 %).

    The field types are simple analytic test patterns: an erf penumbra
    convolved edge, a low-dose scatter tail and optional modulation.
    """
    X, Y = grid.mesh()
    F, s = cfg.field_size, cfg.penumbra_sigma
    jit = lambda a: rng.uniform(-a, a)
    ft = cfg.field_type
    if ft == "rectangular":
        wx, wy = F * rng.uniform(0.8, 1.1), F * rng.uniform(0.7, 1.1)
        D = _rect(X, Y, jit(3), jit(3), wx, wy, s)
        D *= 1.0 + 0.03 * (np.hypot(X, Y) / F)  # mild horn effect
    elif ft == "circular":
        r = F / 2 * rng.uniform(0.7, 1.05)
        D = _edge(np.hypot(X - jit(3), Y - jit(3)) - r, s)
    elif ft == "wedged":
        wx, wy = F * rng.uniform(0.8, 1.1), F * rng.uniform(0.8, 1.1)
        ang = rng.uniform(0, 2 * np.pi)
        slope = rng.uniform(0.006, 0.012)  # fraction per mm
        g = 1.0 + slope * (np.cos(ang) * X + np.sin(ang) * Y)
        D = _rect(X, Y, jit(3), jit(3), wx, wy, s) * np.clip(g, 0.3, None)
    elif ft == "multi_region":
        # Sum of 3-4 overlapping segments (simplified step-and-shoot pattern)
        D = np.zeros_like(X)
        for _ in range(rng.integers(3, 5)):
            D += rng.uniform(0.4, 1.0) * _rect(X, Y, jit(F / 3), jit(F / 3),
                                               rng.uniform(0.3, 0.8) * F,
                                               rng.uniform(0.3, 0.8) * F, s)
    elif ft == "high_gradient":
        # Concave (C/horseshoe-like) target: high dose surrounding a spared region
        outer = _rect(X, Y, 0, 0, F, F, s * 0.7)
        cx, cy = jit(5), jit(5)
        spare = _edge(np.hypot(X - cx, Y - cy) - F * rng.uniform(0.15, 0.25), s * 0.7)
        D = outer * (1.0 - 0.75 * spare)
    else:
        raise ValueError(f"unknown field type {ft!r}")
    # low-dose scatter tail (illustrative)
    D = D + 0.03 * np.exp(-np.hypot(X, Y) / 40.0)
    D = 100.0 * D / D.max()
    return D


# ----------------------------------------------------------------------------
# Deviations (ground truth)
# ----------------------------------------------------------------------------
@dataclass
class Deviation:
    x: float
    y: float
    sigma: float          # Gaussian sigma (mm); for stripes: half-width (mm)
    amplitude: float      # signed, % of D_ref,max
    kind: str = "gaussian"
    length: float = 0.0   # stripe length (mm)
    angle: float = 0.0    # stripe orientation (rad)
    dmap: Optional[np.ndarray] = field(default=None, repr=False)  # kind == "map": full dose-difference map
    etype: str = ""       # physical error type (kind == "map")
    delta: float = 0.0    # physical error magnitude (mm)

    def field(self, X: np.ndarray, Y: np.ndarray) -> np.ndarray:
        if self.kind == "gaussian":
            return self.amplitude * np.exp(-((X - self.x) ** 2 + (Y - self.y) ** 2) / (2 * self.sigma ** 2))
        if self.kind == "stripe":  # elongated MLC-leaf-like band (stress test only)
            c, s = np.cos(self.angle), np.sin(self.angle)
            u = c * (X - self.x) + s * (Y - self.y)
            v = -s * (X - self.x) + c * (Y - self.y)
            return self.amplitude * _edge(np.abs(v) - self.sigma, 0.7) * _edge(np.abs(u) - self.length / 2, 1.0)
        if self.kind == "map":  # physically informed error (V3): precomputed on the scenario grid
            return self.dmap
        raise ValueError(self.kind)


def sample_deviations(ref: np.ndarray, grid: Grid, cfg: ScenarioConfig,
                      rng: np.random.Generator, n: Optional[int] = None) -> List[Deviation]:
    dc = cfg.deviations
    if n is None:
        n = int(rng.integers(dc.n_min, dc.n_max + 1))
    X, Y = grid.mesh()
    inside = ref >= 30.0
    gy, gx = np.gradient(ref, grid.res)
    gmag = np.hypot(gx, gy)
    edge = inside & (gmag > np.percentile(gmag[inside], 75))
    devs: List[Deviation] = []
    for _ in range(n):
        pool = edge if (rng.random() < dc.edge_prob and edge.any()) else inside
        idx = np.flatnonzero(pool)
        k = idx[rng.integers(len(idx))]
        x0 = X.flat[k] + rng.uniform(-0.5, 0.5) * grid.res
        y0 = Y.flat[k] + rng.uniform(-0.5, 0.5) * grid.res
        amp = rng.uniform(*dc.amp_range) * (1 if rng.random() < dc.hot_prob else -1)
        if dc.shape == "stripe":
            devs.append(Deviation(x0, y0, sigma=rng.uniform(1.0, 2.0), amplitude=amp,
                                  kind="stripe", length=rng.uniform(15, 35),
                                  angle=float(rng.choice([0.0, np.pi / 2]))))
        else:
            rngs = dc.extended_sigma_range if rng.random() < dc.extended_prob else dc.sigma_range
            devs.append(Deviation(x0, y0, sigma=rng.uniform(*rngs), amplitude=amp))
    return devs


# ----------------------------------------------------------------------------
# Detector array
# ----------------------------------------------------------------------------
def detector_positions(det: DetectorConfig, shift: Tuple[float, float] = (0.0, 0.0)) -> np.ndarray:
    """Centres (N,2) in mm of a square-lattice array translated by ``shift``.

    The un-shifted array has a detector at the origin.  The whole rigid array
    is translated (individual detectors never move independently).
    """
    k = int(np.floor(det.extent / 2 / det.spacing + 1e-9))
    base = det.spacing * np.arange(-k, k + 1)
    xx, yy = np.meshgrid(base + shift[0], base + shift[1])
    return np.column_stack([xx.ravel(), yy.ravel()])


def _bilinear(D: np.ndarray, grid: Grid, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    fx = (np.clip(x, -grid.half_width, grid.half_width) + grid.half_width) / grid.res
    fy = (np.clip(y, -grid.half_width, grid.half_width) + grid.half_width) / grid.res
    i0 = np.clip(np.floor(fx).astype(int), 0, grid.n - 2)
    j0 = np.clip(np.floor(fy).astype(int), 0, grid.n - 2)
    tx, ty = fx - i0, fy - j0
    return ((1 - tx) * (1 - ty) * D[j0, i0] + tx * (1 - ty) * D[j0, i0 + 1]
            + (1 - tx) * ty * D[j0 + 1, i0] + tx * ty * D[j0 + 1, i0 + 1])


def detector_response(D: np.ndarray, grid: Grid, pos: np.ndarray, size: float) -> np.ndarray:
    """Area-averaged dose over each square sensitive area (no noise).

    Uses an n x n sub-sampling (n = ceil(size/0.25 mm), >=1) with bilinear
    interpolation, so arbitrary sub-pixel translations are handled exactly
    up to interpolation error.
    """
    n = max(1, int(np.ceil(size / 0.25)))
    offs = (np.arange(n) + 0.5) / n * size - size / 2 if n > 1 else np.array([0.0])
    ox, oy = np.meshgrid(offs, offs)
    xs = pos[:, 0:1] + ox.ravel()[None, :]
    ys = pos[:, 1:2] + oy.ravel()[None, :]
    return _bilinear(D, grid, xs.ravel(), ys.ravel()).reshape(len(pos), -1).mean(axis=1)


# ----------------------------------------------------------------------------
# Scenario containers
# ----------------------------------------------------------------------------
@dataclass
class PlanInfo:
    """Everything known before measurement (no ground truth)."""
    grid: Grid
    reference: np.ndarray
    config: ScenarioConfig


@dataclass
class GroundTruth:
    delivered: np.ndarray
    deviations: List[Deviation]
    deviation_map: np.ndarray


@dataclass
class Measurement:
    shift: Tuple[float, float]
    positions: np.ndarray     # (N,2) mm
    expected: np.ndarray      # reference-based expected reading (%)
    measured: np.ndarray      # noisy reading (%)
    valid: np.ndarray         # expected >= low-dose cut

    @property
    def residual(self) -> np.ndarray:
        return self.measured - self.expected

    def flags(self, tol: float) -> np.ndarray:
        return self.valid & (np.abs(self.residual) >= tol)


@dataclass
class Observation:
    """What the AI / selection strategies are allowed to see."""
    plan: PlanInfo
    measurements: List[Measurement]


class Scenario:
    def __init__(self, plan: PlanInfo, truth: GroundTruth, rng: np.random.Generator):
        self.plan = plan
        self._truth = truth

    @property
    def truth(self) -> GroundTruth:  # explicit accessor for evaluation/visualisation only
        return self._truth


def make_scenario(cfg: ScenarioConfig, grid: Grid = Grid(), n_dev: Optional[int] = None) -> Scenario:
    cfg.detector.validate()
    if cfg.field_type not in FIELD_TYPES:
        raise ValueError(f"field_type must be one of {FIELD_TYPES}")
    rng = np.random.default_rng(cfg.seed)
    ref = reference_dose(cfg, grid, rng)
    if cfg.deviations.shape == "physical":
        from .physical import sample_physical_errors
        devs = sample_physical_errors(ref, grid, cfg, rng)
    else:
        devs = sample_deviations(ref, grid, cfg, rng, n_dev)
    X, Y = grid.mesh()
    dmap = np.zeros_like(ref)
    for d in devs:
        dmap += d.field(X, Y)
    delivered = np.clip(ref + dmap, 0.0, None)
    plan = PlanInfo(grid, ref, cfg)
    truth = GroundTruth(delivered, devs, delivered - ref)
    return Scenario(plan, truth, None)


def measure(scn: Scenario, shift: Tuple[float, float] = (0.0, 0.0), repeat: int = 0) -> Measurement:
    """Simulated physical measurement: the ONLY function that reads the delivered dose."""
    det = scn.plan.config.detector
    pos = detector_positions(det, shift)
    g = scn.plan.grid
    true_read = detector_response(scn.truth.delivered, g, pos, det.size)
    expected = detector_response(scn.plan.reference, g, pos, det.size)
    sd = np.sqrt((det.noise_rel * true_read) ** 2 + det.noise_abs ** 2)
    # noise stream depends only on (scenario seed, shift, repeat) so that every
    # strategy choosing the same translation sees identical noise
    key = [int(scn.plan.config.seed), int(round(shift[0] * 1000)) + 100000,
           int(round(shift[1] * 1000)) + 100000, int(repeat)]
    measured = true_read + np.random.default_rng(key).normal(0.0, 1.0, len(pos)) * sd
    valid = expected >= scn.plan.config.low_dose_cut
    return Measurement(tuple(map(float, shift)), pos, expected, measured, valid)


def candidate_shifts(cfg: ScenarioConfig) -> np.ndarray:
    """Physically feasible whole-array translations (excluding (0,0)).

    Translations are restricted to [0, max_shift] on both axes (a lattice
    translated by a full pitch maps onto itself, so [0, spacing) covers every
    distinct sampling pattern; max_shift < spacing models a limited
    positioning stage).
    """
    s = cfg.detector.spacing
    m = s if cfg.max_shift is None else min(cfg.max_shift, s)
    vals = np.arange(0.0, m - 1e-9, cfg.shift_step)
    if len(vals) < 2:
        vals = np.array([0.0, m / 2])
    xx, yy = np.meshgrid(vals, vals)
    c = np.column_stack([xx.ravel(), yy.ravel()])
    return c[~((c[:, 0] == 0) & (c[:, 1] == 0))]


def config_to_dict(cfg: ScenarioConfig) -> dict:
    return asdict(cfg)
