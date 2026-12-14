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
T, X = S["test"]["strategies"], S["stress"]["strategies"]
PT, PX = S["test"]["paired_ai_vs"], S["stress"]["paired_ai_vs"]
TM = TR["test_pixel_metrics"]
NAMES = {"single": "Single measurement", "random": "Random shift", "fixed_half": "Fixed half-spacing shift",
         "heuristic_geom": "Geometry/gradient heuristic", "heuristic_resid": "Residual heuristic",
         "ai": "AI-guided (proposed)", "oracle": "Oracle (not deployable)"}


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
    r = ["<table><tr><th>Comparison</th><th>Δ sensitivity [95% CI]</th><th>AI only</th><th>Other only</th><th>McNemar p</th></tr>"]
    for k, v in P.items():
        d = v["sensitivity_difference"]
        r.append(f"<tr><td>AI − {NAMES[k.replace('ai_minus_', '')]}</td><td>{d[0]:+.3f} [{d[1]:+.3f}, {d[2]:+.3f}]</td>"
                 f"<td>{v['ai_only_detected']}</td><td>{v['other_only_detected']}</td><td>{v['mcnemar_exact_p']:.2g}</td></tr>")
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
    st = S["test"]["stratified_sensitivity"]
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
whole-array measurement</b> so that such deviations are more likely to be measured. In a transparent 2-D simulation
with {S['test']['n_scenarios']} held-out scenarios ({S['test']['n_deviations']} injected deviations), any supplementary measurement increased
deviation-level sensitivity from {T['single']['sensitivity'][0]:.3f} to between {T['random']['sensitivity'][0]:.3f} (random shift) and
{T['ai']['sensitivity'][0]:.3f} (AI-guided). AI-guided selection was significantly better than random shifts
(Δ = {PT['ai_minus_random']['sensitivity_difference'][0]:+.3f}, p = {PT['ai_minus_random']['mcnemar_exact_p']:.1g}) and numerically better than the
established fixed half-spacing shift (Δ = {PT['ai_minus_fixed_half']['sensitivity_difference'][0]:+.3f}, 95% CI
{PT['ai_minus_fixed_half']['sensitivity_difference'][1]:+.3f} to {PT['ai_minus_fixed_half']['sensitivity_difference'][2]:+.3f}), but this difference was
<b>not statistically significant</b>. On an out-of-distribution stress test (stripe-shaped deviations), the half-spacing shift was
numerically better ({X['fixed_half']['sensitivity'][0]:.3f} vs {X['ai']['sensitivity'][0]:.3f}). The project delivers a working simulator,
a trained and calibrated model, a fair benchmark, an interactive web application and a 43-test automated suite.</p>

<h2>2. Abstract</h2>
<p><b>Purpose:</b> To evaluate, in simulation, an AI-guided strategy that recommends a supplementary detector-array translation
to detect localised dose deviations missed by an initial planar QA measurement. <b>Methods:</b> Synthetic reference dose maps
(five field types) received hidden Gaussian hot/cold spots (σ 1.5–14 mm, 4–12 % of the reference maximum). A square detector
lattice (spacing 5/7/10 mm, sensitive area 0.8–5 mm, noise 0.3–1 %) was simulated with area averaging. A 5-member bootstrap
ensemble of gradient-boosted trees, isotonically calibrated, predicted per point the probability of an out-of-tolerance deviation
not detected by the initial measurement, using 19 observable features. A risk-weighted coverage objective ranked all feasible
array translations. Six strategies were compared under an equal budget on {S['test']['n_scenarios']} held-out and {S['stress']['n_scenarios']} stress-test
scenarios with cluster-bootstrap CIs and McNemar tests. <b>Results:</b> Sensitivity: single {ci(T['single']['sensitivity'])}; half-spacing shift
{ci(T['fixed_half']['sensitivity'])}; AI-guided {ci(T['ai']['sensitivity'])}; oracle {ci(T['oracle']['sensitivity'])}. AI vs. half-shift p =
{PT['ai_minus_fixed_half']['mcnemar_exact_p']:.2f}. <b>Conclusion:</b> Adaptive selection is feasible and at least comparable to the standard
half-spacing shift in this simulation, with an explicit uncertainty signal; a significant advantage was not shown and
generalisation to unseen error shapes was limited. Physical phantom validation is required.</p>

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
<p>Section 3 summarises the key prior work; the full review (27 references with verification status) and method limitations are in
<i>docs/Literature_Review.md</i>. The search used a web search engine and DOI resolution; full-text databases and patent databases
were not accessible, so statements about prior work are limited to titles and abstract snippets.</p>

