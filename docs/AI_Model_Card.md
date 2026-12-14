# AI Model Card — DoseBlind AI risk model

*Numbers auto-filled from `models/training_report.json`.*

| Item | Value |
|---|---|
| Model | Bootstrap ensemble of 5 `HistGradientBoostingClassifier` (scikit-learn 1.10.0) + isotonic calibration |
| Selected configuration | `hgb_large`: {'max_iter': 300, 'learning_rate': 0.05, 'max_leaf_nodes': 63, 'min_samples_leaf': 40, 'l2_regularization': 1.0} |
| Task | Per grid point: P(point lies in an out-of-tolerance region of a deviation **missed by the initial measurement**) |
| Label definition | grid point lies inside an out-of-tolerance region (|d_j| >= 3 % of D_ref,max) of a deviation j that the initial measurement did NOT detect |
| Inputs | 19 observable features (`docs/Feature_Definitions.md`) — no ground truth |
| Training data | 800 synthetic scenarios, 1,202,914 points (all positives + ≤1500 random negatives per scenario); positive fraction 0.0066 |
| Model selection | first 100 validation scenarios, criterion average precision |
| Calibration | isotonic regression on the other 100 validation scenarios |
| Point-level test | 600 development-test scenarios (not used for training/selection/calibration), 2,050,307 points, prevalence 0.0031 |
| Training time | 229 s on 4 CPU cores |
| Artifact | `models/risk_model.joblib` (requires scikit-learn 1.10.0) |

## Why this model
* Tabular, heterogeneous, non-linear features → gradient-boosted trees are a strong, fast, well-understood choice [Friedman 2001].
* Bootstrap over *scenarios* gives an ensemble whose spread is a cheap epistemic-uncertainty proxy.
* Runs on a laptop CPU (median AI selection time on the confirmatory set ≈ 173 ms).
* A Gaussian process was considered but scales poorly to ~10⁶ training points; deep networks are unjustified for this data size and feature set.

## Model selection (validation, selection half)
| Candidate | Val. average precision | Val. ROC-AUC |
|---|---|---|
| hgb_small | 0.1159 | 0.9393 |
| hgb_large (selected) | 0.1482 | 0.9574 |
| logistic regression (linear baseline) | 0.0048 | 0.7172 |

## Development-test performance (point level)
| Metric | Value |
|---|---|
| ROC-AUC | 0.9328 |
| Average precision | 0.2117 (prevalence 0.0031) |
| Brier score (calibrated / uncalibrated) | 0.00261 / 0.00262 |
| Mean ensemble sd | 0.00130 |

Point-level metrics are **not** evidence of clinical effectiveness. A high AUC on a rare label (prevalence about
0.3 %) did not translate into better shift choices. The deviation-level, equal-budget comparison on the
**confirmatory** set in `docs/Validation_Report.md` is the primary endpoint. There, AI-guided selection was **not**
better than the fixed half-spacing shift.

### Reliability (development-test points)
| Predicted bin | n | mean predicted | observed frequency |
|---|---|---|---|
| 0.0-0.1 | 2039104 | 0.001 | 0.002 |
| 0.1-0.2 | 6266 | 0.163 | 0.132 |
| 0.2-0.3 | 2980 | 0.252 | 0.287 |
| 0.3-0.4 | 272 | 0.323 | 0.404 |
| 0.4-0.5 | 825 | 0.435 | 0.499 |
| 0.5-0.6 | 50 | 0.539 | 0.480 |
| 0.6-0.7 | 810 | 0.666 | 0.553 |
| 0.7-0.8 | 0 |  |  |
| 0.8-0.9 | 0 |  |  |
| 0.9-1.0 | 0 |  |  |

### Permutation importance (drop in AP when a feature is shuffled; 60 000 test points)
| Feature | ΔAP |
|---|---|
| absidw_res4 | +0.1472 |
| max_absres4 | +0.1291 |
| max_z4 | +0.1208 |
| z_nn | +0.0677 |
| absres_nn | +0.0501 |
| spacing_mm | +0.0442 |
| mean_absres8 | +0.0399 |
| ref_dose | +0.0389 |
| n_flags_local | +0.0331 |
| dist_nn_mm | +0.0094 |
| det_size_mm | +0.0018 |
| std_res4 | +0.0005 |
| idw_res4 | +0.0003 |
| ref_curv | -0.0011 |
| dist_nn_rel | -0.0024 |
| size_over_spacing | -0.0049 |
| res_nn | -0.0088 |
| noise_rel_pct | -0.0097 |
| ref_grad | -0.0157 |

Residual-based features dominate; geometry and plan features contribute less. Small negative values are within noise.

## Intended use and limitations
* **Intended use:** research on adaptive QA sampling in simulation; education about detector sampling.
* **Not intended for:** clinical decisions, treatment approval, or any patient-related use.
* Probabilities are learned from the synthetic distribution (Gaussian hot/cold spots, 4–12 %, σ 1.5–14 mm,
  idealised detectors). They do not transfer to stripe-shaped deviations as well (stress test) and may not transfer to real errors.
* Maximum predicted probability on the test set was below 0.7: the model rarely claims high confidence.
* The recommendation status was inconclusive (`low_evidence` or `not_distinguishable`) in about 97 % of scenarios
  (see Validation Report §5).
* Development decisions were taken after viewing development-test results. The confirmatory set is the only
  independent evaluation.
* Ensemble spread underestimates total uncertainty (no model-misspecification term).
* A low risk value is **not** evidence that no error exists.
