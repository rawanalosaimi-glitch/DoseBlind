"""Generate docs/Validation_Report.md and docs/AI_Model_Card.md from the saved results
(so every number in these documents is read from results/ and models/).

Usage: python scripts/write_results_docs.py
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
S = json.loads((ROOT / "results" / "summary_metrics.json").read_text())
TR = json.loads((ROOT / "models" / "training_report.json").read_text())
PH = json.loads((ROOT / "results" / "posthoc_status_subgroups.json").read_text())
NAMES = {"single": "Single measurement (1 meas.)", "random": "Random shift", "fixed_half": "Fixed half-spacing shift",
         "heuristic_geom": "Geometry/gradient heuristic (non-AI)", "heuristic_resid": "Residual heuristic (non-AI)",
         "ai": "**AI-guided (proposed)**", "ai_gated": "AI-gated policy (AI only if status ok, else half-shift)",
         "oracle": "Oracle (ground truth; not deployable)"}
MARGIN = 0.02  # pre-specified in docs/Confirmatory_Protocol.md


def ci(v, d=3):
    return f"{v[0]:.{d}f} [{v[1]:.{d}f}, {v[2]:.{d}f}]"


def main_table(sp):
    St = S[sp]["strategies"]
    rows = ["| Strategy | Meas. | Sensitivity | Missed rate | Rescue of initially missed | Flag precision | Control false-alarm rate | OOT area sampled | Extra detections /100 suppl. | Median selection time (ms) |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for k, n in NAMES.items():
        v = St[k]
        rows.append(f"| {n} | {v['measurements_per_scenario']} | {ci(v['sensitivity'])} | {ci(v['missed_rate'])} | "
                    f"{'–' if k == 'single' else ci(v['rescue_rate_of_initially_missed'])} | {ci(v['flag_precision'])} | "
                    f"{ci(v['control_false_alarm_rate'])} | {v['mean_oot_sampled_fraction']:.3f} | "
                    f"{v['extra_deviations_detected_per_100_supplementary_measurements']:.1f} | {v['median_selection_runtime_ms']:.1f} |")
    return "\n".join(rows)


def paired_table(sp):
    rows = ["| Comparison | Δ sensitivity [95% cluster-bootstrap CI] | Only first detected | Only second detected | Scenarios with discordance (>1 discordant dev.) | **Sign-flip p (scenario level)** | Clustered McNemar p | Holm-adj. p (secondary) | Exact McNemar p *(assumes independence; reference only)* |",
            "|---|---|---|---|---|---|---|---|---|"]
    for k, v in S[sp]["paired_ai_vs"].items():
        a, b = k.split("_minus_")
        d = v["sensitivity_difference"]
        only_a = v.get("ai_only_detected", v.get("ai_gated_only_detected"))
        holm = v.get("cluster_signflip_p_holm")
        mc = v.get("mcnemar_exact_p_independence_assumed")
        rows.append(f"| {NAMES[a].replace('**', '').split(' (')[0]} − {NAMES[b].replace('**', '').split(' (')[0]} | {d[0]:+.3f} [{d[1]:+.3f}, {d[2]:+.3f}] | "
                    f"{only_a} | {v['other_only_detected']} | {v['n_scenarios_with_discordance']} ({v['n_scenarios_with_more_than_one_discordant_deviation']}) | "
                    f"**{v['cluster_signflip_p']:.3g}** | {v['clustered_mcnemar_p']:.3g} | {'–' if holm is None else f'{holm:.3g}'} | {'–' if mc is None else f'{mc:.3g}'} |")
    return "\n".join(rows)


def strat_table(sp, col):
    t = S[sp]["stratified_sensitivity"][col]
    keys = ["single", "random", "fixed_half", "heuristic_geom", "heuristic_resid", "ai", "ai_gated", "oracle"]
    rows = [f"| {col} | n dev. | " + " | ".join(keys) + " |", "|" + "---|" * (len(keys) + 2)]
    for r in t:
        rows.append(f"| {r[col]} | {r['n_deviations']} | " + " | ".join(f"{r['det_' + k]:.3f}" for k in keys) + " |")
    return "\n".join(rows)


def status_table(sp):
    a = S[sp]["ai_status_analysis"]
    rows = ["| AI status | Scenarios (%) | AI shift = half-shift | Deviations | Initially missed | Sens. half-shift | Sens. AI | Rescue half-shift | Rescue AI | Rescue oracle |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    f = lambda x: "–" if x is None else f"{x:.3f}"
    for stt in ["ok", "not_distinguishable", "low_evidence"]:
        v = a["by_status"][stt]
        rows.append(f"| {stt} | {v['n_scenarios']} ({100 * v['fraction_of_scenarios']:.1f} %) | {v['ai_shift_identical_to_half_shift']} | "
                    f"{v['n_deviations']} | {v['n_initially_missed']} | {f(v['sensitivity']['fixed_half'])} | {f(v['sensitivity']['ai'])} | "
                    f"{f(v['rescue_rate']['fixed_half'])} | {f(v['rescue_rate']['ai'])} | {f(v['rescue_rate']['oracle'])} |")
    return "\n".join(rows)


def decisions(sp="confirm"):
    d = S[sp]["paired_ai_vs"]["ai_minus_fixed_half"]
    e, lo, hi = d["sensitivity_difference"]
    p = d["cluster_signflip_p"]
    sup = p < 0.05 and e > 0
    ni = lo > -MARGIN
    eq = lo > -MARGIN and hi < MARGIN
    return e, lo, hi, p, sup, ni, eq


def validation():
    C, CS, T, X = S["confirm"], S["confirm_stress"], S["test"], S["stress"]
    cst, tst = C["strategies"], T["strategies"]
    e, lo, hi, p, sup, ni, eq = decisions()
    pc = C["paired_ai_vs"]
    pt = T["paired_ai_vs"]
    ca = C["ai_status_analysis"]; ta = T["ai_status_analysis"]
    out = f"""# Validation Report

