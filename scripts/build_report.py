"""Build submission/DoseBlind_AI_Technical_Report.pdf (+ editable .html) from results files.

Usage: CHROME_PATH=/opt/pw-browsers/chromium python scripts/build_report.py
"""
import base64
import json
import os
import pathlib

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
S = json.loads((ROOT / "results" / "summary_metrics.json").read_text())
TR = json.loads((ROOT / "models" / "training_report.json").read_text())
PH = json.loads((ROOT / "results" / "posthoc_status_subgroups.json").read_text())
T, X = S["test"]["strategies"], S["stress"]["strategies"]          # development sets (not independent)
PT, PX = S["test"]["paired_ai_vs"], S["stress"]["paired_ai_vs"]
C, CS = S["confirm"]["strategies"], S["confirm_stress"]["strategies"]  # confirmatory sets (primary)
PC, PCS = S["confirm"]["paired_ai_vs"], S["confirm_stress"]["paired_ai_vs"]
CA, CSA, TA = S["confirm"]["ai_status_analysis"], S["confirm_stress"]["ai_status_analysis"], S["test"]["ai_status_analysis"]
N_TESTS = 45
TM = TR["test_pixel_metrics"]
NAMES = {"single": "Single measurement", "random": "Random shift", "fixed_half": "Fixed half-spacing shift",
         "heuristic_geom": "Geometry/gradient heuristic", "heuristic_resid": "Residual heuristic",
         "ai": "AI-guided (proposed)", "ai_gated": "AI-gated policy", "oracle": "Oracle (not deployable)"}


def img(path, width="100%", cap=""):
    b = base64.b64encode((ROOT / path).read_bytes()).decode()
    return (f"<figure><img src='data:image/png;base64,{b}' style='width:{width}'>"
            f"<figcaption>{cap}</figcaption></figure>")


def ci(v):
    return f"{v[0]:.3f} [{v[1]:.3f}, {v[2]:.3f}]"


def results_table(St):
    r = ["<table><tr><th>Strategy</th><th>Meas.</th><th>Sensitivity</th><th>Rescue of initially missed</th>"
         "<th>Flag precision</th><th>Control false-alarm rate</th><th>Extra detections /100</th></tr>"]
    for k, n in NAMES.items():
        v = St[k]
        r.append(f"<tr{' class=hl' if k == 'ai' else ''}><td>{n}</td><td>{v['measurements_per_scenario']}</td><td>{ci(v['sensitivity'])}</td>"
                 f"<td>{'–' if k == 'single' else ci(v['rescue_rate_of_initially_missed'])}</td><td>{ci(v['flag_precision'])}</td>"
                 f"<td>{ci(v['control_false_alarm_rate'])}</td><td>{v['extra_deviations_detected_per_100_supplementary_measurements']:.1f}</td></tr>")
    return "".join(r) + "</table>"


def paired_table(P):
    r = ["<table><tr><th>Comparison</th><th>Δ sensitivity [95% CI]</th><th>First only</th><th>Second only</th>"
         "<th>Sign-flip p (scenario)</th><th>Clustered McNemar p</th><th>Holm p</th><th>Naive McNemar p*</th></tr>"]
    for k, v in P.items():
        a, b = k.split("_minus_")
        d = v["sensitivity_difference"]
        holm = v.get("cluster_signflip_p_holm")
        mc = v.get("mcnemar_exact_p_independence_assumed")
        r.append(f"<tr><td>{NAMES[a].split(' (')[0]} − {NAMES[b].split(' (')[0]}</td><td>{d[0]:+.3f} [{d[1]:+.3f}, {d[2]:+.3f}]</td>"
                 f"<td>{v.get('ai_only_detected', v.get('ai_gated_only_detected'))}</td><td>{v['other_only_detected']}</td>"
                 f"<td><b>{v['cluster_signflip_p']:.2g}</b></td><td>{v['clustered_mcnemar_p']:.2g}</td>"
                 f"<td>{'–' if holm is None else f'{holm:.2g}'}</td><td>{'–' if mc is None else f'{mc:.2g}'}</td></tr>")
    return "".join(r) + "</table><p class='small'>* Assumes independent pairs; violated because deviations in a scenario share one shift. Reference only.</p>"


def status_table(A):
    r = ["<table><tr><th>AI status</th><th>Scenarios</th><th>AI shift = half-shift</th><th>Initially missed dev.</th>"
         "<th>Rescue: half-shift</th><th>Rescue: AI</th><th>Rescue: oracle</th></tr>"]
    f = lambda x: "–" if x is None else f"{x:.3f}"
    for k in ["ok", "not_distinguishable", "low_evidence"]:
        v = A["by_status"][k]
        r.append(f"<tr><td>{k}</td><td>{v['n_scenarios']} ({100 * v['fraction_of_scenarios']:.1f} %)</td><td>{v['ai_shift_identical_to_half_shift']}</td>"
                 f"<td>{v['n_initially_missed']}</td><td>{f(v['rescue_rate']['fixed_half'])}</td><td>{f(v['rescue_rate']['ai'])}</td><td>{f(v['rescue_rate']['oracle'])}</td></tr>")
    return "".join(r) + "</table>"


