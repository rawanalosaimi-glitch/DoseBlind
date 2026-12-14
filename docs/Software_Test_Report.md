# Software Test Report

## V3 (current, 2026-12-14)
**Command:** `python -m pytest -rA` · Python 3.13.18, Linux, packages as in `requirements.txt`.
**Result: 58 passed, 0 failed.** Raw output: `results/test_output.txt`.

New V3 tests (`tests/test_v3.py`, 12, plus `test_certificate_page_workflow`):
| Area | Tests |
|---|---|
| Detector area averaging (exact pixel-overlap box kernel) | `test_box_kernel_normalised_and_width` |
| Physical error model (leaf, leaf group, bank, jaw; at most one per plan; deterministic) | `test_physical_errors_deterministic_and_single`, `test_physical_error_types_present`, `test_leaf_map_zero_shift_is_zero` |
| Physics check: a small edge shift equals gradient × displacement (first order) | `test_small_edge_shift_is_first_order_gradient_times_delta` |
| Ground-truth isolation: the certificate receives only the plan description | `test_certificate_uses_plan_only` |
| Certificate properties (monotone in error size; more measurements never lower predicted detection) | `test_detection_probability_monotone_in_magnitude`, `test_more_measurements_never_reduce_predicted_detection` |
| Agreement of the predicted detection with the simulator on a large error | `test_predicted_detection_matches_simulator_on_large_error` |
| Evaluation: mixed-sign error maps attributed correctly | `test_mixed_sign_map_attribution` |
| Allocation policy returns 0–2 extra shifts | `test_allocation_policy_bounds` |
| Development / confirmatory / robustness seed ranges disjoint | `test_v3_seed_ranges_disjoint` |
| App: certificate page, compute + inject + compare buttons (Streamlit AppTest) | `test_certificate_page_workflow` |

**Live app check (V3):**
* `scripts/capture_app.py` drove the running app in headless Chromium through all 8 pages and the certificate workflow,
  producing the 13 screenshots in `media/screenshots/`.
* `scripts/deploy_smoke_test.py` opened all 8 pages and clicked *Compute certificate* and *Deliver, measure and compare*:
  no Streamlit exception, health endpoint `ok`, **DEPLOY SMOKE TEST PASSED**.

No actual cloud deployment was performed.

---

## V2 record (archived; kept unchanged below)

**Command:** `python -m pytest -rA` · **Environment:** Python 3.13.18, Linux, packages as in `requirements.txt`
**Result (2026-12-14, final correction pass): 45 passed, 0 failed.** Raw output: `results/test_output.txt`. (The first pass had 43 tests.)

**Clean-install check:** project copied without media to an empty folder → `python3 -m venv .venv` →
`pip install -r requirements.txt` → `pytest` (**43 passed**, first pass) → `python -m experiments.run_experiments --n-test 30 --n-stress 10` (completed).

**Deployment check (final pass, simulating Streamlit Community Cloud):**
1. `git clone` of the `DoseBlind-AI` repository into an empty folder.
2. New Python 3.13.18 venv, then `pip install -r requirements.txt`.
3. `pytest` → **45 passed**.
4. `streamlit run app/streamlit_app.py` from the clone root, then `scripts/deploy_smoke_test.py`. All 6 pages and all
   6 workflow buttons rendered without a Streamlit exception, the health endpoint returned `ok`, and the script printed
   **DEPLOY SMOKE TEST PASSED**.

An actual cloud deployment was not performed.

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
| Cluster-aware statistics (clustered McNemar, sign-flip) | `test_cluster_tests_known_values` (hand-checked example) |
| Gated policy | `test_ai_gated_falls_back_to_half_shift` |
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
configfile: pytest.ini
testpaths: tests
plugins: anyio-4.15.1
collecting ... collected 45 items