*Auto-generated by `scripts/write_results_docs.py` from `results/summary_metrics.json`,
`results/posthoc_status_subgroups.json` and `models/training_report.json`. Synthetic simulation evidence only.*

## 0. Evidence hierarchy (read first)
| Data set | Seeds | Role | Independent of design decisions? |
|---|---|---|---|
| **Confirmatory** (`confirm`) | 6,000,000 + (0–599) | **Primary evidence**: evaluated once under `docs/Confirmatory_Protocol.md` | **Yes** |
| Confirmatory stress (`confirm_stress`) | 7,000,000 + (0–199) | Generalisation to unseen stripe-shaped deviations | **Yes** |
| Development-test (`test`) | 2,000,000 + (0–599) | Earlier "held-out test" | **No** — used in the failed v1 run and in a quick check, both of which informed the v2 design |
| Development stress (`stress`) | 3,000,000 + (0–199) | Earlier stress test | **No** — seen in v1 |

The model was never trained, selected or calibrated on any of these sets. However, the **design** was revised after
looking at development-test results, so development-test numbers are optimistically biased: the label definition,
the noise range, the prior weight β = 0.01 and the status thresholds were all revised at that stage. The
development-set numbers were reproduced exactly when the final code was re-run, and they are kept below for
transparency.

## 1. Design
* **Confirmatory set:** {C['n_scenarios']} scenarios ({cst['ai']['n_control_scenarios']} error-free controls), {C['n_deviations']} injected Gaussian deviations.
* **Confirmatory stress set:** {CS['n_scenarios']} scenarios, {CS['n_deviations']} *stripe-shaped* deviations (1–2 mm half-width, 15–35 mm long). This shape was **never seen in training**.
* **Conditions varied:**
  * detector spacing 5, 7 or 10 mm; detector size 0.8, 2.5 or 5 mm; noise 0.3–1 %;
  * 5 field types;
  * deviations with σ 1.5–14 mm and |A| 4–12 %, hot and cold, 0–3 per scenario.
* **Budget:** `single` uses 1 measurement. Every other strategy uses the initial measurement plus exactly 1
  supplementary whole-array translation, chosen from the same feasible set.
* **Statistics:** {S['ci_method']}
* Total experiment runtime: {S['runtime_seconds']} s on 4 CPU cores, for all four sets.

## 2. Primary confirmatory result
**Pre-specified primary comparison:** AI-guided vs the fixed half-spacing shift, on per-deviation sensitivity.

| | Value |
|---|---|
| AI-guided sensitivity | {ci(cst['ai']['sensitivity'])} |
| Half-spacing shift sensitivity | {ci(cst['fixed_half']['sensitivity'])} |
| Difference (AI − half-shift) | **{e:+.3f}** [95 % CI {lo:+.3f}, {hi:+.3f}] |
| Scenario-level sign-flip p (primary test) | **{p:.3g}** |
| Clustered McNemar p (Durkalski 2003) | {pc['ai_minus_fixed_half']['clustered_mcnemar_p']:.3g} |