<h2>7. Comparison with existing solutions</h2>
<table><tr><th>Approach</th><th>What it does</th><th>Relation to DoseBlind AI</th></tr>
<tr><td>Fixed shifted & merged measurements [11–13]</td><td>Second acquisition with a fixed half-spacing shift</td><td>Same physical action; we choose the shift adaptively and benchmark directly against it</td></tr>
<tr><td>ML prediction of QA outcome [8,9]</td><td>Predicts passing rate from plan features</td><td>We predict where a missed deviation may remain, to guide a measurement</td></tr>
<tr><td>Sparse-array super-resolution [17,18]</td><td>Infers fine dose from sparse data</td><td>We recommend an additional physical measurement instead of inferring values</td></tr>
<tr><td>Adaptive sensing / sensor placement [21,24–27]</td><td>Uncertainty-guided measurement choice in other domains</td><td>Transferred to a rigid planar detector lattice in QA</td></tr></table>
<p class='small'>Full matrix: docs/Novelty_and_Prior_Art_Matrix.md. We found no publication proposing a learned adaptive whole-array translation for
supplementary planar QA measurements, but because of the search limitations this does not establish novelty, and no novelty or patent claim is made.</p>

<h2>8. Proposed research contribution</h2>
<ul><li>A reproducible open simulation benchmark for supplementary-measurement strategies under an equal budget, with ground-truth isolation verified by tests.</li>
<li>A learned "missed-deviation risk" target (rather than "any deviation"), shown to matter: an earlier formulation performed worse than the half-spacing shift (Section 15).</li>
<li>A recommender that reports when its evidence is inconclusive.</li></ul>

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
<p><b>Held-out point-level performance:</b> ROC-AUC {TM['roc_auc']:.3f}, average precision {TM['average_precision']:.3f} at prevalence {TM['prevalence']:.4f},
Brier {TM['brier_calibrated']:.5f}. Point-level metrics are not evidence of clinical effectiveness.</p>
{img('results/figures/fig5_calibration_importance.png', '100%', 'Figure 1. Reliability of calibrated probabilities and permutation feature importance on held-out test points.')}

<h2>12. System architecture</h2>
{img('media/infographics/system_architecture.png', '88%', 'Figure 2. Implemented architecture. Ground truth is read only by the simulated detector (measure) and the evaluation module.')}

