# Feature Definitions (`ai/features.py`)

All features are computed for grid points with D_ref ≥ 10 % from the **reference dose, detector geometry,
measured residuals of valid detectors and the stated noise model**. None uses the delivered dose or deviation list.

| Feature | Definition | Unit |
|---|---|---|
| dist_nn_mm | distance to nearest valid detector centre | mm |
| dist_nn_rel | dist_nn_mm / spacing | – |
| ref_dose | D_ref(x) | % |
| ref_grad | ‖∇D_ref(x)‖ (central differences) | %/mm |
| ref_curv | |∇²D_ref(x)| | %/mm² |
| res_nn | residual r of nearest detector | % |
| absres_nn | |res_nn| | % |
| z_nn | |r| / σ_noise of nearest detector, σ_noise = √((ε_rel E)² + ε_abs²) | – |
| idw_res4 | inverse-distance-weighted mean residual of the 4 nearest detectors (weights 1/max(d, 0.5 mm)) | % |
| absidw_res4 | |idw_res4| | % |
| max_absres4 | max |r| of 4 nearest | % |
| max_z4 | max z of 4 nearest | – |
| std_res4 | sd of r of 4 nearest | % |
| mean_absres8 | mean |r| of 8 nearest | % |
| n_flags_local | flagged detectors (|r| ≥ τ) within 1.5 s | count |
| spacing_mm, det_size_mm, noise_rel_pct, size_over_spacing | measurement-configuration descriptors | mm, mm, %, – |

Permutation importance on development-test points is reported in `models/training_report.json` and in the app (AI Analysis page).