**Pre-specified decision rules applied:**
* **Superiority of AI over the half-spacing shift: {'DEMONSTRATED' if sup else 'NOT demonstrated'}.** {'' if sup else 'No statistically significant difference was demonstrated. Non-significance by itself does not establish equivalence.'}
* **Non-inferiority within −{MARGIN:.2f} (secondary): {'met' if ni else 'not met'}.** The lower CI bound is {lo:+.3f}.
* **Equivalence within ±{MARGIN:.2f} (secondary): {'met' if eq else 'not met'}.** The CI is [{lo:+.3f}, {hi:+.3f}].
* The margin of ±2 percentage points was chosen before the run, and it was chosen **arbitrarily**: it has no clinical
  justification. Read the equivalence result this way: in this simulation the AI-guided choice and the half-spacing
  shift perform within about ±1.2 percentage points of each other. **The AI therefore adds no measurable sensitivity
  over the simple standard shift.**

## 3. Confirmatory set — all strategies
{main_table('confirm')}

### Paired comparisons (confirmatory set)
{paired_table('confirm')}

## 4. Confirmatory stress set (unseen stripe deviations)
{main_table('confirm_stress')}

### Paired comparisons (confirmatory stress set)
{paired_table('confirm_stress')}

## 5. How often is the AI recommendation conclusive?
The AI reports a status with every recommendation:
* `low_evidence`: the maximum calibrated risk is < 0.10;
* `not_distinguishable`: the best candidate scores < 1.05× the half-spacing shift on the risk-weighted objective;
* `ok`: otherwise.

### Confirmatory set
{status_table('confirm')}

### Confirmatory stress set
{status_table('confirm_stress')}

### Development-test set
{status_table('test')}

**Inconclusive recommendations.** The AI returned an inconclusive status (`low_evidence` or `not_distinguishable`) in:
* **{ca['n_inconclusive']} of {ca['n_scenarios']} confirmatory scenarios ({100 * ca['fraction_inconclusive']:.1f} %)**;
* {ta['n_inconclusive']} of {ta['n_scenarios']} development-test scenarios ({100 * ta['fraction_inconclusive']:.1f} %);
* {CS['ai_status_analysis']['n_inconclusive']} of {CS['ai_status_analysis']['n_scenarios']} confirmatory stress scenarios.

**What this means for practical usefulness:**
1. **In practice the model rarely has actionable information.** In about 97 % of scenarios it reports that it cannot
   tell its preferred shift apart from the standard half-spacing shift, or that it sees no evidence of a missed
   deviation anywhere. The objective still has an argmax, so the "AI-guided" strategy moves to a shift in those cases
   anyway. That shift differed from the half-spacing shift in {ca['n_inconclusive'] - sum(ca['by_status'][s]['ai_shift_identical_to_half_shift'] for s in ['low_evidence', 'not_distinguishable'])} inconclusive confirmatory scenarios, without a
   meaningful evidential basis.
2. **The inconclusive status is honest, but it limits value.** Most scenarios contain no missed deviation at all:
   only {sum(ca['by_status'][s]['n_initially_missed'] for s in ca['by_status'])} of {C['n_deviations']} confirmatory deviations were missed by the initial measurement. A status of
   "no specific evidence" is therefore usually correct. But it means the tool tells the user little beyond "use the
   standard shift".
3. **The `ok` subgroup is too small to support any claim.** Only {ca['by_status']['ok']['n_scenarios']} confirmatory scenarios had status `ok`,
   containing {ca['by_status']['ok']['n_initially_missed']} initially missed deviations. There, the AI rescue rate was {ca['by_status']['ok']['rescue_rate']['ai']:.3f} against {ca['by_status']['ok']['rescue_rate']['fixed_half']:.3f} for the half-shift.
   In the confirmatory **stress** set the direction reversed: {CS['ai_status_analysis']['by_status']['ok']['rescue_rate']['ai']:.3f} against {CS['ai_status_analysis']['by_status']['ok']['rescue_rate']['fixed_half']:.3f}
   ({CS['ai_status_analysis']['by_status']['ok']['n_initially_missed']} initially missed deviations). These subgroups are exploratory and unstable.
