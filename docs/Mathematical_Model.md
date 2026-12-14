# Mathematical Model

Implementation: `simulation/core.py`, `simulation/metrics.py`, `ai/features.py`, `ai/model.py`, `ai/selection.py`.

## 1. Coordinates and grid
Measurement plane coordinates **x = (x, y)** in mm, origin at the field centre. Grid
x_i = −60 + i·Δ, i = 0…120, Δ = 1 mm. Dose maps are arrays D[i_y, i_x]; off-grid values use bilinear interpolation.

## 2. Reference dose
With the penumbra edge function E(u; σ_p) = ½[1 − erf(u / (√2 σ_p))]:

* Rectangular: D(x) ∝ E(|x−c_x| − w_x/2) · E(|y−c_y| − w_y/2) · (1 + 0.03 r/F)
* Circular: D ∝ E(‖x − c‖ − R)
* Wedged: rectangular × (1 + g·(n̂·x)), g ∈ [0.6, 1.2] %/mm
* Multi-region: Σ_k a_k · Rect_k (3–4 segments)
* High-gradient (concave): Rect(F) · [1 − 0.75 · E(‖x−c‖ − r_s)]

plus 0.03·exp(−‖x‖/40 mm); finally normalised so that max D_ref = 100 %.

## 3. Delivered dose and deviations (ground truth)
D_del(x) = max(0, D_ref(x) + Σ_j d_j(x)), with Gaussian deviations
d_j(x) = A_j exp(−‖x − x_j‖² / 2σ_j²), A_j signed (hot > 0, cold < 0).
Stress test: stripe deviations d_j = A_j E(|v| − h; 0.7) E(|u| − L/2; 1), (u, v) rotated coordinates,
h ∈ [1, 2] mm, L ∈ [15, 35] mm.

## 4. Detector array and measurement
Lattice centres p_{kl}(t) = (k s + t_x, l s + t_y), |k|,|l| ≤ ⌊extent/2s⌋, translation **t** = (t_x, t_y).
Detector reading (area average over square S_a of side a, evaluated by n×n sub-sampling, n = ⌈a/0.25 mm⌉):

R[D](p) = (1/a²) ∫_{S_a(p)} D(x) dx.

Expected reading (computable from the plan): E_k = R[D_ref](p_k).
Measured reading: M_k = R[D_del](p_k) + ε_k, ε_k ~ N(0, (ε_rel R[D_del](p_k))² + ε_abs²).
Valid detectors: E_k ≥ 10 %. Residual r_k = M_k − E_k.

## 5. Concepts distinguished (blind-spot definitions)
| Concept | Symbol / definition | Available clinically? |
|---|---|---|
| Geometric under-sampling | g(x) = min_k ‖x − p_k‖ (distance to nearest valid detector), also g(x)/s | Yes |
| Predicted risk of an undetected deviation | p(x) = P̂(Y(x)=1 | features φ(x)) from the trained model | Yes (model output) |
| Model uncertainty | u(x) = sd over ensemble members of p_m(x) | Yes |
| Actual simulated deviation | δ(x) = D_del(x) − D_ref(x) | **No** (simulation ground truth) |
| Out-of-tolerance region | T = {x : |δ(x)| ≥ τ} | **No** |
| Confirmed finding (flag) | detector k with valid_k ∧ |r_k| ≥ τ | Yes (measurement) |

Training label (ground truth, training only):
Y(x) = 1 ⇔ ∃ j not detected by the initial measurement with |d_j(x)| ≥ τ.
That is, the model learns the risk of an out-of-tolerance deviation **that the initial measurement missed**.

## 6. Evaluation (ground truth, evaluation only)
* Footprint F_j = {x : |d_j(x)| ≥ τ/2}; attribution radius ρ_a = a/2 + 1 mm.
* A flag at p_k is a **true flag** if dist(p_k, F_j) ≤ ρ_a for some j with sign(r_k) = sign(A_j); else a **false flag**.
* Deviation j is **detected** if at least one true flag is attributed to it (across all measurements used).
* Sensitivity = Σ detected / Σ deviations (pooled over scenarios). Missed rate = 1 − sensitivity.
* Rescue rate = fraction of deviations **missed by the initial measurement** that are detected after the supplementary one.
* Flag precision = true flags / all flags.
* Control false-alarm rate = fraction of error-free scenarios with ≥ 1 flag; specificity = 1 − that.
* Sampled OOT fraction = fraction of T within ρ_a of any detector centre used.
* Measurement efficiency = extra deviations detected per 100 supplementary measurements.
* 95 % CIs: percentile bootstrap resampling whole scenarios (B = 2000). Paired comparisons: bootstrap CI of the
  sensitivity difference and exact McNemar (binomial) test on discordant per-deviation outcomes.

## 7. Selection objective
Candidate set C = {t ∈ {0, Δt, …}² ∩ [0, m)², t ≠ 0}, m = min(s, permitted shift), Δt = 1 mm.
Coverage kernel K_t(x) = exp(−d_t(x)² / 2ρ²) · 1[x inside array extent], d_t = distance to nearest detector of the
translated lattice, ρ = 2 mm + a/2. Risk-weighted coverage:

J(t) = Σ_{x: D_ref ≥ 10 %} w(x) K_t(x),   t* = argmax_{t∈C} J(t)

with w = p(x) + β·g(x)/s, β = 0.01 for the AI strategy (geometric term is a tie-breaker only), and hand-crafted w for the
non-AI heuristics (see `docs/Measurement_Selection_Algorithm.md`).
