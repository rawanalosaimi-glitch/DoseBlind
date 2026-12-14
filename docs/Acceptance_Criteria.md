# Acceptance Criteria (defined before the final run)

| ID | Criterion | How verified |
|---|---|---|
| AC1 | Simulation is deterministic for a fixed seed | `tests/test_simulation.py::test_reproducibility_same_seed` |
| AC2 | Area averaging is exact for uniform and linear fields and smooths peaks | `test_detector_averaging_*` |
| AC3 | Array translation is rigid; candidate shifts are feasible | `test_array_translation_is_rigid`, `test_candidate_shifts_feasible` |
| AC4 | Noise-free, error-free scenario produces no flags | `test_no_error_noise_free_has_no_flags` |
| AC5 | Invalid inputs are rejected | `test_input_validation`, `test_invalid_field_type` |
| AC6 | AI/selection code never reads ground truth | `tests/test_ai.py::test_ai_package_never_reads_truth`, `test_ground_truth_isolation_*` |
| AC7 | Train/val/test/stress splits are disjoint by scenario | `test_disjoint_splits` |
| AC8 | Every two-measurement strategy uses exactly one supplementary measurement | `test_equal_budget` |
| AC9 | Reported summary numbers equal values recomputed from the raw CSV | `test_results_files_consistent` |
| AC10 | App workflow (all 8 buttons / 6 pages) runs without exceptions | `test_streamlit_app_smoke`, `test_export_zip_contents` |
| AC11 | Primary endpoint: deviation-level sensitivity on held-out test, AI vs. every non-oracle baseline, reported with 95 % CI and McNemar p — **whatever the direction of the result** | `results/summary_metrics.json`, `docs/Validation_Report.md` |
| AC12 | Generalisation reported on a stress test with an unseen deviation shape | same |
| AC13 | *(added in the final correction pass, before the confirmatory data existed)* Primary inference on an independent, pre-registered confirmatory set with scenario-level tests; non-significance never reported as equivalence | `docs/Confirmatory_Protocol.md`, git history |

Success of the *software* is AC1–AC10. AC11–AC12 are reporting requirements, not targets: a negative result is
an acceptable, reportable outcome.