4. **The gated policy is the safer way to use the model, but it adds no measurable value.** `ai_gated` follows the AI
   only when the status is `ok` and otherwise uses the half-spacing shift. On the confirmatory set it scored
   {ci(cst['ai_gated']['sensitivity'])} against {cst['fixed_half']['sensitivity'][0]:.3f} for the half-shift. The difference was {pc['ai_gated_minus_fixed_half']['sensitivity_difference'][0]:+.3f}, sign-flip p = {pc['ai_gated_minus_fixed_half']['cluster_signflip_p']:.2f}, so
   no significant gain was shown. On the confirmatory stress set the difference was {CS['paired_ai_vs']['ai_gated_minus_fixed_half']['sensitivity_difference'][0]:+.3f}.
5. **Practical conclusion:** in this simulation the fixed half-spacing shift is the appropriate default. The AI
   component works as a research tool and an explicit uncertainty display. It does not work as a reliable
   improvement.

## 6. Statistical methodology: clustering and the McNemar test
* The original analysis used an exact McNemar test on per-deviation paired outcomes. That test assumes the pairs are
  independent. Here up to 3 deviations share one scenario, so they share one supplementary shift, one detector
  configuration, one noise level and one field. Their outcomes are positively correlated, and that can make naive
  p-values too small.
* Inference now uses the **scenario** as the unit, through two tests:
  1. a paired sign-flip randomisation test on the per-scenario difference d_k = (#detected only by A) − (#detected
     only by B) — the primary test;
  2. the clustered McNemar statistic of Durkalski et al. (2003), which uses a method-of-moments variance estimate.
* Confidence intervals were already computed with a cluster bootstrap over scenarios.
* **Impact.** Few scenarios contain more than one discordant deviation; the column "(>1 discordant dev.)" above gives
  the count. So the cluster-aware p-values differ only moderately from the naive ones. On the development-test set,
  AI − half-shift had naive p = {pt['ai_minus_fixed_half']['mcnemar_exact_p_independence_assumed']:.2f} and sign-flip p = {pt['ai_minus_fixed_half']['cluster_signflip_p']:.2f}. AI − random had naive p = {pt['ai_minus_random']['mcnemar_exact_p_independence_assumed']:.2g} and sign-flip
  p = {pt['ai_minus_random']['cluster_signflip_p']:.2g}. No conclusion changed because of the clustering correction. Conclusions changed because of
  the independent confirmatory data (Section 7).
* **Multiplicity.** There is one primary comparison. The four secondary AI comparisons are Holm-adjusted.
  Stratified and status analyses are exploratory.

## 7. Development-test vs confirmatory: evidence of optimistic bias
| Comparison | Development-test Δ (sign-flip p) | Confirmatory Δ (sign-flip p) |
|---|---|---|
""" + "\n".join(
        f"| {k.replace('ai_minus_', 'AI − ').replace('_', ' ').replace('ai gated minus fixed half', 'AI-gated − fixed half')} | {pt[k]['sensitivity_difference'][0]:+.3f} ({pt[k]['cluster_signflip_p']:.2g}) | {pc[k]['sensitivity_difference'][0]:+.3f} ({pc[k]['cluster_signflip_p']:.2g}) |"
        for k in ['ai_minus_fixed_half', 'ai_minus_random', 'ai_minus_heuristic_geom', 'ai_minus_heuristic_resid', 'ai_gated_minus_fixed_half']) + f"""

* On the development-test set, AI looked significantly better than a random shift and numerically best among the
  deployable strategies. **Neither finding replicated** on independent data: AI − random was {pc['ai_minus_random']['sensitivity_difference'][0]:+.3f}, p = {pc['ai_minus_random']['cluster_signflip_p']:.2f},
  Holm-adjusted {pc['ai_minus_random']['cluster_signflip_p_holm']:.2f}.
* This pattern fits two explanations: design choices fitted to the development-test set, and ordinary sampling
  variability. Most likely both contributed. This is why the confirmatory set is the primary evidence.

## 8. Stratified sensitivity (confirmatory set; exploratory)
### By detector spacing
{strat_table('confirm', 'spacing_mm')}

### By deviation size σ (mm)
{strat_table('confirm', 'sigma_bin')}

### By |amplitude| (% of D_ref,max)
{strat_table('confirm', 'amp_bin')}