def refs():
    txt = (ROOT / "docs" / "Literature_Review.md").read_text().split("## References")[1].strip().splitlines()
    items = [l.split(". ", 1)[1] for l in txt if l[:1].isdigit()]
    return "<ol class='refs'>" + "".join(f"<li>{i}</li>" for i in items) + "</ol>"


CSS = """
@page { size: A4; margin: 18mm 17mm 18mm 17mm; }
body { font-family: 'Inter', sans-serif; font-size: 10.3pt; line-height: 1.5; color: #0F172A; }
h1 { font-size: 22pt; color: #0B1426; margin: 0 0 6px 0; }
h2 { font-size: 14pt; color: #0E7490; border-bottom: 2px solid #22D3EE; padding-bottom: 3px; margin-top: 22px; page-break-after: avoid; }
h3 { font-size: 11.5pt; color: #0B1426; margin-bottom: 4px; page-break-after: avoid; }
table { border-collapse: collapse; width: 100%; font-size: 8.6pt; margin: 8px 0 12px; page-break-inside: avoid; }
th { background: #0B1426; color: #E2E8F0; padding: 5px; text-align: left; }
td { border-bottom: 1px solid #CBD5E1; padding: 4px 5px; }
tr.hl td { background: #E0F7FA; font-weight: 600; }
figure { margin: 10px 0; page-break-inside: avoid; text-align: center; }
figcaption { font-size: 8.6pt; color: #475569; margin-top: 4px; text-align: left; }
.eq { font-family: 'DejaVu Serif', serif; background: #F1F5F9; border-left: 3px solid #22D3EE; padding: 6px 10px; margin: 6px 0; font-size: 10pt; }
.box { background: #FFF7ED; border-left: 4px solid #F59E0B; padding: 8px 12px; margin: 10px 0; }
.note { background: #ECFEFF; border-left: 4px solid #06B6D4; padding: 8px 12px; margin: 10px 0; }
.cover { height: 255mm; display: flex; flex-direction: column; justify-content: center; page-break-after: always;
         background: #0B1426; color: #E2E8F0; margin: -18mm -17mm; padding: 0 22mm; }
.cover h1 { color: #F0FDFF; font-size: 25pt; line-height: 1.25; }
.refs li { font-size: 8.6pt; margin-bottom: 3px; word-break: break-word; }
.small { font-size: 8.8pt; color: #475569; }
"""


