# V3 Confirmatory Protocol: Blind-Spot Certificate and certificate-guided measurement allocation

**Status:** I committed this protocol to git **before** any V3 confirmatory scenario was generated. The confirmatory seed ranges (11,000,000+, 12,000,000+ and 13,000,000+) had never been used by any code before the commit. The evidence is the git history: the commit that adds this file comes before the commit that adds `results/v3/confirm_*`.

## 1. Why V3 exists
The V2 question was "can AI choose a better supplementary shift?". The pre-registered answer was **no**: the AI was no better than the standard half-spacing shift and was inconclusive in 586 of 600 scenarios. Those results stay preserved in `results/`, and the V1 failure is in `results/archive_v1/`.

V3 asks a different, answerable question. *Before measuring, can we compute which physically plausible delivery errors a given detector-array measurement of a given plan cannot reliably detect (a "blind-spot certificate")? And can that certificate decide how many supplementary shifted measurements each plan actually needs?*

## 2. Development history (all on v3_dev seeds 10,000,000+; documented, not hidden)
1. **Feasibility, one certificate-chosen shift vs the half-spacing shift:** +0.004 to +0.006 sensitivity, not significant. **Rejected** as a contribution.
2. **Two certificate-chosen (greedy) shifts:** beat a weak fixed pattern (half plus an x-only shift). Against the strongest plan-agnostic two-shift pattern (thirds of the pitch), it was **not better** (0.976 vs 0.980). **Rejected.** The thirds pattern became the two-shift baseline (`fixed_thirds`).
3. **Certificate accuracy:** detection probability predicted per error vs the simulator. AUC 0.999, ECE 0.0075 (development). **Retained.**
4. **Certificate-guided allocation of 0, 1 or 2 supplementary measurements per plan:** the certificate's predicted library detection decides the count, using the half shift for one extra and the thirds pattern for two. On development data this policy dominated the fixed policies and the best spacing-only rule. **Selected.**
5. **Thresholds chosen on development data only:**
   - T_ALLOC_1 = 0.80: mean budget 0.95 extra on development data, at most the conventional 1.
   - T_ALLOC_2 = 0.92: matched the "always two" sensitivity on development data.
   - Spacing rule {5 mm: 0, 7 mm: 1, 10 mm: 2}: the best plan-agnostic rule at about 1 extra on development data.

## 3. Frozen artefacts (SHA-256)
| File | SHA-256 |
|---|---|
| `observability/certificate.py` | `5cf5ec1f56a5d412c3c60760f41bf86bdc97f1c4b780a273a171fd345c0872de` |
| `simulation/physical.py` | `d87d3a344e5d28bacfef6ed2b0f56f1911ef466f9c40b11431dbfe5670a3ce70` |
| `simulation/core.py` | `d1fd2b0bf1758175d8fc944796b080914a961a90e5ef4888cec639b2d9ae9f93` |
| `simulation/metrics.py` | `5a038b6302eb7dd101e1cc9f16316ac5efb2f65db8893d682fd81fd30983f95b` |
| `experiments/v3_run.py` | `9fcc08c6e353ee6b838e63a10307198a898d4eadbc31bb02be7d58f32975391d` |
| `experiments/common.py` | `a87e3319b5e804d6a7328d493854bf91720c780c03d9217da2a332a8a77fcaf9` |
| `configs/experiment.json` | `cc58180c4f8ce3b2143286c8a0a51b9aed88d7bc3c1f125832b46777435bee69` |
| `configs/v3_protocol.json` | `1231a6da257a023b691c94bea2463560d9589dda189a67b73f571caf06c68c82` |
| `models/risk_model.joblib` | `2e5ddefb6f391af190f4f50bed2ed6426fcd82396d99762fd7ffd117020d7a1c` |

## 4. Confirmatory data
- **confirm_physical:** 1000 fresh scenarios (v3_confirm, physical error model, at most one error per scenario, 15% error-free controls).
- **confirm_gaussian:** 300 scenarios (the V2 Gaussian deviation model, 0–3 deviations).
- **confirm_stripe:** 300 scenarios (the V2 stripe model). These two are robustness sets with error models that the certificate does **not** assume.

## 5. Endpoints and decision rules (unit = scenario; physical set has at most one error per scenario, so the exact McNemar test's independence assumption holds; cluster sign-flip tests are also reported)
**Primary.** Relevant-error sensitivity of `cert_alloc_1` minus `fixed_half` on confirm_physical. A relevant error is one whose peak |ΔD| ≥ 3%. Success requires all three:
- the difference is > 0;
- the exact two-sided McNemar p < 0.05;
- the mean extra measurements of `cert_alloc_1` are ≤ 1.05.

**Secondary** (Holm across S1–S3 where a p-value applies):
- **S1, `cert_alloc_2` vs `fixed_thirds` (always two extra):** the lower 95% CI of the difference is ≥ −0.01, **and** the mean extra measurements are ≤ 1.60 (at least 20% fewer supplementary deliveries).
- **S2, `cert_alloc_1` vs `spacing_rule`:** superiority (exact McNemar, Holm).
- **S3, certificate calibration (`pred_single` vs observed detection by the initial measurement):** ECE ≤ 0.05, AUC ≥ 0.90, and Brier lower than the naive noise-free geometric check.

**Robustness** (gaussian and stripe sets): `cert_alloc_1` − `fixed_half`. Flagged as a failure if the upper 95% CI is < −0.02.

**Always reported:**
- false alarms on error-free controls;
- missed errors;
- extra measurements per plan;
- results by error type;
- all one-shift comparisons (certificate, V2 AI, heuristic, random, oracle).

## 6. Commitments
- The confirmatory run is executed **once**, with no changes to code, thresholds or the error model afterwards.
- All results are reported, including failures.
- Any later change would be a new exploratory cycle, which would need new seeds.
- All data are synthetic. This is not clinical evidence.