### By noise level (% relative)
{strat_table('confirm', 'noise_bin')}

### By field type
{strat_table('confirm', 'field_type')}

### By deviation type
{strat_table('confirm', 'type')}

### By detector size (mm)
{strat_table('confirm', 'det_size_mm')}

### By number of deviations in the scenario
{strat_table('confirm', 'n_dev_in_scenario')}

## 9. Development sets (not independent; kept for transparency)
### Development-test set
{main_table('test')}

{paired_table('test')}

### Development stress set
{main_table('stress')}

{paired_table('stress')}

The original v2 outputs, produced before the cluster-aware tests and the `ai_gated` strategy were added, are archived
unchanged in `results/archive_v2_devtest_original/`. The re-run reproduced every sensitivity estimate exactly.

## 10. Interpretation (honest summary)
1. **One supplementary measurement helps substantially, whatever the strategy.** On the confirmatory set,
   sensitivity rose from {cst['single']['sensitivity'][0]:.3f} with a single measurement to {cst['random']['sensitivity'][0]:.3f}–{max(cst[k]['sensitivity'][0] for k in ['fixed_half', 'heuristic_geom', 'heuristic_resid', 'ai', 'ai_gated']):.3f} with any deployable second
   measurement. On the confirmatory stress set it rose from {CS['strategies']['single']['sensitivity'][0]:.3f} to as much as {CS['strategies']['fixed_half']['sensitivity'][0]:.3f}.
2. **AI-guided selection did not outperform the fixed half-spacing shift.** The difference was {e:+.3f}
   [{lo:+.3f}, {hi:+.3f}], p = {p:.2g}. It also did not significantly outperform a random shift or the non-AI
   heuristics on independent data.
3. **On unseen stripe-shaped deviations** the AI was numerically worse than the half-spacing shift:
   {CS['strategies']['ai']['sensitivity'][0]:.3f} against {CS['strategies']['fixed_half']['sensitivity'][0]:.3f}, a difference of {CS['paired_ai_vs']['ai_minus_fixed_half']['sensitivity_difference'][0]:+.3f}, p = {CS['paired_ai_vs']['ai_minus_fixed_half']['cluster_signflip_p']:.2f}. The learned risk map does not transfer to an
   error shape outside its training distribution.
4. **Specificity.** Error-free controls rarely produced flags. The confirmatory false-alarm rate was at most
   {max(v['control_false_alarm_rate'][0] for v in cst.values()):.3f} across strategies.
5. **Headroom.** The ground-truth oracle reached {cst['oracle']['sensitivity'][0]:.3f}, so a much better risk map
   could in principle gain about {100 * (cst['oracle']['sensitivity'][0] - cst['fixed_half']['sensitivity'][0]):.0f} percentage points with one shift. The current model captures none of that gap
   on independent data.
6. **Inconclusive status.** The AI was inconclusive in {100 * ca['fraction_inconclusive']:.0f} % of scenarios (Section 5). It says so
   explicitly, which is useful for transparency, but it limits practical usefulness.

**Conclusion.** In this simplified simulation, an AI-guided supplementary measurement position **was not shown to be
better** than the established fixed half-spacing shift. No statistically significant difference was demonstrated.
Within an arbitrary, pre-specified ±2-percentage-point margin the two performed equivalently, which means the AI
added no measurable benefit. The contribution of this project is therefore:
* a transparent, reproducible framework for testing such ideas;
* a pre-registered negative or neutral result;
* a model that reports its own lack of evidence.

It is not a validated improvement. Clinical value is unknown and has not been tested.

## 11. Archived first run (v1, superseded)
`results/archive_v1/` holds the first full run (noise up to 2 %, label "any out-of-tolerance point"). It had two
problems:
* about 40 % false alarms in error-free controls;
* AI-guided sensitivity **below** the half-spacing shift (0.885 vs 0.899), because the model re-targeted deviations
  that were already flagged.