tests/test_ai.py::test_feature_shape_and_finite PASSED                   [  2%]
tests/test_ai.py::test_ground_truth_isolation_features_and_recommendation PASSED [  4%]
tests/test_ai.py::test_ai_package_never_reads_truth PASSED               [  6%]
tests/test_ai.py::test_disjoint_splits PASSED                            [  8%]
tests/test_ai.py::test_coverage_kernel_bounds PASSED                     [ 11%]
tests/test_ai.py::test_baseline_recommendation_in_candidate_set[random] PASSED [ 13%]
tests/test_ai.py::test_baseline_recommendation_in_candidate_set[fixed_half] PASSED [ 15%]
tests/test_ai.py::test_baseline_recommendation_in_candidate_set[heuristic_geom] PASSED [ 17%]
tests/test_ai.py::test_baseline_recommendation_in_candidate_set[heuristic_resid] PASSED [ 20%]
tests/test_ai.py::test_fixed_half_shift_value PASSED                     [ 22%]
tests/test_ai.py::test_model_inference_and_ranking PASSED                [ 24%]
tests/test_ai.py::test_no_error_scenario_low_risk PASSED                 [ 26%]
tests/test_ai.py::test_model_training_smoke PASSED                       [ 28%]
tests/test_ai.py::test_ai_gated_falls_back_to_half_shift PASSED          [ 31%]
tests/test_ai.py::test_cluster_tests_known_values PASSED                 [ 33%]
tests/test_export_and_app.py::test_results_files_consistent PASSED       [ 35%]
tests/test_export_and_app.py::test_equal_budget PASSED                   [ 37%]
tests/test_export_and_app.py::test_streamlit_app_smoke PASSED            [ 40%]
tests/test_export_and_app.py::test_export_zip_contents PASSED            [ 42%]
tests/test_simulation.py::test_reference_dose_normalised_and_finite[rectangular] PASSED [ 44%]
tests/test_simulation.py::test_reference_dose_normalised_and_finite[circular] PASSED [ 46%]
tests/test_simulation.py::test_reference_dose_normalised_and_finite[wedged] PASSED [ 48%]
tests/test_simulation.py::test_reference_dose_normalised_and_finite[multi_region] PASSED [ 51%]
tests/test_simulation.py::test_reference_dose_normalised_and_finite[high_gradient] PASSED [ 53%]
tests/test_simulation.py::test_reproducibility_same_seed PASSED          [ 55%]
tests/test_simulation.py::test_different_seed_differs PASSED             [ 57%]
tests/test_simulation.py::test_grid_coordinates PASSED                   [ 60%]
tests/test_simulation.py::test_detector_averaging_uniform_and_linear PASSED [ 62%]
tests/test_simulation.py::test_detector_averaging_smooths_peak PASSED    [ 64%]
tests/test_simulation.py::test_array_translation_is_rigid PASSED         [ 66%]
tests/test_simulation.py::test_noise_statistics PASSED                   [ 68%]
tests/test_simulation.py::test_no_error_noise_free_has_no_flags PASSED   [ 71%]
tests/test_simulation.py::test_large_deviation_on_detector_is_detected PASSED [ 73%]
tests/test_simulation.py::test_input_validation[bad0] PASSED             [ 75%]
tests/test_simulation.py::test_input_validation[bad1] PASSED             [ 77%]
tests/test_simulation.py::test_input_validation[bad2] PASSED             [ 80%]
tests/test_simulation.py::test_input_validation[bad3] PASSED             [ 82%]
tests/test_simulation.py::test_input_validation[bad4] PASSED             [ 84%]
tests/test_simulation.py::test_invalid_field_type PASSED                 [ 86%]
tests/test_simulation.py::test_extreme_parameters_run[2.0-0.1-0.0] PASSED [ 88%]
tests/test_simulation.py::test_extreme_parameters_run[20.0-10.0-0.1] PASSED [ 91%]
tests/test_simulation.py::test_extreme_parameters_run[5.0-5.0-0.0] PASSED [ 93%]
tests/test_simulation.py::test_candidate_shifts_feasible PASSED          [ 95%]
tests/test_simulation.py::test_measurement_noise_identical_for_identical_shift PASSED [ 97%]
tests/test_simulation.py::test_observation_has_no_truth_fields PASSED    [100%]

============================== 45 passed in 6.12s ==============================
```
