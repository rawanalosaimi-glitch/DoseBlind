# V3 Method: Blind-Spot Certificate and certificate-guided measurement allocation

## 1. Problem
Patient-specific QA with a 2-D detector array samples the delivered dose at discrete points. Detector pitch is 5–10 mm in this
simulation, while an MLC leaf projects to about 5 mm. A gamma or dose-difference passing rate reports how well the *sampled*
points agree with the plan. It does **not** report which physically plausible delivery errors the measurement could not have
seen for *this* plan. Published sensitivity studies measure detectability *on average*, for a device across a population of
plans (see `V3_Prior_Art_Matrix.md`). DoseBlind V3 computes it **per plan and per leaf row, before delivery**.

## 2. Physical error model (`simulation/physical.py`)
Errors are produced by moving dose edges, as real delivery errors do. This is a first-order model:
ΔD ≈ −∇D·δ for small δ, and the unit test checks that relation.

| Type | Definition | Magnitude (both signs) |
|---|---|---|
| single_leaf | within one 5 mm leaf band, the dose on one bank's side becomes D_ref(x−δ, y) | 0.5–3.0 mm |
| leaf_group | 2–4 adjacent leaves of one bank | 0.5–3.0 mm |
| bank | the whole bank shifted | 0.3–1.5 mm |
| jaw | one jaw: D_ref(x, y−δ) on one side | 0.5–2.0 mm |

- Leaves travel along x.
- Each band's bank side is split at the band's dose-weighted centre (smooth 1 mm transition).
- 15% of plans are error-free controls, and each plan has at most one error.
- Not modelled: transmission, tongue-and-groove, leaf-tip shape, arcs, 3-D dose.

The ranges are illustrative and were chosen before any V3 evaluation. They span the 0.5–3 mm range used in published
detectability studies around the common 1 mm leaf-position tolerance.

## 3. The certificate (`observability/certificate.py`)
Input: `PlanInfo` only (reference dose, grid, detector pitch, size and noise, tolerance τ = 3%). No measurement, no ground truth.

1. **Hypothesis library H:**
   - every leaf band that contains a field edge × {left, right bank} × δ ∈ ±{0.5, 1, 2, 3} mm;
   - both jaws × the same δ;
   - roughly 160–270 hypotheses per plan.
2. **Detector physics:** each hypothesis map ΔD_h is convolved with the detector's square sensitive area (exact pixel-overlap
   box kernel) and sampled bilinearly at the detector centres of a measurement (shift s): ΔR_h,k.
3. **Noise model:** σ_k = sqrt((n_rel·R_k)² + n_abs²), where R_k is the expected area-averaged reading.
4. **Flag probability:** p_h,k = Φ((|ΔR_h,k| − τ)/σ_k) for detectors with R_k ≥ 10% and |ΔR_h,k| ≥ τ/2 (footprint of the
   error), else 0.
5. **Detection probability** of a measurement set M = {base, shifts}: P_h(M) = 1 − Π_m Π_k (1 − p_h,k,m). Independent noise
   between measurements is assumed.
6. **MDE95** of a location (leaf band × bank, or jaw): the smallest |δ| in the library detected with P ≥ 0.95 for **both**
   signs. A **blind spot** is a location with MDE95 > 1 mm.
7. **Library detection** L(M) = mean_h P_h(M), with uniform weights.

## 4. Allocation policy (the practical decision)
Fixed, plan-agnostic geometric patterns, the strongest found on development data:

| k extra | pattern |
|---|---|
| 0 | none |
| 1 | half-spacing diagonal shift (s/2, s/2), the conventional "double density" merge |
| 2 | one-third / two-thirds shifts (s/3, 2s/3) and (2s/3, s/3) |

**Certificate allocation:** choose the smallest k with L(base + pattern_k) ≥ T. The thresholds were frozen on development
data: T = 0.80 for about 1 extra measurement on average, and T = 0.92 for high assurance.

## 5. Why no machine learning in V3
The quantity being predicted (detectability of a known error family by a known detector) is a deterministic forward
calculation plus a known noise model. Learning it from data would add error and opacity without adding information. V2
showed that ML trained to locate hidden deviations from measured residuals did not beat simple geometry. The V2 model stays
in the evaluation as a compared baseline (`ai_v2`).

## 6. Directions investigated and rejected (development data only, v3_dev seeds)
| Direction | What we tried | Result | Decision |
|---|---|---|---|
| A: observability certificate | predicted vs simulated detection per error | AUC 0.999, ECE ≈ 0.01 (dev) | **kept** (core) |
| B: optimise ONE supplementary shift with the certificate | argmax of library detection | +0.004 vs half shift (dev), n.s. | rejected (no benefit) |
| B: optimise TWO shifts greedily | greedy over the library | beat a weak fixed pair, but not the "thirds" pattern (0.976 vs 0.980) | rejected; the thirds pattern became the baseline |
| B: certificate-guided allocation of 0/1/2 extra measurements | thresholds T | dev: +0.024 vs half at about 1 extra; same as always-two at 1.48 extra | **kept** (decision layer) |
| C: physically informed errors + V2 ML model | V2 ML on physical errors | equal to the half shift | ML not used |
| Spacing-only allocation rule | best of 27 rules on dev | strong baseline, included | kept as baseline |

## 7. Limits of validity
- **The certificate is only as good as its error library.** Error shapes outside the library (Gaussian blobs, stripes)
  are not certified, and allocation decisions based on the library lost sensitivity for them (`V3_Validation_Report.md` §3).
- This is a 2-D synthetic planar simulation with an idealised detector and noise model. There are no real MLC, linac,
  phantom or patient data.
- The certificate adds information. It never removes or replaces any mandatory QA procedure.