<h2>13. Experimental methodology</h2>
<p>Strategies (equal budget of one supplementary translation unless stated): single (1 measurement), random, fixed half-spacing
(s/2, s/2), geometry/gradient heuristic, residual heuristic (non-AI ablations sharing the AI's optimiser), AI-guided, and a ground-truth
oracle (upper bound, not deployable). Held-out test: {S['test']['n_scenarios']} scenarios ({T['ai']['n_control_scenarios']} error-free controls,
{S['test']['n_deviations']} deviations). Stress test: {S['stress']['n_scenarios']} scenarios with {S['stress']['n_deviations']} stripe-shaped deviations
(1–2 mm half-width, 15–35 mm long) never seen in training. Metrics: sensitivity, missed rate, rescue rate of initially missed
deviations, flag precision, control false-alarm rate, sampled out-of-tolerance area, extra detections per 100 supplementary measurements,
runtime. 95% CIs by percentile bootstrap over scenarios (B = {S['ci_method'].split('B=')[1].split(';')[0]}); paired comparisons by bootstrap and exact McNemar tests.</p>

<h2>14. Results</h2>
<h3>Held-out test</h3>{results_table(T)}
{img('results/figures/fig1_sensitivity.png', '100%', 'Figure 3. Deviation-level sensitivity with 95% cluster-bootstrap CIs; left held-out test, right stress test.')}
{img('results/figures/fig2_rescue_rate.png', '100%', 'Figure 4. Fraction of deviations missed by the initial measurement that one supplementary measurement detected.')}
<h3>Stress test (unseen stripe deviations)</h3>{results_table(X)}
{img('results/figures/fig3_stratified.png', '100%', 'Figure 5. Held-out sensitivity by detector spacing, deviation size and amplitude.')}
<p>Sensitivity of a single measurement fell from {sp[5.0]['det_single']:.3f} at 5 mm spacing to {sp[10.0]['det_single']:.3f} at 10 mm, and was only
{sig['1.5-2.5']['det_single']:.3f} for the smallest deviations (σ 1.5–2.5 mm), confirming the sampling problem. At 10 mm spacing AI-guided reached
{sp[10.0]['det_ai']:.3f} vs {sp[10.0]['det_fixed_half']:.3f} for the half-shift; for the smallest deviations {sig['1.5-2.5']['det_ai']:.3f} vs {sig['1.5-2.5']['det_fixed_half']:.3f}
(descriptive, no multiplicity correction).</p>
{img('results/figures/fig6_example_scenario.png', '100%', 'Figure 6. One illustrative held-out scenario, chosen because the strategies disagree (not representative).')}
{img('media/screenshots/06_lab_recommendation.png', '80%', 'Figure 7. Actual screenshot of the working application (Simulation Lab: risk map and recommendation).')}

<h2>15. Statistical analysis</h2>
<h3>Paired comparisons — held-out test</h3>{paired_table(PT)}
<h3>Paired comparisons — stress test</h3>{paired_table(PX)}
{img('results/figures/fig4_paired_differences.png', '85%', 'Figure 8. Paired differences in sensitivity (AI-guided minus alternative).')}
<p><b>Superseded first run (reported for transparency):</b> with the label "any out-of-tolerance point" and noise up to 2 %, the AI-guided
strategy reached 0.885 sensitivity vs 0.899 for the half-shift, and error-free controls produced flags in ≈ 40 % of cases. The model was
re-targeting already-flagged deviations. The label and noise range were corrected before the final run (results/archive_v1/).</p>
<p><b>Exploratory (post-hoc):</b> the AI labelled most recommendations as inconclusive (test: {T['ai']['status_counts']}). In the small subgroup
with status "ok" ({PH['test']['ok']['n_initially_missed']} initially missed deviations), rescue rates were AI {PH['test']['ok']['rescue_rate']['ai']} vs half-shift
{PH['test']['ok']['rescue_rate']['fixed_half']} — hypothesis-generating only.</p>

<h2>16. Discussion</h2>
<p>The simulation reproduces the expected physics: sparse arrays miss small deviations, especially at large pitch, and a second shifted
measurement recovers a large fraction. The established half-spacing shift is a strong baseline because, for a periodic lattice, it is the
geometrically optimal fill-in. A learned risk map can only beat it when the first measurement contains information about where a missed
deviation is — sub-threshold residuals near the deviation. Permutation importance confirms that residual-based features dominate. When such
evidence is absent (most scenarios), the AI correctly reports low evidence and behaves like a geometric choice. This explains a small average
gain that is not statistically significant with 878 deviations; a larger study, or settings with more informative first measurements, would
be needed to establish (or refute) a benefit. The stress test shows that the risk model learned features of Gaussian deviations that do not
transfer fully to elongated stripes. The ground-truth oracle (0.933) indicates headroom for better risk estimation.</p>

<h2>17. Limitations</h2>
<ul><li>Synthetic 2-D simulation; analytic fields; idealised detector response and positioning; dose-difference flagging only (no gamma).</li>
<li>Gaussian training errors; imperfect transfer to unseen shapes. Main comparison vs. half-shift not significant.</li>
<li>Detection-matching definition and parameter ranges are reasonable but arbitrary; the final test set is drawn from the same generator used during development.</li>
<li>Limited literature/patent search. No real-world, phantom or clinical validation.</li></ul>

<h2>18. Ethical and safety considerations</h2>
<p>No patient or human data were used. The system is not a medical device, does not interface with treatment or QA equipment, and must not
influence clinical decisions. A low predicted risk does not prove the absence of errors, and a supplementary measurement does not guarantee
patient safety. Only measured flags are reported as findings. AI assistance in development is disclosed; third-party licenses are listed.</p>

<h2>19. Future clinical validation plan</h2>
<ol><li>Phantom study: real array, deliberately introduced known errors (MLC offsets, small-field output errors), compare AI vs. half-shift under equal time budgets.</li>
<li>Detector-specific modelling (true geometry, response, noise, positioning uncertainty) and MLC-type error models in training.</li>
<li>Retrospective analysis of de-identified clinical QA measurements under institutional approval.</li>
<li>Prospective observational study; human-factors evaluation with physicists.</li>
<li>Quality-management and regulatory assessment before any clinical deployment.</li></ol>

<h2>20. Conclusion</h2>
<p>DoseBlind AI demonstrates a complete, reproducible pipeline for AI-guided supplementary detector-array measurements. In simulation, the
approach significantly outperforms random shifts, is at least comparable to the standard half-spacing shift, and communicates its own
uncertainty; it did not show a statistically significant advantage over the half-spacing shift and generalised imperfectly to an unseen error
shape. These honest findings define the next step: physical phantom validation.</p>

<h2>21. Reproducibility</h2>
<p class='small'>Python {TR['python']}, scikit-learn {TR['sklearn']}, NumPy {TR['numpy']}. Commands: <code>python -m experiments.train_model</code>,
<code>python -m experiments.run_experiments</code>, <code>python -m experiments.make_figures</code>, <code>python -m pytest</code> (43 tests passed).
All seeds fixed; configuration in configs/experiment.json and results/experiment_config.json.</p>

<h2>22. References</h2>
<p class='small'>Verification status of each reference is given in docs/Literature_Review.md (DOI resolution or search-engine confirmation on 2026-12-14; full texts not read).</p>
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
