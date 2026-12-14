### Why detector spacing matters
A 2-D QA array measures dose only at its detector positions. With a pitch of 5–10 mm, a localised deviation a few
millimetres wide can fall **between** detectors. Each detector also averages dose over its sensitive area, which
smooths peaks and steep gradients (area/volume averaging). A passing measurement therefore cannot prove that no
localised deviation exists.

### Measurement uncertainty
Each simulated reading carries Gaussian noise with sd = √((ε_rel·M)² + ε_abs²), ε_rel = 0.3–1 %, ε_abs = 0.1 %.
A detector is **flagged** when |measured − expected| ≥ τ = 3 % of the reference maximum (only where expected ≥ 10 %).
A flag is a *confirmed measurement finding*; AI risk is never reported as a finding.

### Mathematical model (summary)
* Reference dose: analytic fields with error-function penumbra, normalised to 100 %.
* Delivered dose: reference + hidden Gaussian hot/cold spots (σ 1.5–14 mm, 4–12 %).
* Detector reading: mean of the dose over an a × a square, plus noise.
* Expected reading: the same detector model applied to the reference dose.
* Full equations: `docs/Mathematical_Model.md`.

### AI methodology
A bootstrap ensemble of 5 gradient-boosted decision-tree classifiers (scikit-learn `HistGradientBoostingClassifier`)
predicts, for each point, the probability that an out-of-tolerance deviation is present **and was missed by the
initial measurement**. Inputs: 19 observable features (distance to nearest detector, plan gradient/curvature, nearby
residuals and their noise-normalised size, local flags, array configuration). Probabilities are calibrated with
isotonic regression on held-out validation scenarios. The spread across ensemble members is shown as an
uncertainty proxy. A transparent optimiser then ranks every feasible whole-array translation by risk-weighted coverage.

### What the pre-registered evaluation found
* The first evaluation set was re-used while a failed first version was being fixed, so it was no longer
  independent. The model and code were therefore frozen, a protocol was committed (`docs/Confirmatory_Protocol.md`),
  and the frozen system was evaluated **once** on 600 fresh scenarios and 200 fresh stress scenarios.
* **Result: AI-guided selection was not better than the fixed half-spacing shift.** Sensitivity was 0.906 vs 0.907,
  a difference of −0.001 (95 % CI −0.012 to +0.010), scenario-level p = 1.0. No statistically significant difference
  was demonstrated. Non-significance alone does not prove equivalence. The CI lies inside a pre-specified,
  arbitrary ±2-point margin, which means the AI added no measurable benefit.
* The AI reported an inconclusive status in 586 of 600 confirmatory scenarios (98 %).
* An apparent advantage over random shifts on the earlier, non-independent set did not replicate.
* Statistical inference uses the **scenario** as the unit (sign-flip test, clustered McNemar test), because
  deviations in one scenario share one shift and are not independent.

### Prior art (short)
Fixed half-spacing shifted-and-merged measurements are an established way to double sampling density
(e.g. seven29/OCTAVIUS, MapCHECK 2, MatriXX studies). ML in patient-specific QA mostly predicts passing rates, and
recent abstracts reconstruct super-resolved dose from sparse arrays. DoseBlind AI instead asks **where** to
place one extra physical measurement. Within our limited search we did not find that specific approach, but this
does not establish novelty. We make **no novelty or patent claim**.
See `docs/Literature_Review.md` and `docs/Novelty_and_Prior_Art_Matrix.md` for verified references.

### Key references (DOIs re-resolved 2026-12-14; full texts not read)
* Miften M, et al. AAPM TG-218. *Med Phys* 2018;45:e53–e83. doi:10.1002/mp.12810
* Low DA, et al. Gamma evaluation. *Med Phys* 1998;25:656–661. doi:10.1118/1.598248
* Nelms BE, et al. Planar passing rates vs. clinical errors. *Med Phys* 2011;38:1037–1044. doi:10.1118/1.3544657
* Keeling VP, et al. PDP vs. MapCHECK 2 resolution. *JACMP* 2014;15:4457. doi:10.1120/jacmp.v15i1.4457
* Poppe B, et al. 2-D ion-chamber arrays. *Med Phys* 2006;33:1005–1015. doi:10.1118/1.2179167
* Valdes G, et al. Virtual IMRT QA with ML. *Med Phys* 2016;43:4323–4334. doi:10.1118/1.4953835
* Durkalski VL, et al. Analysis of clustered matched-pair data. *Stat Med* 2003;22:2417–2428. doi:10.1002/sim.1438

### Scientific limitations
2-D only; synthetic fields and Gaussian deviations; idealised detector response (no energy/angular dependence,
no cross-talk); perfect positioning of the shift; no gamma analysis; no real measurements. The learned probabilities
reflect the synthetic training distribution and may not transfer to clinical error modes (see the stripe stress test).

### Future clinical validation requirements
1. Phantom studies with a real array and deliberately introduced, known delivery errors.
2. Retrospective analysis of clinical QA measurements (with institutional approval).
3. Before any of this: a better risk signal, because in simulation the current model does not beat the fixed
   half-spacing shift.
4. Prospective comparison against fixed half-spacing shifts under equal time budget.
5. Detector-specific models (real geometry, response, noise) and positioning-error tolerance.
6. Quality-management and regulatory assessment before any clinical use.
