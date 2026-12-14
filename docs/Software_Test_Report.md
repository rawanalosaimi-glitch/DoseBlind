# Software Test Report

**Command:** `python -m pytest -rA` · **Environment:** Python 3.13.18, Linux, packages as in `requirements.txt`
**Result (2026-12-14): 43 passed, 0 failed.** Raw output: `results/test_output.txt`.

**Clean-install check:** project copied without media to an empty folder → `python3 -m venv .venv` →
`pip install -r requirements.txt` → `pytest` (**43 passed**) → `python -m experiments.run_experiments --n-test 30 --n-stress 10` (completed).

**Live app check:** the Streamlit server was started and driven by Playwright/Chromium through all six pages and all
workflow buttons (`scripts/capture_app.py`); the 14 screenshots in `media/screenshots/` are the output of that run.

| Area | Tests |
|---|---|
| Dose map generation (5 field types), normalisation | `test_reference_dose_normalised_and_finite[*]` |
| Reproducibility | `test_reproducibility_same_seed`, `test_different_seed_differs`, `test_measurement_noise_identical_for_identical_shift` |
| Spatial coordinates | `test_grid_coordinates` |
| Detector averaging | `test_detector_averaging_uniform_and_linear`, `test_detector_averaging_smooths_peak` |
| Array translation | `test_array_translation_is_rigid`, `test_candidate_shifts_feasible` |
| Measurement noise | `test_noise_statistics` |
| No-error scenarios | `test_no_error_noise_free_has_no_flags`, `test_no_error_scenario_low_risk` |
| Detection logic | `test_large_deviation_on_detector_is_detected` |
| Input validation / extreme values | `test_input_validation[*]`, `test_invalid_field_type`, `test_extreme_parameters_run[*]` |
| Data leakage / ground-truth isolation | `test_ground_truth_isolation_features_and_recommendation`, `test_ai_package_never_reads_truth`, `test_observation_has_no_truth_fields`, `test_disjoint_splits` |
| Model training / inference / ranking | `test_model_training_smoke`, `test_model_inference_and_ranking`, `test_feature_shape_and_finite`, `test_coverage_kernel_bounds`, `test_baseline_recommendation_in_candidate_set[*]`, `test_fixed_half_shift_value` |
| Results integrity, equal budget | `test_results_files_consistent`, `test_equal_budget` |
| App workflow (all buttons, all pages) | `test_streamlit_app_smoke` (Streamlit AppTest, headless) |
| Export | `test_export_zip_contents` |

## Defects found and fixed during testing
1. App smoke test navigated away before pressing *Reset* → test corrected.
2. Deprecated Streamlit argument `use_container_width` → replaced by `width="stretch"`.
3. Visual review: truncated button labels (8 columns) → two rows of 4; legend overlapping axis title → moved; ground-truth colour range too wide → scaled to data.
4. Parallel experiment pool hung due to OpenMP thread oversubscription after `fork` → `spawn` context + `OMP_NUM_THREADS=1`.
5. Playwright video recording unavailable (ffmpeg build mismatch) → demo video composed from real screenshots with system FFmpeg.

## Per-test results
```
PASSED tests/test_ai.py::test_feature_shape_and_finite
PASSED tests/test_ai.py::test_ground_truth_isolation_features_and_recommendation
PASSED tests/test_ai.py::test_ai_package_never_reads_truth
PASSED tests/test_ai.py::test_disjoint_splits
PASSED tests/test_ai.py::test_coverage_kernel_bounds
PASSED tests/test_ai.py::test_baseline_recommendation_in_candidate_set[random]
PASSED tests/test_ai.py::test_baseline_recommendation_in_candidate_set[fixed_half]
PASSED tests/test_ai.py::test_baseline_recommendation_in_candidate_set[heuristic_geom]
PASSED tests/test_ai.py::test_baseline_recommendation_in_candidate_set[heuristic_resid]
PASSED tests/test_ai.py::test_fixed_half_shift_value
PASSED tests/test_ai.py::test_model_inference_and_ranking
PASSED tests/test_ai.py::test_no_error_scenario_low_risk
PASSED tests/test_ai.py::test_model_training_smoke
PASSED tests/test_export_and_app.py::test_results_files_consistent
PASSED tests/test_export_and_app.py::test_equal_budget
PASSED tests/test_export_and_app.py::test_streamlit_app_smoke
PASSED tests/test_export_and_app.py::test_export_zip_contents
PASSED tests/test_simulation.py::test_reference_dose_normalised_and_finite[rectangular]
PASSED tests/test_simulation.py::test_reference_dose_normalised_and_finite[circular]
PASSED tests/test_simulation.py::test_reference_dose_normalised_and_finite[wedged]
PASSED tests/test_simulation.py::test_reference_dose_normalised_and_finite[multi_region]
PASSED tests/test_simulation.py::test_reference_dose_normalised_and_finite[high_gradient]
PASSED tests/test_simulation.py::test_reproducibility_same_seed
PASSED tests/test_simulation.py::test_different_seed_differs
PASSED tests/test_simulation.py::test_grid_coordinates
PASSED tests/test_simulation.py::test_detector_averaging_uniform_and_linear
PASSED tests/test_simulation.py::test_detector_averaging_smooths_peak
PASSED tests/test_simulation.py::test_array_translation_is_rigid
PASSED tests/test_simulation.py::test_noise_statistics
PASSED tests/test_simulation.py::test_no_error_noise_free_has_no_flags
PASSED tests/test_simulation.py::test_large_deviation_on_detector_is_detected
PASSED tests/test_simulation.py::test_input_validation[bad0]
PASSED tests/test_simulation.py::test_input_validation[bad1]
PASSED tests/test_simulation.py::test_input_validation[bad2]
PASSED tests/test_simulation.py::test_input_validation[bad3]
PASSED tests/test_simulation.py::test_input_validation[bad4]
PASSED tests/test_simulation.py::test_invalid_field_type
PASSED tests/test_simulation.py::test_extreme_parameters_run[2.0-0.1-0.0]
PASSED tests/test_simulation.py::test_extreme_parameters_run[20.0-10.0-0.1]
PASSED tests/test_simulation.py::test_extreme_parameters_run[5.0-5.0-0.0]
PASSED tests/test_simulation.py::test_candidate_shifts_feasible
PASSED tests/test_simulation.py::test_measurement_noise_identical_for_identical_shift
PASSED tests/test_simulation.py::test_observation_has_no_truth_fields
43 passed in 5.04s
```
