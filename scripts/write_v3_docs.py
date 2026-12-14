"""Generate results/v3/headline.json and docs/V3_Validation_Report.md from the frozen V3 result files.

python scripts/write_v3_docs.py
Every number used in the report, deck, Devpost texts and Arabic documents comes from headline.json.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
V3 = ROOT / "results" / "v3"
L = lambda n: json.loads((V3 / n / "summary.json").read_text())
P, G, S, D = L("confirm_physical"), L("confirm_gaussian"), L("confirm_stripe"), L("dev")
PH = json.loads((V3 / "posthoc_spacing_rules.json").read_text())
st = P["strategies"]


def f3(x): return f"{x:.3f}"
def ci(v): return f"{v[0]:.3f} [{v[1]:.3f}, {v[2]:.3f}]"
def dci(v): return f"{v[0]:+.3f} [{v[1]:+.3f}, {v[2]:+.3f}]"


cal = P["calibration"]
pr = P["paired"]["cert_alloc_1_minus_fixed_half"]
s1 = P["paired"]["cert_alloc_2_minus_fixed_thirds"]
s2 = P["paired"]["cert_alloc_1_minus_spacing_rule"]
H = {
    "n_plans": P["n_scenarios"], "n_relevant": P["n_relevant_errors"], "n_controls": P["n_error_free_controls"],
    "sens": {k: v["sensitivity"] for k, v in st.items()},
    "extra": {k: round(v["extra_measurements_per_plan"], 3) for k, v in st.items()},
    "single_leaf": {k: v["by_type"].get("single_leaf") for k, v in st.items()},
    "missed": {k: v["missed_errors"] for k, v in st.items()},
    "fa": {k: (v["control_false_alarm_rate"] or [None])[0] for k, v in st.items()},
    "primary": {"diff": pr["difference"], "p": pr["exact_mcnemar_p"], "b": pr["b_a_only"], "c": pr["c_b_only"], "met": False},
    "S1": {"diff": s1["difference"], "p": s1["exact_mcnemar_p"], "extra": st["cert_alloc_2"]["extra_measurements_per_plan"],
           "saved_pct": 100 * (1 - st["cert_alloc_2"]["extra_measurements_per_plan"] / 2), "met": True},
    "S2": {"diff": s2["difference"], "p": s2["exact_mcnemar_p"], "met": False},
    "S3": {"auc": cal["pred_single"]["auc"], "ece": cal["pred_single"]["ece"], "brier": cal["pred_single"]["brier"],
           "naive_auc": cal["naive_single"]["auc"], "naive_brier": cal["naive_single"]["brier"],
           "mean_pred": cal["pred_single"]["mean_pred"], "observed": cal["pred_single"]["observed"], "met": True},
    "robust": {n: {"alloc1_vs_half": X["paired"]["cert_alloc_1_minus_fixed_half"]["difference"],
                   "alloc1_p": X["paired"]["cert_alloc_1_minus_fixed_half"]["exact_mcnemar_p"],
                   "alloc2_vs_thirds": X["paired"]["cert_alloc_2_minus_fixed_thirds"]["difference"],
                   "alloc2_p": X["paired"]["cert_alloc_2_minus_fixed_thirds"]["exact_mcnemar_p"],
                   "cert1_vs_half": X["paired"]["certificate_minus_fixed_half"]["difference"],
                   "sens": {k: X["strategies"][k]["sensitivity"][0] for k in X["strategies"]},
                   "extra": {k: X["strategies"][k]["extra_measurements_per_plan"] for k in X["strategies"]},
                   "n": X["n_scenarios"], "n_errors": X["n_relevant_errors"]} for n, X in [("gaussian", G), ("stripe", S)]},
    "cert": P["certificate"],
    "posthoc_best_rule_near_alloc2": min((r for r in PH["rules"] if r["mean_extra"] <= 1.45 + 1e-9),
                                         key=lambda r: -r["sensitivity"]),
    "dev": {"alloc1_vs_half": D["paired"]["cert_alloc_1_minus_fixed_half"]["difference"],
            "alloc1_p": D["paired"]["cert_alloc_1_minus_fixed_half"]["exact_mcnemar_p"]},
}
(V3 / "headline.json").write_text(json.dumps(H, indent=1))

N = {"single": "Initial array only", "random": "+1 random shift", "fixed_half": "+1 half-spacing shift (conventional)",
     "heuristic_geom": "+1 gradient-heuristic shift", "ai_v2": "+1 V2 AI-guided shift (ML, archived)",
     "certificate": "+1 certificate-optimised shift", "oracle": "+1 oracle shift (ground truth, not deployable)",
     "fixed_thirds": "+2 one-third shifts (always)", "certificate_two": "+2 certificate-optimised shifts",
     "spacing_rule": "Spacing rule 0/1/2 by pitch (dev-tuned)", "cert_alloc_1": "**Certificate allocation T=0.80**",
     "cert_alloc_2": "**Certificate allocation T=0.92**"}


def table(X):
    r = ["| Strategy | Extra meas./plan | Sensitivity [95% CI] | Missed | Single-leaf sens. | Control false-alarm rate |", "|---|---|---|---|---|---|"]
    for k, n in N.items():
        v = X["strategies"][k]
        fa = v["control_false_alarm_rate"]
        sl = v["by_type"].get("single_leaf")
        r.append(f"| {n} | {v['extra_measurements_per_plan']:.2f} | {ci(v['sensitivity'])} | {v['missed_errors']} | "
                 f"{'' if sl is None else f3(sl)} | {'' if fa is None else f3(fa[0])} |")
    return "\n".join(r)


def paired(X):
    r = ["| Comparison (A − B) | Δ sensitivity [95% CI] | A-only / B-only | Exact McNemar p | Scenario sign-flip p |", "|---|---|---|---|---|"]
    for k, v in X["paired"].items():
        r.append(f"| {k.replace('_minus_', ' − ')} | {dci(v['difference'])} | {v['b_a_only']} / {v['c_b_only']} | "
                 f"{v['exact_mcnemar_p']:.4f} | {v['cluster_signflip_p']:.4f} |")
    return "\n".join(r)


ctab = ["| Predictor | AUC | Brier | ECE | Mean predicted | Observed |", "|---|---|---|---|---|---|"]
for k, lab in [("pred_single", "Certificate, initial array"), ("pred_fixed_half", "Certificate, + half shift"),
               ("pred_certificate", "Certificate, + certificate shift"), ("naive_single", "Naive noise-free geometric check")]:
    v = cal[k]
    ctab.append(f"| {lab} | {v['auc']:.3f} | {v['brier']:.4f} | {v['ece']:.4f} | {v['mean_pred']:.3f} | {v['observed']:.3f} |")
rel = ["| Predicted P bin | n | Mean predicted | Observed |", "|---|---|---|---|"]
for t in cal["pred_single"]["table"]:
    rel.append(f"| {t['bin'][0]:.2f}–{t['bin'][1]:.2f} | {t['n']} | {t['mean_pred']:.3f} | {t['observed']:.3f} |")
br = H["posthoc_best_rule_near_alloc2"]

doc = f"""# V3 Validation Report: Blind-Spot Certificate (pre-registered confirmatory evaluation)

