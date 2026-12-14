# Confirmatory Evaluation Protocol (frozen before the confirmatory data were generated)

**Status:** written and committed to git *before* any confirmatory scenario was generated or evaluated.
The commit that adds this file precedes the commit that adds the confirmatory results; `git log` shows the order.

## 1. Why a confirmatory set was needed

The earlier "held-out test set" (seed offset 2,000,000; 600 scenarios) and stress set (offset 3,000,000; 200
scenarios) were **not independent of model-development decisions**:

* the failed v1 experiment was evaluated on these same seeds;
* its results motivated the v2 design changes:
  * the noise range was changed from 0.5–2 % to 0.3–1 %;
  * the training label was changed to "missed deviation";
  * a geometric tie-breaker with weight β = 0.01 was added;
* a quick check of the v2 design was run on the first 200 scenarios of the same test set before the full v2 run.

The model itself never saw test scenarios: training, model selection and calibration used only the training and
validation splits. But the *design* was chosen after looking at test-set results. The test set was also used in
choosing the label definition, the prior weight, the noise range and the status thresholds
(LOW_EVIDENCE_P = 0.10, LOW_GAIN_RATIO = 1.05). Its numbers are therefore optimistically biased estimates. From now
on they are reported only as **development-test** results.

## 2. Frozen elements

| Element | Value |
|---|---|
| Model file | `models/risk_model.joblib`, SHA-256 `2e5ddefb6f391af190f4f50bed2ed6426fcd82396d99762fd7ffd117020d7a1c` (not retrained) |
| Configuration | `configs/experiment.json`, SHA-256 `cc58180c4f8ce3b2143286c8a0a51b9aed88d7bc3c1f125832b46777435bee69` |
| Status thresholds | LOW_EVIDENCE_P = 0.10, LOW_GAIN_RATIO = 1.05, PRIOR_WEIGHT = 0.01 (unchanged) |
| Strategies | single, random, fixed_half, heuristic_geom, heuristic_resid, ai, **ai_gated** (new, pre-specified here), oracle (evaluation-only) |
| Confirmatory data | `confirm`: 600 Gaussian-deviation scenarios, seeds 6,000,000–6,000,599; `confirm_stress`: 200 stripe-deviation scenarios, seeds 7,000,000–7,000,199. Distributions identical to the test/stress sets. These seeds were never generated before this protocol |

`ai_gated` is a conservative policy defined here before the run. It uses the AI-recommended shift only when the AI
status is `ok`; otherwise it uses the standard half-spacing shift.

**Disclosure.** While preparing this protocol, a code smoke test with 6 + 3 scenarios was run by mistake on an
earlier choice of confirmatory seeds (offsets 4,000,000 and 5,000,000). Its outputs were discarded without
inspection, and the result files were restored from git. To keep the confirmatory set untouched, it was moved to
offsets 6,000,000 and 7,000,000, which have never been generated.

## 3. Endpoints and analysis

**Primary endpoint.** Per-deviation sensitivity after the initial measurement plus one supplementary measurement.

**Primary comparison.** `ai` vs `fixed_half` on the `confirm` set, measured as the difference in sensitivity.
* Estimate with a 95 % percentile cluster bootstrap CI (scenario = cluster, B = 2000).
* Primary test: scenario-level paired sign-flip test on d_k = (#deviations detected only by AI) − (#detected only by
  half-shift) in scenario k. Two-sided, α = 0.05, 200,000 random sign flips.
* Supporting test: the clustered McNemar statistic of Durkalski et al. (2003).

The per-deviation exact McNemar test is still reported, labelled as assuming independence, but it is **not** used
for inference. All deviations in one scenario share the same supplementary shift and the same detector, noise and
field. Their outcomes are therefore correlated, which violates the independent-pairs assumption.

**Interpretation rules (fixed in advance).**
* Superiority of AI over the half-shift is claimed only if the primary p < 0.05 and the difference is > 0.
* Otherwise the result is reported as "no statistically significant difference was demonstrated". This is **not** a
  claim of equivalence.
* Non-inferiority is a secondary analysis, claimed only if the lower 95 % CI bound is > −0.02 (a margin of
  2 percentage points; an arbitrary choice for a simulation, stated here before the run).
* Equivalence is a secondary analysis, claimed only if the whole 95 % CI lies within (−0.02, +0.02).

**Secondary analyses.** Each is reported whatever its direction.
* `ai` vs random, heuristic_geom, heuristic_resid and single. Holm-adjusted across these four comparisons, using
  the sign-flip p-values.
* `ai_gated` vs `fixed_half`.
* Control-scenario false-alarm rate.
* Distribution of AI status, and how often the AI shift equals the half-shift.
* Sensitivity and rescue rate by status.
* The same analyses on `confirm_stress`.

## 4. Commitments

* The confirmatory run is executed once with the frozen code. All results are reported, including unfavourable ones.
* After the run there will be no retraining, no threshold changes and no exclusion of scenarios.
* Development-test, stress and v1 results remain in the repository and in the report.