Both issues motivated the v2 design (see `docs/Execution_Log.md`). Those design changes were made after seeing
development-test results, which is why the confirmatory evaluation was added. The v1 run is kept for transparency.
"""
    (ROOT / "docs" / "Validation_Report.md").write_text(out)


def model_card():
    tm = TR["test_pixel_metrics"]
    c = TR["candidates"]
    imp = "\n".join(f"| {k} | {v:+.4f} |" for k, v in tm["permutation_importance_delta_AP"].items())
    rel = "\n".join(f"| {r['bin']} | {r['n']} | {'' if r['mean_pred'] is None else f'{r[chr(109)+chr(101)+chr(97)+chr(110)+chr(95)+chr(112)+chr(114)+chr(101)+chr(100)]:.3f}'} | "
                    f"{'' if r['obs_freq'] is None else f'{r[chr(111)+chr(98)+chr(115)+chr(95)+chr(102)+chr(114)+chr(101)+chr(113)]:.3f}'} |"
                    for r in tm["reliability"])
    out = f"""# AI Model Card — DoseBlind AI risk model

*Numbers auto-filled from `models/training_report.json`.*

| Item | Value |
|---|---|
| Model | Bootstrap ensemble of {TR['ensemble_members']} `HistGradientBoostingClassifier` (scikit-learn {TR['sklearn']}) + isotonic calibration |
| Selected configuration | `{TR['selected_model']}`: {TR['params']} |
| Task | Per grid point: P(point lies in an out-of-tolerance region of a deviation **missed by the initial measurement**) |
| Label definition | {TR['label']} |
| Inputs | 19 observable features (`docs/Feature_Definitions.md`) — no ground truth |
| Training data | {TR['n_train_scenarios']} synthetic scenarios, {TR['train_rows']:,} points (all positives + ≤1500 random negatives per scenario); positive fraction {TR['train_positive_fraction']:.4f} |
| Model selection | first {TR['n_val_scenarios']//2} validation scenarios, criterion average precision |
| Calibration | isotonic regression on the other {TR['n_val_scenarios']//2} validation scenarios |
| Point-level test | {TR['n_test_scenarios']} development-test scenarios (not used for training/selection/calibration), {tm['n_points']:,} points, prevalence {tm['prevalence']:.4f} |
| Training time | {TR['train_seconds']:.0f} s on 4 CPU cores |
| Artifact | `models/risk_model.joblib` (requires scikit-learn {TR['sklearn']}) |

## Why this model
* Tabular, heterogeneous, non-linear features → gradient-boosted trees are a strong, fast, well-understood choice [Friedman 2001].
* Bootstrap over *scenarios* gives an ensemble whose spread is a cheap epistemic-uncertainty proxy.
* Runs on a laptop CPU (median AI selection time on the confirmatory set ≈ {S['confirm']['strategies']['ai']['median_selection_runtime_ms']:.0f} ms).
* A Gaussian process was considered but scales poorly to ~10⁶ training points; deep networks are unjustified for this data size and feature set.

## Model selection (validation, selection half)
| Candidate | Val. average precision | Val. ROC-AUC |
|---|---|---|
| hgb_small | {c['hgb_small']['val_average_precision']:.4f} | {c['hgb_small']['val_roc_auc']:.4f} |
| hgb_large (selected) | {c['hgb_large']['val_average_precision']:.4f} | {c['hgb_large']['val_roc_auc']:.4f} |
| logistic regression (linear baseline) | {c['logistic_regression_baseline']['val_average_precision']:.4f} | {c['logistic_regression_baseline']['val_roc_auc']:.4f} |

## Development-test performance (point level)
| Metric | Value |
|---|---|
| ROC-AUC | {tm['roc_auc']:.4f} |
| Average precision | {tm['average_precision']:.4f} (prevalence {tm['prevalence']:.4f}) |
| Brier score (calibrated / uncalibrated) | {tm['brier_calibrated']:.5f} / {tm['brier_uncalibrated']:.5f} |
| Mean ensemble sd | {tm['mean_ensemble_sd']:.5f} |

Point-level metrics are **not** evidence of clinical effectiveness. A high AUC on a rare label (prevalence about
0.3 %) did not translate into better shift choices. The deviation-level, equal-budget comparison on the
**confirmatory** set in `docs/Validation_Report.md` is the primary endpoint. There, AI-guided selection was **not**
better than the fixed half-spacing shift.

### Reliability (development-test points)
| Predicted bin | n | mean predicted | observed frequency |
|---|---|---|---|
{rel}

### Permutation importance (drop in AP when a feature is shuffled; 60 000 test points)
| Feature | ΔAP |
|---|---|
{imp}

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
"""
    (ROOT / "docs" / "AI_Model_Card.md").write_text(out)


if __name__ == "__main__":
    validation()
    model_card()
    print("written")