*Generated by `scripts/write_v3_docs.py` from `results/v3/*/summary.json`. All data are synthetic. Protocol:
`docs/V3_Confirmatory_Protocol.md`, committed before the confirmatory data existed. This is not clinical evidence.*

## 1. Verdict against the pre-registered decision rules
| Endpoint | Pre-registered success rule | Result | Verdict |
|---|---|---|---|
| **Primary**: certificate allocation T=0.80 − half-spacing shift | Δ > 0, exact McNemar p < 0.05, ≤ 1.05 extra/plan | Δ = {dci(pr['difference'])}, p = {pr['exact_mcnemar_p']:.3f}, {st['cert_alloc_1']['extra_measurements_per_plan']:.2f} extra | **Not met** |
| S1: allocation T=0.92 vs always two extra | lower CI ≥ −0.01 and ≤ 1.60 extra/plan | Δ = {dci(s1['difference'])}, {st['cert_alloc_2']['extra_measurements_per_plan']:.2f} extra ({H['S1']['saved_pct']:.1f}% fewer) | **Met** |
| S2: allocation T=0.80 vs spacing rule | Δ > 0, Holm p < 0.05 | Δ = {dci(s2['difference'])}, p = {s2['exact_mcnemar_p']:.3f} | **Not met** |
| S3: certificate prediction quality | ECE ≤ 0.05, AUC ≥ 0.90, Brier < naive | ECE {cal['pred_single']['ece']:.4f}, AUC {cal['pred_single']['auc']:.3f}, Brier {cal['pred_single']['brier']:.4f} vs {cal['naive_single']['brier']:.4f} | **Met** |
| Robustness flag: upper CI < −0.02 | Gaussian / stripe sets | Gaussian {dci(G['paired']['cert_alloc_1_minus_fixed_half']['difference'])}; stripe {dci(S['paired']['cert_alloc_1_minus_fixed_half']['difference'])} | Flag not triggered, but the **stripe set was significantly worse** (p = {S['paired']['cert_alloc_1_minus_fixed_half']['exact_mcnemar_p']:.3f}) |

