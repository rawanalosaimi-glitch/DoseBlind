# Scientific Assumptions

All parameters are **illustrative simulation settings**, chosen to be in the general range described for commercial
2-D arrays in the literature reviewed (spacings of several mm; sensitive areas from <1 mm diodes to ~5 mm ion
chambers). They are **not** vendor specifications and were not checked against vendor documentation.

| # | Assumption | Value / form | Rationale | Consequence |
|---|---|---|---|---|
| A1 | 2-D planar dose at one measurement plane | 121 × 121 grid, 1 mm pixels, x,y ∈ [−60, 60] mm | Planar array QA is 2-D | No depth, no 3-D dose, no phantom geometry |
| A2 | Dose unit | % of reference maximum D_ref,max | Global normalisation as in dose-difference analysis | Absolute dose calibration not modelled |
| A3 | Reference fields | rectangular, circular, wedged, multi-region (segment sum), high-gradient (concave) | Cover uniform, gradient, multi-level and concave patterns | Synthetic test patterns, **not** treatment plans |
| A4 | Penumbra | error-function edge, σ_p = 3 mm (high-gradient: 2.1 mm) | Smooth, analytic, monotone edge | Not a beam model |
| A5 | Low-dose tail | 3 % exponential scatter term | Avoid zero dose outside field | Illustrative |
| A6 | Delivered-dose deviations | Additive Gaussian bumps, σ 1.5–6 mm (15 %: 6–14 mm), |A| 4–12 % of D_ref,max, hot/cold 50/50, 30 % near edges, 0–3 per scenario | Localised hot/cold spots of variable size | Real errors (MLC, output, setup) have other shapes → stress test with stripes |
| A7 | Detector lattice | square, spacing s ∈ {5, 7, 10} mm, extent 100 mm, detector at origin | Typical array pitches | Real arrays may be staggered/diagonal |
| A8 | Detector response | mean over a square a × a sensitive area, a ∈ {0.8, 2.5, 5} mm (a ≤ s/1.4) | Area (volume) averaging | No energy/angle/dose-rate dependence, no cross-talk |
| A9 | Noise | Gaussian, sd = √((ε_rel·M)² + ε_abs²), ε_rel ∈ [0.3 %, 1 %], ε_abs = 0.1 % | Reading reproducibility | No systematic calibration error |
| A10 | Positioning | Rigid whole-array translation, exact, 1 mm candidate step, within [0, min(s, permitted)) | Shift tables/manual repositioning | Set-up error of the shift not modelled |
| A11 | Flag rule | |M − E| ≥ τ = 3 % of D_ref,max, only where E ≥ 10 % | Dose-difference action threshold, low-dose cut | No gamma/DTA analysis |
| A12 | Expected reading E | reference dose with the same detector response | A physicist can compute this from the plan | Assumes a perfect TPS-to-array model |
| A13 | Budget | exactly one supplementary measurement for every 2-measurement strategy | Fair comparison | Real cost (time, linac use) not modelled |
| A14 | Ground truth | Delivered dose & deviation list exist only in the simulator | Required for evaluation | Not available clinically |

**Version note.** A first full run (archived in `results/archive_v1/`) used ε_rel up to 2 %; with τ = 3 % this
produced false alarms in ≈40 % of error-free control scenarios even with a single measurement, which is not a
meaningful QA regime. The noise range was revised to 0.3–1 % before the final run (see `docs/Execution_Log.md`).