def html():
    logo = base64.b64encode((ROOT / "media/logo/doseblind_logo_horizontal.png").read_bytes()).decode()
    st = S["confirm"]["stratified_sensitivity"]
    pr = PC["ai_minus_fixed_half"]["sensitivity_difference"]
    pp = PC["ai_minus_fixed_half"]["cluster_signflip_p"]
    sig = {r["sigma_bin"]: r for r in st["sigma_bin"]}
    sp = {r["spacing_mm"]: r for r in st["spacing_mm"]}
    return f"""<html><head><meta charset='utf-8'><title>DoseBlind AI Technical Report</title><style>{CSS}</style></head><body>
<div class='cover'>
<img src='data:image/png;base64,{logo}' style='width:115mm;margin-bottom:18mm'>
<h1>DoseBlind AI: An AI-Guided Adaptive Measurement Strategy for Identifying Potentially Missed Dose Deviations in Radiotherapy Quality Assurance</h1>
<p style='font-size:12.5pt;color:#22D3EE;margin-top:10mm'>Detect the unseen. Measure with confidence.</p>
<p style='font-size:10.5pt;color:#94A3B8;margin-top:14mm'>Technical report · STEM for Tomorrow 2026 (Devpost) submission · December 2026<br>
Simulation-based research prototype. Synthetic data only. Not a medical device; not clinically validated.<br>
Developed with the assistance of an AI coding assistant (Claude). Code, data and figures are reproducible from the accompanying repository.</p>
</div>

<h2>1. Executive summary</h2>
<p>Two-dimensional detector arrays sample a planned dose distribution at discrete points a few millimetres apart, and each
detector averages over its sensitive area. Localised dose deviations falling between detectors can therefore remain
undetected. DoseBlind AI investigates whether a trained model can choose <b>where to place one supplementary
whole-array measurement</b> so that such deviations are more likely to be measured. The model, code and analysis plan were
frozen and a confirmatory protocol was committed before any confirmatory data were generated. On that pre-registered,
independent set of {S['confirm']['n_scenarios']} simulated scenarios ({S['confirm']['n_deviations']} injected deviations), the results were:</p>
<ul><li>Any supplementary measurement increased deviation-level sensitivity, from {C['single']['sensitivity'][0]:.3f} to about 0.90.</li>
<li><b>AI-guided selection was not better than the established fixed half-spacing shift:</b> {C['ai']['sensitivity'][0]:.3f} vs
{C['fixed_half']['sensitivity'][0]:.3f}, Δ = {pr[0]:+.3f} (95% CI {pr[1]:+.3f} to {pr[2]:+.3f}), scenario-level p = {pp:.2g}.
No statistically significant difference was demonstrated. The CI lies within a pre-specified but arbitrary ±2-point margin,
meaning the AI added no measurable benefit.</li>
<li>The AI reported an inconclusive status in {CA['n_inconclusive']} of {CA['n_scenarios']} scenarios.</li>
<li>An apparent advantage over random shifts on an earlier, non-independent development-test set did not replicate.</li>
<li>On unseen stripe-shaped deviations the half-spacing shift was numerically better ({CS['fixed_half']['sensitivity'][0]:.3f} vs {CS['ai']['sensitivity'][0]:.3f}).</li></ul>
<p>The project delivers a working simulator, a trained and calibrated model, a fair pre-registered benchmark with
cluster-aware statistics, an interactive web application, a {N_TESTS}-test automated suite, and an honest null result.</p>

<h2>2. Abstract</h2>
<p><b>Purpose:</b> To evaluate, in simulation, an AI-guided strategy that recommends a supplementary detector-array translation
to detect localised dose deviations missed by an initial planar QA measurement.</p>
<p><b>Methods:</b> Synthetic reference dose maps (five field types) received hidden Gaussian hot and cold spots (σ 1.5–14 mm,
4–12 % of the reference maximum). A square detector lattice was simulated with area averaging (spacing 5, 7 or 10 mm; sensitive
area 0.8–5 mm; noise 0.3–1 %). A 5-member bootstrap ensemble of gradient-boosted trees, isotonically calibrated, predicted per point
the probability of an out-of-tolerance deviation not detected by the initial measurement, using 19 observable features. A
risk-weighted coverage objective ranked all feasible array translations. Seven strategies were compared under an equal budget.
After the design had been revised on a development-test set, the frozen system was evaluated once on pre-registered confirmatory
sets: {S['confirm']['n_scenarios']} scenarios plus {S['confirm_stress']['n_scenarios']} stress scenarios with unseen stripe deviations. Analysis used
scenario-level sign-flip and clustered McNemar tests and cluster-bootstrap CIs.</p>
<p><b>Results:</b> Sensitivity was: single {ci(C['single']['sensitivity'])}; half-spacing shift {ci(C['fixed_half']['sensitivity'])};
AI-guided {ci(C['ai']['sensitivity'])}; oracle {ci(C['oracle']['sensitivity'])}. AI vs. half-shift: Δ {pr[0]:+.3f} [{pr[1]:+.3f}, {pr[2]:+.3f}],
p = {pp:.2g}. AI vs. random: Δ {PC['ai_minus_random']['sensitivity_difference'][0]:+.3f}, p = {PC['ai_minus_random']['cluster_signflip_p']:.2f}. The AI was
inconclusive in {100 * CA['fraction_inconclusive']:.0f} % of scenarios.</p>
<p><b>Conclusion:</b> In this simulation, AI-guided selection was not shown to improve on the standard half-spacing shift. Its
practical usefulness is limited because it rarely has actionable evidence. The main contributions are a reproducible evaluation
framework and a transparent null result. Physical validation would only be justified after a better risk signal is found.</p>

<h2>3. Introduction</h2>
<p>Measurement-based patient-specific QA compares a measured dose distribution with the planned one using dose-difference and
distance-to-agreement criteria such as the gamma index [2], with tolerance and action limits recommended by AAPM TG-218 [1].
2-D diode and ionisation-chamber arrays are widely used for this purpose [5,6]. Their finite detector spacing and size limit
spatial resolution, and several studies have examined merging a second, shifted acquisition to double sampling density
[11–13] and the dependence of QA metrics on detector resolution [15,16]. In parallel, passing rates have been shown to have limited
sensitivity to clinically relevant errors [3,4]. Machine learning in QA has mostly predicted passing rates [8,9], and recent
abstracts reconstruct super-resolved dose from sparse arrays [17,18]. We study a complementary question: <i>given one extra
physical measurement, where should the array go?</i></p>

<h2>4. Clinical and scientific background</h2>
<p>A detector reading approximates the integral of dose over its sensitive area. For a localised Gaussian deviation of width σ and
amplitude A, the measured excess falls below the action threshold τ when the detector centre lies farther than
r = σ·√(2 ln(A/τ)) from the deviation centre (ignoring area averaging and noise). For σ = 2 mm, A = 6 % and τ = 3 % this gives r ≈ 2.4 mm,
much smaller than a 7–10 mm pitch, so most such deviations can be missed by a single lattice position. A rigid translation of the
array moves every detector simultaneously; the half-spacing diagonal shift maximises the purely geometric fill-in, but it ignores
where deviations are actually likely given the plan and the first measurement.</p>

<h2>5. Problem statement</h2>
<p>Given the reference dose, the detector geometry and the residuals of an initial array measurement, select one translation
t from a feasible set C to maximise the probability that a hidden out-of-tolerance deviation, missed by the initial measurement,
is flagged by the supplementary measurement — without access to the delivered dose.</p>

<h2>6. Literature review</h2>
<p>Section 3 summarises the key prior work; the full review (30 references with verification status) and method limitations are in
<i>docs/Literature_Review.md</i>. The search used a web search engine and DOI resolution; full-text databases and patent databases
were not accessible, so statements about prior work are limited to titles and abstract snippets.</p>

<h2>7. Comparison with existing solutions</h2>
<table><tr><th>Approach</th><th>What it does</th><th>Relation to DoseBlind AI</th></tr>
<tr><td>Fixed shifted & merged measurements [11–13]</td><td>Second acquisition with a fixed half-spacing shift</td><td>Same physical action; we choose the shift adaptively and benchmark directly against it</td></tr>
<tr><td>ML prediction of QA outcome [8,9]</td><td>Predicts passing rate from plan features</td><td>We predict where a missed deviation may remain, to guide a measurement</td></tr>
<tr><td>Sparse-array super-resolution [17,18]</td><td>Infers fine dose from sparse data</td><td>We recommend an additional physical measurement instead of inferring values</td></tr>
<tr><td>Adaptive sensing / sensor placement [21,24–27]</td><td>Uncertainty-guided measurement choice in other domains</td><td>Transferred to a rigid planar detector lattice in QA</td></tr></table>
<p class='small'>Full matrix: docs/Novelty_and_Prior_Art_Matrix.md. Within the searched sources we did not find a learned adaptive whole-array
translation for supplementary planar QA measurements. The search had no full-text, bibliographic-database or patent-database access, and
close prior art exists, including a university technology-licensing listing for neural reconstruction from sparse measurements [30].
This does not establish novelty, and no novelty or patent claim is made.</p>

<h2>8. Proposed research contribution</h2>
<ul><li>A reproducible open simulation benchmark for supplementary-measurement strategies under an equal budget, with ground-truth isolation verified by tests.</li>
<li>A learned "missed-deviation risk" target (rather than "any deviation"), shown to matter: an earlier formulation performed worse than the half-spacing shift (Section 15).</li>
<li>A recommender that reports when its evidence is inconclusive.</li>
<li>A pre-registered confirmatory evaluation with cluster-aware statistics. It showed that apparent development-set gains did not
replicate. This is a methodological lesson for ML-for-QA studies.</li></ul>

<h2>9. Research objectives</h2>
<ol><li>Build a transparent simulator of planar array QA with hidden deviations.</li>
<li>Train a calibrated model that estimates missed-deviation risk from observable data only.</li>
<li>Compare AI-guided, random, fixed half-spacing and non-AI heuristic translations under equal budgets, with statistics.</li>
<li>Test generalisation on an unseen deviation shape and report limitations transparently.</li></ol>

<h2>10. Mathematical simulation model</h2>
<p>Coordinates x = (x, y) in mm on a 121 × 121 grid (1 mm), dose in % of the reference maximum.</p>
<div class='eq'>E(u; σ<sub>p</sub>) = ½ [1 − erf(u / (√2 σ<sub>p</sub>))] &nbsp;&nbsp; (penumbra edge, σ<sub>p</sub> = 3 mm)</div>
<div class='eq'>D<sub>del</sub>(x) = max(0, D<sub>ref</sub>(x) + Σ<sub>j</sub> A<sub>j</sub> exp(−‖x − x<sub>j</sub>‖² / 2σ<sub>j</sub>²))</div>
<div class='eq'>M<sub>k</sub> = (1/a²) ∫<sub>S<sub>a</sub>(p<sub>k</sub>+t)</sub> D<sub>del</sub>(x) dx + ε<sub>k</sub>, &nbsp; ε<sub>k</sub> ~ N(0, (ε<sub>rel</sub> M)² + ε<sub>abs</sub>²); &nbsp; E<sub>k</sub> = same operator on D<sub>ref</sub></div>
<div class='eq'>Flag: |M<sub>k</sub> − E<sub>k</sub>| ≥ τ = 3 % and E<sub>k</sub> ≥ 10 %</div>
<p>Reference fields: rectangular (with mild horn), circular, wedged (0.6–1.2 %/mm), multi-region (3–4 summed segments) and concave
high-gradient. Detector lattice: square, pitch s ∈ {{5, 7, 10}} mm, side a ∈ {{0.8, 2.5, 5}} mm (a ≤ s/1.4), extent 100 mm.
Area averaging uses ⌈a/0.25 mm⌉² sub-samples with bilinear interpolation, exact for linear fields (unit-tested). All parameters
are illustrative simulation settings, not vendor specifications (docs/Scientific_Assumptions.md).</p>
<p><b>Concepts distinguished:</b> geometric under-sampling g(x) (distance to the nearest detector); predicted missed-deviation risk p(x);
model uncertainty u(x) (ensemble sd); actual simulated deviation δ(x) = D<sub>del</sub> − D<sub>ref</sub> (ground truth only); confirmed finding (a flag).</p>
<p><b>Detection matching:</b> deviation j is detected if a flag with the same sign lies within a/2 + 1 mm of its footprint {{x : |d<sub>j</sub>(x)| ≥ τ/2}}.
Unattributed flags are false flags.</p>

<h2>11. AI methodology</h2>
<p><b>Label:</b> Y(x) = 1 if x lies in an out-of-tolerance region (|d<sub>j</sub>| ≥ τ) of a deviation j <i>not detected</i> by the initial measurement.
<b>Features (19):</b> distance to nearest detector (absolute and relative), reference dose, gradient, curvature, residual and noise-normalised
residual of the nearest detector, inverse-distance-weighted residual of the 4 nearest, max/sd of nearby residuals, local flag count and
array configuration. <b>Model:</b> 5 HistGradientBoosting classifiers trained on scenario-level bootstrap resamples; mean probability
calibrated by isotonic regression [22]; sd across members as an uncertainty proxy. <b>Data:</b> {TR['n_train_scenarios']} training scenarios
({TR['train_rows']:,} points, all positives plus ≤ 1500 negatives per scenario), {TR['n_val_scenarios']} validation scenarios split into a model-selection
half and a calibration half. Candidate models: two tree configurations and a logistic-regression baseline (validation AP
{TR['candidates']['hgb_small']['val_average_precision']:.3f}, {TR['candidates']['hgb_large']['val_average_precision']:.3f} and
{TR['candidates']['logistic_regression_baseline']['val_average_precision']:.3f}); the larger tree ensemble was selected.</p>
<p><b>Selection objective:</b> J(t) = Σ<sub>x</sub> w(x) K<sub>t</sub>(x), K<sub>t</sub>(x) = exp(−d<sub>t</sub>(x)²/2ρ²), ρ = 2 mm + a/2, over all t on a 1 mm grid in
[0, s)² \\ {{0}}. For AI, w = p + 0.01·g/s (the geometric term only breaks ties). Status <i>low_evidence</i> if max p &lt; 0.10;
<i>not_distinguishable</i> if J(t*)/J(half-shift) &lt; 1.05.</p>
<p><b>Point-level performance (development-test points, never used for fitting, selection or calibration):</b> ROC-AUC {TM['roc_auc']:.3f}, average precision {TM['average_precision']:.3f} at prevalence {TM['prevalence']:.4f},
Brier {TM['brier_calibrated']:.5f}. Point-level metrics are not evidence of clinical effectiveness. Good point-level discrimination did not
translate into better shift decisions (Section 14).</p>
{img('results/figures/fig5_calibration_importance.png', '100%', 'Figure 1. Reliability of calibrated probabilities and permutation feature importance on development-test points.')}

<h2>12. System architecture</h2>
{img('media/infographics/system_architecture.png', '88%', 'Figure 2. Implemented architecture. Ground truth is read only by the simulated detector (measure) and the evaluation module.')}

<h2>13. Experimental methodology</h2>
<p><b>Strategies.</b> All use an equal budget of one supplementary translation unless stated:</p>
<ul><li>single (1 measurement only);</li>
<li>random;</li>
<li>fixed half-spacing shift (s/2, s/2);</li>
<li>geometry/gradient heuristic and residual heuristic: non-AI ablations that share the AI's optimiser;</li>
<li>AI-guided;</li>
<li>AI-gated: the AI shift only if its status is "ok", otherwise the half-spacing shift;</li>
<li>ground-truth oracle: an upper bound, not deployable.</li></ul>
<p><b>Data sets and independence.</b></p>
<ul><li><b>Development-test</b> ({S['test']['n_scenarios']} scenarios) and <b>development stress</b> ({S['stress']['n_scenarios']}): these were
evaluated in a failed first run, and the label definition, noise range and a tie-breaker weight were then revised. They are
therefore <b>not independent</b> of design decisions.</li>
<li><b>Confirmatory</b> ({S['confirm']['n_scenarios']} scenarios, {C['ai']['n_control_scenarios']} error-free controls,
{S['confirm']['n_deviations']} deviations) and <b>confirmatory stress</b> ({S['confirm_stress']['n_scenarios']} scenarios, {S['confirm_stress']['n_deviations']}
stripe-shaped deviations, 1–2 mm half-width and 15–35 mm long, never seen in training).</li></ul>
<p><b>Pre-registration.</b> Before the confirmatory data were generated, the model file and configuration were frozen (SHA-256) and the
protocol was committed to git (docs/Confirmatory_Protocol.md). The protocol fixed the primary endpoint and test, the margins and Holm
adjustment, and the confirmatory sets were evaluated once.</p>
<p><b>Metrics.</b> Sensitivity, missed rate, rescue rate of initially missed deviations, flag precision, control false-alarm rate,
sampled out-of-tolerance area, extra detections per 100 supplementary measurements, and runtime.</p>
<p><b>Statistics.</b> 95% CIs by percentile bootstrap over scenarios (B = 2000).</p>
<ul><li>Deviations in one scenario share one shift, detector, noise level and field, so paired per-deviation outcomes are clustered.</li>
<li>The primary test is therefore a scenario-level paired sign-flip randomisation test, supported by the clustered McNemar test of
Durkalski et al. [28].</li>
<li>The naive exact McNemar test is shown for reference only.</li>
<li>Secondary comparisons are Holm-adjusted.</li></ul>

<h2>14. Results</h2>
<h3>Primary: confirmatory set (independent, pre-registered)</h3>{results_table(C)}
<div class='box'><b>Primary comparison (AI − half-spacing shift):</b> Δ = {pr[0]:+.3f}, 95% CI [{pr[1]:+.3f}, {pr[2]:+.3f}], sign-flip p = {pp:.2g},
clustered McNemar p = {PC['ai_minus_fixed_half']['clustered_mcnemar_p']:.2g}.
<ul><li><b>Superiority: not demonstrated.</b> Non-significance alone does not establish equivalence.</li>
<li>Pre-specified secondary rule: the whole CI lies within ±0.02, so the strategies are equivalent within this arbitrary margin.</li>
<li>Interpretation: the AI added no measurable benefit over the simple standard method.</li></ul></div>
{img('results/figures/fig1_sensitivity.png', '100%', 'Figure 3. Deviation-level sensitivity with 95% cluster-bootstrap CIs; left confirmatory set, right confirmatory stress set.')}
{img('results/figures/fig2_rescue_rate.png', '100%', 'Figure 4. Fraction of deviations missed by the initial measurement that one supplementary measurement detected (confirmatory sets).')}
<h3>Confirmatory stress set (unseen stripe deviations)</h3>{results_table(CS)}
{img('results/figures/fig3_stratified.png', '100%', 'Figure 5. Confirmatory-set sensitivity by detector spacing, deviation size and amplitude (exploratory).')}
<p>Sensitivity of a single measurement fell from {sp[5.0]['det_single']:.3f} at 5 mm spacing to {sp[10.0]['det_single']:.3f} at 10 mm, and was only
{sig['1.5-2.5']['det_single']:.3f} for the smallest deviations (σ 1.5–2.5 mm), confirming the sampling problem. At 10 mm spacing AI-guided reached
{sp[10.0]['det_ai']:.3f} vs {sp[10.0]['det_fixed_half']:.3f} for the half-shift; for the smallest deviations {sig['1.5-2.5']['det_ai']:.3f} vs {sig['1.5-2.5']['det_fixed_half']:.3f}
(descriptive, no multiplicity correction).</p>
<h3>How often was the AI conclusive?</h3>{status_table(CA)}
{img('results/figures/fig7_ai_status.png', '100%', 'Figure 6. AI recommendation status on all four data sets, and rescue rate by status on the confirmatory set (exploratory).')}
<p>The AI was inconclusive in {CA['n_inconclusive']}/{CA['n_scenarios']} confirmatory scenarios ({100 * CA['fraction_inconclusive']:.1f} %),
{TA['n_inconclusive']}/{TA['n_scenarios']} development-test scenarios and {CSA['n_inconclusive']}/{CSA['n_scenarios']} confirmatory stress scenarios.</p>
<ul><li>In the {CA['by_status']['ok']['n_scenarios']} "ok" confirmatory scenarios, the AI rescued {CA['by_status']['ok']['rescue_rate']['ai']:.2f} of
{CA['by_status']['ok']['n_initially_missed']} initially missed deviations vs {CA['by_status']['ok']['rescue_rate']['fixed_half']:.2f} for the half-shift.</li>
<li>In the stress set's "ok" subgroup the direction reversed ({CSA['by_status']['ok']['rescue_rate']['ai']:.2f} vs {CSA['by_status']['ok']['rescue_rate']['fixed_half']:.2f}).</li>
<li>The conservative AI-gated policy reached {C['ai_gated']['sensitivity'][0]:.3f} vs {C['fixed_half']['sensitivity'][0]:.3f}
(Δ {PC['ai_gated_minus_fixed_half']['sensitivity_difference'][0]:+.3f}, p = {PC['ai_gated_minus_fixed_half']['cluster_signflip_p']:.2f}).</li></ul>
{img('results/figures/fig6_example_scenario.png', '100%', 'Figure 7. One illustrative development-test scenario, chosen because the strategies disagree (not representative).')}
{img('media/screenshots/06_lab_recommendation.png', '80%', 'Figure 8. Actual screenshot of the working application (Simulation Lab: risk map and recommendation).')}

<h2>15. Statistical analysis</h2>
<h3>Paired comparisons — confirmatory set</h3>{paired_table(PC)}
<h3>Paired comparisons — confirmatory stress set</h3>{paired_table(PCS)}
{img('results/figures/fig4_paired_differences.png', '92%', 'Figure 9. Paired differences in sensitivity with scenario-level p-values. Dark: confirmatory sets; grey: development sets.')}
<h3>Clustering and the McNemar test</h3>
<p>The original analysis applied an exact McNemar test to per-deviation pairs, which assumes independence. Up to three deviations share a
scenario and therefore one supplementary shift, so their outcomes are positively correlated, and naive p-values can be too small. With
scenario-level tests the p-values changed only moderately, because few scenarios contained more than one discordant deviation. For
example, on the development-test set AI − random had naive p = {PT['ai_minus_random']['mcnemar_exact_p_independence_assumed']:.2g} and sign-flip
p = {PT['ai_minus_random']['cluster_signflip_p']:.2g}. The clustering correction did not change any conclusion; the independent data did.</p>
<h3>Development-test vs. confirmatory (optimistic bias)</h3>
<table><tr><th>Comparison</th><th>Development-test Δ (p)</th><th>Confirmatory Δ (p)</th></tr>
{''.join(f"<tr><td>{k.replace('ai_gated_minus_fixed_half', 'AI-gated − half-shift').replace('ai_minus_', 'AI − ').replace('fixed_half', 'half-shift').replace('heuristic_geom', 'geometry heuristic').replace('heuristic_resid', 'residual heuristic')}</td><td>{PT[k]['sensitivity_difference'][0]:+.3f} ({PT[k]['cluster_signflip_p']:.2g})</td><td>{PC[k]['sensitivity_difference'][0]:+.3f} ({PC[k]['cluster_signflip_p']:.2g})</td></tr>" for k in ['ai_minus_fixed_half', 'ai_minus_random', 'ai_minus_heuristic_geom', 'ai_minus_heuristic_resid', 'ai_gated_minus_fixed_half'])}</table>
<p>The development-test set suggested a significant AI advantage over random shifts and a numerically best AI strategy; neither replicated.
Development-test results were reproduced exactly when the final code was re-run, and the original outputs are archived
(results/archive_v2_devtest_original/).</p>
<p><b>Failed first run (reported for transparency):</b> with the label "any out-of-tolerance point" and noise up to 2 %, the AI-guided
strategy reached 0.885 sensitivity vs 0.899 for the half-shift, and error-free controls produced flags in about 40 % of cases. The model was
re-targeting already-flagged deviations (results/archive_v1/).</p>

<h2>16. Discussion</h2>
<p>The simulation reproduces the expected physics: sparse arrays miss small deviations, especially at large pitch, and a second shifted
measurement recovers a large fraction. The half-spacing shift is a strong baseline because, for a periodic lattice, it is the geometrically
optimal fill-in. A learned risk map can only beat it when the first measurement contains information about where a missed deviation is,
mainly sub-threshold residuals near the deviation. Residual-based features dominated the model, but such evidence was rarely present:</p>
<ul><li>in about 97 % of scenarios the model reported no usable evidence, or an advantage of less than 5 % on its own objective;</li>
<li>most scenarios contain no missed deviation at all;</li>
<li>when a deviation is missed, it usually left too little residual signal to localise.</li></ul>
<p>A good point-level discrimination (AUC {TM['roc_auc']:.2f}) on a very rare label therefore did not translate into better decisions. The
oracle ({C['oracle']['sensitivity'][0]:.3f}) shows about {100 * (C['oracle']['sensitivity'][0] - C['fixed_half']['sensitivity'][0]):.0f} points of headroom, but
that headroom requires knowing where the error is, and the observable data mostly do not reveal it.</p>
<p>The stress results show that the risk model learned features of Gaussian deviations that do not transfer to elongated stripes. The gap
between development-test and confirmatory results illustrates how re-using a test set during development inflates apparent gains, even
when the model itself never sees test data.</p>
<p><b>Practical usefulness.</b> On current evidence the fixed half-spacing shift is the appropriate default. The AI component is useful
only as a research instrument and as an explicit display of uncertainty. Its "inconclusive" status is honest, but it also means that it
rarely changes what a physicist should do.</p>

<h2>17. Limitations</h2>
<ul><li>Synthetic 2-D simulation; analytic fields; idealised detector response and positioning; dose-difference flagging only (no gamma).</li>
<li>Gaussian training errors; poor transfer to unseen shapes. No benefit over the half-spacing shift on independent data.</li>
<li>The confirmatory sets are independent of design decisions but are drawn from the same simulator. The ±2-point margin is arbitrary.</li>
<li>The detection-matching definition and parameter ranges are reasonable but arbitrary.</li>
<li>The literature and patent search was limited. There is no real-world, phantom or clinical validation.</li></ul>

<h2>18. Ethical and safety considerations</h2>
<p>No patient or human data were used. The system is not a medical device, does not interface with treatment or QA equipment, and must not
influence clinical decisions. A low predicted risk does not prove the absence of errors, and a supplementary measurement does not guarantee
patient safety. Only measured flags are reported as findings. AI assistance in development is disclosed; third-party licenses are listed.</p>

<h2>19. Future research and validation plan</h2>
<ol><li>First, in simulation: look for observable signals that can beat the half-spacing shift. Options include richer residual
patterns, plan-specific error priors (MLC models) and multi-step adaptive sequences. Any such signal should be tested with a new
pre-registered confirmatory set.</li>
<li>Only if that succeeds: a phantom study with a real array and deliberately introduced, known errors, comparing against the half-shift
under equal time budgets.</li>
<li>Detector-specific modelling: true geometry, response, noise and positioning uncertainty.</li>
<li>Retrospective analysis of de-identified clinical QA measurements under institutional approval; then a prospective study with
human-factors evaluation.</li>
<li>Quality-management and regulatory assessment before any clinical deployment.</li></ol>

<h2>20. Conclusion</h2>
<p>DoseBlind AI is a complete, reproducible pipeline for studying AI-guided supplementary detector-array measurements. In a
pre-registered, independent simulation test, AI-guided selection was <b>not shown to be better</b> than the standard half-spacing shift:
no statistically significant difference was demonstrated, and within an arbitrary ±2-point margin the two were equivalent. The AI was
inconclusive in most scenarios, and it generalised poorly to an unseen error shape. An earlier apparent advantage over random shifts came
from a non-independent test set and did not replicate. These are honest negative findings. The value of the project lies in its open
framework, its transparent methodology and the lesson that simple geometric baselines and independent evaluation matter.</p>

<h2>21. Reproducibility</h2>
<p class='small'>Python {TR['python']}, scikit-learn {TR['sklearn']}, NumPy {TR['numpy']}. Commands: <code>python -m experiments.train_model</code>,
<code>python -m experiments.run_experiments</code>, <code>python -m experiments.make_figures</code>, <code>python -m pytest</code> ({N_TESTS} tests passed). Confirmatory protocol: docs/Confirmatory_Protocol.md (committed before the confirmatory data, see git history).
All seeds fixed; configuration in configs/experiment.json and results/experiment_config.json.</p>

<h2>22. References</h2>
<p class='small'>Verification status of each reference is given in docs/Literature_Review.md (DOI resolution or search-engine confirmation, re-checked on 2026-12-14; full texts not read).</p>
{refs()}
</body></html>"""


def main():
    out_html = ROOT / "submission" / "DoseBlind_AI_Technical_Report.html"
    out_html.write_text(html())
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None)
        p = b.new_page()
        p.goto(out_html.as_uri())
        p.wait_for_timeout(800)
        p.pdf(path=str(ROOT / "submission" / "DoseBlind_AI_Technical_Report.pdf"), format="A4", print_background=True,
              display_header_footer=True, header_template="<span></span>",
              footer_template="<div style='font-size:7pt;width:100%;text-align:center;color:#64748B'>DoseBlind AI · technical report · page <span class='pageNumber'></span> / <span class='totalPages'></span></div>",
              margin={"top": "16mm", "bottom": "16mm", "left": "16mm", "right": "16mm"})
        b.close()
    print("report written")


if __name__ == "__main__":
    main()