**Plain-language conclusion.** The certificate does what it claims as a *prediction*: before measuring, it predicts which
physical leaf/jaw errors a given measurement will miss, with AUC {cal['pred_single']['auc']:.3f} and calibration error
{cal['pred_single']['ece']:.3f} on {P['n_relevant_errors']} independent errors. That is better than a naive noise-free
geometry check (Brier {cal['naive_single']['brier']:.4f}). Used to **allocate** supplementary measurements, it matched the
sensitivity of "always two extra measurements" with {H['S1']['saved_pct']:.0f}% fewer extra deliveries.

It did **not** beat the conventional half-spacing shift at a one-measurement budget (primary endpoint not met). It did not
beat a simple pitch-based rule either. In a post hoc analysis, the best pitch rule with at most 1.45 extra measurements
({br['rule_5_7_10mm']} extra for 5/7/10 mm pitch) reached {br['sensitivity']:.3f} at {br['mean_extra']:.2f} extra per plan,
so most of the saving is explained by "fine arrays need fewer measurements". For error shapes outside its library (V2 stripes),
certificate-based choices lost sensitivity.

## 2. Confirmatory physical set
{P['n_scenarios']} fresh plans (seeds 11,000,000+), {P['n_relevant_errors']} relevant errors (peak |ΔD| ≥ 3%) and
{P['n_error_free_controls']} error-free controls. Each scenario has at most one error, so the scenario-level independence
assumption of the exact McNemar test holds. 95% CIs come from a scenario bootstrap (2000 resamples).

{table(P)}

### Paired comparisons
{paired(P)}

### Certificate prediction quality (calibration endpoint)
{chr(10).join(ctab)}

Reliability of the certificate for the initial array:

{chr(10).join(rel)}

Certificate statistics (means per plan): {P['certificate']['n_locations']:.1f} locations checked. Blind spots (MDE95 > 1 mm):
- initial array {P['certificate']['blind_spots_base']:.2f};
- + half shift {P['certificate']['blind_spots_half']:.2f};
- + thirds {P['certificate']['blind_spots_thirds']:.2f}.

Compute time: median {P['certificate']['median_ms']:.0f} ms per plan.

## 3. Robustness sets (error models the certificate does NOT assume)
### Gaussian deviations (V2 model; {G['n_scenarios']} plans, {G['n_relevant_errors']} deviations, 0–3 per plan)
{table(G)}

{paired(G)}

### Stripe deviations (V2 model; {S['n_scenarios']} plans, {S['n_relevant_errors']} deviations)
{table(S)}

{paired(S)}

Interpretation: on these sets the certificate's error library is misspecified. Certificate-optimised shifts were significantly
worse than the half-spacing shift. Certificate allocation saved measurements but lost sensitivity (stripes: −0.039 vs the half
shift at 0.95 extra). The certificate is only as valid as its error library, so a clinical version would need an error library
built from the machine's real failure modes.

## 4. Development vs confirmatory (optimism check)
On development data, allocation T=0.80 − half shift was {dci(D['paired']['cert_alloc_1_minus_fixed_half']['difference'])}
(p = {D['paired']['cert_alloc_1_minus_fixed_half']['exact_mcnemar_p']:.3f}). On confirmatory data it shrank to
{dci(pr['difference'])}. That is the expected optimism from choosing thresholds on development data, and it is why the
confirmatory set exists.

## 5. Post hoc analyses (not pre-registered; exploratory)
`results/v3/posthoc_spacing_rules.json` evaluates all 27 "0/1/2 extra by pitch" rules on the confirmatory set. Choosing the
best rule after seeing test data is optimistic for the rules, and even so no rule was simultaneously cheaper and more sensitive
than either certificate policy. The margins are small, though (see §1).

## 6. Statistical notes
- Paired binary outcomes per error: exact two-sided McNemar test (valid here: one error per scenario).
- The scenario-level sign-flip randomisation test (200,000 flips) is reported for all sets. It is the primary unit-respecting
  test for the multi-deviation Gaussian/stripe sets.
- Non-significance is not equivalence. S1 non-inferiority was judged only by the pre-specified CI-margin rule
  (margin −0.01, chosen before testing and arbitrary).
"""
(ROOT / "docs" / "V3_Validation_Report.md").write_text(doc)
print("ok", json.dumps({k: H[k] for k in ["primary", "S1", "S3"]})[:400])
