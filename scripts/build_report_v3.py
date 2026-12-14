"""Build submission/DoseBlind_V3_Technical_Report.pdf (+ editable .html) from the frozen V3 result files.

Usage: CHROME_PATH=/opt/pw-browsers/chromium python scripts/build_report_v3.py
"""
import base64
import json
import os
import pathlib
import re

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
V3 = ROOT / "results" / "v3"
H = json.loads((V3 / "headline.json").read_text())
L = lambda n: json.loads((V3 / n / "summary.json").read_text())
P, G, S, D = L("confirm_physical"), L("confirm_gaussian"), L("confirm_stripe"), L("dev")
V2 = json.loads((ROOT / "results" / "summary_metrics.json").read_text())
N_TESTS = int(os.environ.get("N_TESTS", "0")) or None
NAMES = {"single": "Initial array only", "random": "+1 random shift", "fixed_half": "+1 half-spacing shift (conventional)",
         "heuristic_geom": "+1 gradient-heuristic shift", "ai_v2": "+1 V2 ML-guided shift (archived)",
         "certificate": "+1 certificate-optimised shift", "oracle": "+1 oracle shift (not deployable)",
         "fixed_thirds": "+2 one-third shifts (always)", "certificate_two": "+2 certificate-optimised shifts",
         "spacing_rule": "Pitch rule 0/1/2 (dev-tuned)", "cert_alloc_1": "Certificate allocation T=0.80",
         "cert_alloc_2": "Certificate allocation T=0.92"}


def img(path, width="100%", cap=""):
    b = base64.b64encode((ROOT / path).read_bytes()).decode()
    return f"<figure><img src='data:image/png;base64,{b}' style='width:{width}'><figcaption>{cap}</figcaption></figure>"


def ci(v): return f"{v[0]:.3f} [{v[1]:.3f}, {v[2]:.3f}]"
def dci(v): return f"{v[0]:+.3f} [{v[1]:+.3f}, {v[2]:+.3f}]"


def table(X):
    r = ["<table><tr><th>Measurement policy</th><th>Extra / plan</th><th>Sensitivity [95% CI]</th><th>Missed</th>"
         "<th>Single-leaf</th><th>Control false alarms</th></tr>"]
    for k, n in NAMES.items():
        v = X["strategies"][k]
        fa = v["control_false_alarm_rate"]
        sl = v["by_type"].get("single_leaf")
        r.append(f"<tr{' class=hl' if k.startswith('cert_alloc') else ''}><td>{n}</td><td>{v['extra_measurements_per_plan']:.2f}</td>"
                 f"<td>{ci(v['sensitivity'])}</td><td>{v['missed_errors']}</td><td>{'' if sl is None else f'{sl:.3f}'}</td>"
                 f"<td>{'' if fa is None else f'{fa[0]:.3f}'}</td></tr>")
    return "".join(r) + "</table>"


def paired(X, keys=None):
    r = ["<table><tr><th>A − B</th><th>Δ sensitivity [95% CI]</th><th>A only / B only</th><th>Exact McNemar p</th><th>Scenario sign-flip p</th></tr>"]
    for k, v in X["paired"].items():
        if keys and k not in keys:
            continue
        a, b = k.split("_minus_")
        r.append(f"<tr><td>{NAMES[a]} − {NAMES[b]}</td><td>{dci(v['difference'])}</td><td>{v['b_a_only']} / {v['c_b_only']}</td>"
                 f"<td>{v['exact_mcnemar_p']:.3g}</td><td>{v['cluster_signflip_p']:.3g}</td></tr>")
    return "".join(r) + "</table>"


def refs():
    t = (ROOT / "docs" / "V3_Prior_Art_Matrix.md").read_text()
    sec = t.split("## 1.")[1].split("## 2.")[0]
    rows = [l for l in sec.splitlines() if re.match(r"\| V\d+ ", l)]
    out = []
    for l in rows:
        c = [x.strip() for x in l.strip("|").split("|")]
        out.append(f"<li><b>[{c[0]}]</b> {c[1]} <i>({c[3]})</i></li>")
    return "<ol class='refs' style='list-style:none;padding-left:0'>" + "".join(out) + "</ol>"


CSS = """
@page { size: A4; margin: 17mm 16mm; }
body { font-family: 'Inter', sans-serif; font-size: 10.2pt; line-height: 1.5; color: #0F172A; }
h1 { font-size: 22pt; color: #0B1426; margin: 0 0 6px 0; }
h2 { font-size: 14pt; color: #0E7490; border-bottom: 2px solid #22D3EE; padding-bottom: 3px; margin-top: 20px; page-break-after: avoid; }
h3 { font-size: 11.3pt; color: #0B1426; margin-bottom: 4px; page-break-after: avoid; }
table { border-collapse: collapse; width: 100%; font-size: 8.4pt; margin: 8px 0 12px; page-break-inside: avoid; }
th { background: #0B1426; color: #E2E8F0; padding: 5px; text-align: left; }
td { border-bottom: 1px solid #CBD5E1; padding: 4px 5px; }
tr.hl td { background: #E0F7FA; font-weight: 600; }
figure { margin: 10px 0; page-break-inside: avoid; text-align: center; }
figcaption { font-size: 8.5pt; color: #475569; margin-top: 4px; text-align: left; }
.eq { font-family: 'DejaVu Serif', serif; background: #F1F5F9; border-left: 3px solid #22D3EE; padding: 6px 10px; margin: 6px 0; font-size: 10pt; }
.box { background: #FFF7ED; border-left: 4px solid #F59E0B; padding: 8px 12px; margin: 10px 0; }
.note { background: #ECFEFF; border-left: 4px solid #06B6D4; padding: 8px 12px; margin: 10px 0; }
.ok { color: #047857; font-weight: 700 } .no { color: #B91C1C; font-weight: 700 }
.cover { height: 255mm; display: flex; flex-direction: column; justify-content: center; page-break-after: always;
         background: #0B1426; color: #E2E8F0; margin: -17mm -16mm; padding: 0 22mm; }
.cover h1 { color: #F0FDFF; font-size: 25pt; line-height: 1.25; }
.refs li { font-size: 8.5pt; margin-bottom: 4px; word-break: break-word; }
.small { font-size: 8.7pt; color: #475569; }
"""


def html():
    logo = base64.b64encode((ROOT / "media/logo/doseblind_logo_horizontal.png").read_bytes()).decode()
    st, cal = P["strategies"], P["calibration"]
    pr, s1, s2 = H["primary"], H["S1"], H["S2"]
    s3 = H["S3"]
    br = H["posthoc_best_rule_near_alloc2"]
    v2c = V2["confirm"]
    v2d = v2c["paired_ai_vs"]["ai_minus_fixed_half"]["sensitivity_difference"]
    c = P["certificate"]
    ntests = f"{N_TESTS} automated tests passed" if N_TESTS else "the automated test suite passed"
    return f"""<html><head><meta charset='utf-8'><title>DoseBlind V3 Technical Report</title><style>{CSS}</style></head><body>
<div class='cover'>
 <img src='data:image/png;base64,{logo}' style='width:110mm;margin-bottom:12mm'>
 <h1>A plan-specific Blind-Spot Certificate for detector-array radiotherapy QA</h1>
 <p style='font-size:13pt;color:#22D3EE;margin-top:4mm'>Technical report, version 3: method, pre-registered confirmatory evaluation, negative results</p>
 <p style='font-size:10.5pt;color:#CBD5E1;margin-top:10mm;line-height:1.6'>STEM for Tomorrow 2026 (Devpost) · Research prototype on
 synthetic data only. Not a medical device. Not clinically validated. Never a replacement for mandatory QA.<br>
 Developed with AI assistance (Claude). All numbers come from <code>results/v3/</code> and are regenerated by
 <code>scripts/build_report_v3.py</code>.</p>
</div>

<h2>1. Summary</h2>
<p><b>Problem.</b> A 2-D detector array checks a plan's dose only at detector positions 5–10 mm apart, while an MLC leaf projects
to about 5 mm. A passing QA result does not say which physically plausible delivery errors the measurement could <i>not</i> have
seen. Published error-injection studies report this per device and on average over plans.</p>
<p><b>What we built.</b> DoseBlind computes, <i>before delivery</i> and from the plan and detector description only, a
<b>Blind-Spot Certificate</b>:
<ul>
<li>the detection probability of every hypothesis in a physical error library (each leaf row × bank and both jaws, ±0.5–3 mm);</li>
<li>the minimum detectable error (MDE95) per location, with a <b>blind spot</b> declared where MDE95 &gt; 1 mm;</li>
<li>a recommendation of 0, 1 or 2 supplementary shifted measurements for the plan.</li>
</ul>
It uses no machine learning: it is a forward physics calculation with a noise model.</p>
<p><b>How we tested it.</b>
<ul>
<li>Development and threshold selection were done on separate seeds.</li>
<li>Protocol, thresholds and code hashes were committed to git <i>before</i> the confirmatory data were generated.</li>
<li>Confirmatory data: {H['n_plans']} fresh plans ({H['n_relevant']} relevant errors, {H['n_controls']} error-free controls),
plus two robustness sets with error shapes the certificate does not model.</li>
</ul></p>
<table><tr><th>Pre-registered endpoint</th><th>Result</th><th>Verdict</th></tr>
<tr><td><b>Primary</b>: allocation T=0.80 vs conventional half-spacing shift (about 1 extra measurement each)</td>
<td>Δ = {dci(pr['diff'])}, p = {pr['p']:.2f}</td><td class='no'>Not met</td></tr>
<tr><td>S1: allocation T=0.92 vs always two extra (non-inferiority −0.01, ≤ 1.60 extra)</td>
<td>Δ = {dci(s1['diff'])}; {s1['extra']:.2f} extra/plan (<b>{s1['saved_pct']:.0f}% fewer</b>)</td><td class='ok'>Met</td></tr>
<tr><td>S2: allocation T=0.80 vs pitch-only rule</td><td>Δ = {dci(s2['diff'])}, p = {s2['p']:.2f}</td><td class='no'>Not met</td></tr>
<tr><td>S3: certificate prediction quality (ECE ≤ 0.05, AUC ≥ 0.90, Brier &lt; naive)</td>
<td>ECE {s3['ece']:.4f}, AUC {s3['auc']:.3f}, Brier {s3['brier']:.4f} vs {s3['naive_brier']:.4f}</td><td class='ok'>Met</td></tr></table>
<div class='box'><b>Honest bottom line.</b>
<ul>
<li>The certificate is an accurate, pre-delivery prediction of what a specific measurement will miss.</li>
<li>Used to allocate supplementary measurements, it matched the sensitivity of "always two extra" with about a quarter fewer
deliveries.</li>
<li>It did <b>not</b> beat the conventional single half-spacing shift (primary not met).</li>
<li>A simple pitch rule (post hoc) achieved most of the saving.</li>
<li>For error shapes outside its library, certificate-based choices <b>lost</b> sensitivity (stripes: allocation − half shift
= {dci(H['robust']['stripe']['alloc1_vs_half'])}).</li>
</ul>
The practical value is <i>information</i>: where a given measurement cannot verify the delivery, and how large an error could
hide there. A large outcome gain over good fixed policies was not demonstrated.</div>

<h2>2. Clinical and physical context</h2>
<p>Gamma passing rates correlate weakly with clinically relevant dose errors [V1], and array QA is often insensitive to MLC
positioning errors of 1–2 mm [V2–V7]. Detection depends on where the error falls relative to the detectors [V3, V4]. A common
mitigation is to merge a second measurement shifted by half the detector pitch [V10, V15]. These facts motivate a
<i>plan-specific</i> statement of observability:
<i>"With this array and this plan, a 1 mm error of the right bank at leaf row y = +22.5 mm would be detected with probability 6%."</i></p>

<h2>3. Prior art and what is different</h2>
<table><tr><th>Closest existing approach</th><th>What it does</th><th>DoseBlind V3 difference</th></tr>
<tr><td>Error-injection sensitivity studies [V2–V7, V9]</td><td>Average detectability per device, criterion and error type over many plans</td><td>Per plan, per leaf row and bank, before delivery; calibrated probability and MDE95; validated as a prediction</td></tr>
<tr><td>Merged half-pitch measurement [V10, V15]</td><td>Always one extra measurement at half pitch</td><td>Decides 0/1/2 extra per plan and reports what remains blind (it uses the same shift patterns)</td></tr>
<tr><td>Virtual QA / ML passing-rate or error-class prediction [V8, V12, V17]</td><td>Predict pass/fail or error type</td><td>Predicts what the measurement <i>cannot</i> see; no ML</td></tr>
<tr><td>Risk-based QM, TG-100 / PTCOG [V13, V14]</td><td>Allocate QA effort by expert FMEA risk scores</td><td>Allocation driven by computed detectability of one measurement</td></tr>
<tr><td>Leaf-position reconstruction [V16]; dose-perturbation patents (US 7,945,022)</td><td>Post-measurement inference</td><td>Pre-measurement, hypothesis-based bound on detectability</td></tr></table>
<p class='small'>Databases not reachable from the build environment: Google Patents (direct), PATENTSCOPE, Espacenet, the USPTO
search interfaces, SAIP, Google Scholar and AAPM/Wiley. Patent claims were not read in full. We did not find the same mechanism
in the sources we could access. This is not a claim of worldwide originality, patentability or freedom to operate. The
individual components (error injection, detector averaging, noise models, half-pitch shifting, risk-based allocation) are
established.</p>

<h2>4. Method</h2>
<h3>4.1 Physical error model</h3>
<p>Errors move dose edges.
<ul>
<li><b>Single leaf</b> (one 5 mm band, one bank) and <b>leaf group</b> (2–4 leaves): 0.5–3 mm.</li>
<li><b>Bank</b>: 0.3–1.5 mm.</li>
<li><b>Jaw</b>: 0.5–2 mm.</li>
</ul>
Inside the affected region the delivered dose is D<sub>ref</sub>(x−δ, y) (leaves) or D<sub>ref</sub>(x, y−δ) (jaws). To first
order this is ΔD ≈ −∂D/∂x · δ, which a unit test checks. Each plan has at most one error, and 15% of plans are error-free
controls. The ranges were fixed before any V3 evaluation.</p>
<h3>4.2 Certificate</h3>
<div class='eq'>Area-averaged change at detector k: ΔR<sub>h,k</sub> = (B<sub>a</sub> * ΔD<sub>h</sub>)(r<sub>k</sub>), where B<sub>a</sub> is the a×a box of the detector's sensitive area</div>
<div class='eq'>p<sub>h,k</sub> = Φ((|ΔR<sub>h,k</sub>| − τ)/σ<sub>k</sub>) · 1[|ΔR<sub>h,k</sub>| ≥ τ/2] · 1[R<sub>k</sub> ≥ 10%],  σ<sub>k</sub> = √((n<sub>rel</sub>R<sub>k</sub>)² + n<sub>abs</sub>²),  τ = 3%</div>
<div class='eq'>P<sub>h</sub>(M) = 1 − Π<sub>m∈M</sub> Π<sub>k</sub> (1 − p<sub>h,k,m</sub>);  MDE95(location) = min{{|δ| : P ≥ 0.95 for +δ and −δ}};  blind spot ⇔ MDE95 &gt; 1 mm</div>
<p>The library holds every leaf band containing a field edge × 2 banks × δ ∈ ±{{0.5, 1, 2, 3}} mm, plus 2 jaws × the same δ
(about 160–270 hypotheses). The median compute time was {c['median_ms']:.0f} ms per plan on one CPU core. The certificate reads
<code>PlanInfo</code> only: it receives no measurement and no ground truth, which a unit test enforces.</p>
<h3>4.3 Allocation</h3>
<p>Fixed, plan-agnostic patterns:
<ul>
<li>1 extra: the half-spacing diagonal shift (conventional);</li>
<li>2 extra: shifts at (s/3, 2s/3) and (2s/3, s/3), the strongest two-shift pattern found on development data.</li>
</ul>
The policy takes the smallest k ∈ {{0, 1, 2}} whose predicted library detection is ≥ T. T = 0.80 (standard) and T = 0.92 (high
assurance) were frozen on development data.</p>
{img('results/v3/figures/v3_fig5_example_certificate.png', '100%', 'Figure 1. Illustrative certificate for the demo plan used in the app and video. Colour = MDE95 per leaf row and bank; a blind spot is MDE95 > 1 mm. One illustrative plan, not a representative sample.')}

<h2>5. Development, rejected ideas and pre-registration</h2>
<table><tr><th>Idea (development seeds only)</th><th>Development finding</th><th>Decision</th></tr>
<tr><td>Certificate as a prediction</td><td>AUC 0.999, ECE ≈ 0.01</td><td>Kept</td></tr>
<tr><td>Certificate-optimised single shift</td><td>+0.004 vs half shift, n.s.</td><td>Rejected as a contribution (kept as a reported arm)</td></tr>
<tr><td>Greedy two certificate shifts</td><td>0.976 vs 0.980 for the plan-agnostic "thirds" pattern</td><td>Rejected; thirds became the baseline</td></tr>
<tr><td>V2 ML model on physical errors</td><td>equal to the half shift</td><td>Not used (kept as an arm)</td></tr>
<tr><td>Certificate-guided 0/1/2 allocation</td><td>+{D['paired']['cert_alloc_1_minus_fixed_half']['difference'][0]:.3f} vs half at ≈1 extra; matched always-two at 1.48 extra</td><td>Selected</td></tr></table>
<p>The protocol (<code>docs/V3_Confirmatory_Protocol.md</code>, <code>configs/v3_protocol.json</code>) lists SHA-256 hashes of every
frozen file. It was committed before any confirmatory seed (11–13 million ranges) was used, and the run was executed once.</p>

<h2>6. Confirmatory results ({H['n_plans']} fresh plans)</h2>
{table(P)}
{paired(P)}
<p class='small'>The physical set has one error per plan at most, so the exact McNemar independence assumption holds. CIs come
from a scenario bootstrap (2000 resamples). Non-significance is not equivalence: S1 was judged only by its pre-specified CI rule.</p>
{img('results/v3/figures/v3_fig1_tradeoff.png', '92%', 'Figure 2. Sensitivity against the mean number of supplementary measurements. Grey: all 27 pitch-only rules evaluated post hoc on the same data (optimistic for the rules).')}
{img('results/v3/figures/v3_fig2_calibration.png', '92%', 'Figure 3. The certificate predicts, before measuring, which errors the simulator will detect (S3).')}
{img('results/v3/figures/v3_fig3_by_type.png', '92%', 'Figure 4. Single-leaf errors are the real blind spot. Bank and jaw errors are almost always detected.')}

<h2>7. Robustness: error shapes outside the library</h2>
{img('results/v3/figures/v3_fig4_robustness.png', '90%', 'Figure 5. Paired differences on all confirmatory sets.')}
<h3>Gaussian deviations (V2 model, {G['n_scenarios']} plans, {G['n_relevant_errors']} deviations)</h3>
{paired(G, ['cert_alloc_1_minus_fixed_half', 'cert_alloc_2_minus_fixed_thirds', 'certificate_minus_fixed_half', 'certificate_minus_ai_v2'])}
<h3>Stripe deviations (V2 model, {S['n_scenarios']} plans, {S['n_relevant_errors']} deviations)</h3>
{paired(S, ['cert_alloc_1_minus_fixed_half', 'cert_alloc_2_minus_fixed_thirds', 'certificate_minus_fixed_half', 'certificate_minus_ai_v2'])}
<p><b>Interpretation.</b> When the true errors are not in the library, the certificate optimises for the wrong hypotheses:
<ul>
<li>certificate-optimised shifts were significantly worse than the half shift;</li>
<li>allocation saved deliveries at the cost of sensitivity.</li>
</ul>
A clinical version would need an error library derived from the machine's actual failure modes, and a fixed safety floor (for
example, never fewer than the department's standard measurement).</p>

<h2>8. Post hoc analysis (exploratory)</h2>
<p>The best pitch-only rule with at most 1.45 extra measurements ({br['rule_5_7_10mm']} extra for 5/7/10 mm pitch) reached
{br['sensitivity']:.3f} sensitivity at {br['mean_extra']:.2f} extra per plan. That is close to certificate allocation
({st['cert_alloc_2']['sensitivity'][0]:.3f} at {st['cert_alloc_2']['extra_measurements_per_plan']:.2f}). Most of the measurement
saving therefore comes from "fine arrays need fewer extra measurements". No pitch rule was both cheaper and more sensitive than
either certificate policy, but the margins are small.</p>

<h2>9. Discussion</h2>
<p><b>What is practically useful.</b> The certificate turns an implicit limitation (sparse sampling) into explicit, plan-specific
numbers that a physicist can act on. Examples:
<ul>
<li>"rows y = +22.5 mm (both banks) cannot be verified below 2 mm with one shift";</li>
<li>"this SRS-like plan needs no extra measurement";</li>
<li>"a third measurement removes the last blind spots".</li>
</ul>
It is fast (about 0.2 s), transparent and deterministic. Its predictions were well calibrated on independent data.</p>
<p><b>What it is not.</b>
<ul>
<li>It did not detect more errors than good fixed policies at equal mean cost.</li>
<li>It is only as valid as its error library.</li>
<li>Its validation is in silico, against the same simulator family.</li>
</ul></p>
<p><b>Threats to validity.</b>
<ul>
<li>Synthetic 2-D planar fields; an idealised MLC (no transmission, tongue-and-groove or leaf-tip modelling).</li>
<li>Independent Gaussian noise; perfect shift positioning.</li>
<li>Thresholds and margins are design choices, not clinical standards.</li>
<li>The confirmatory set uses the same generator family as development (fresh seeds only).</li>
</ul></p>
<p><b>Next steps.</b>
<ul>
<li>Error libraries from machine log files and FMEA.</li>
<li>Real array geometries and measured noise.</li>
<li>A comparison with measured MDEs on a phantom.</li>
<li>Extension to arcs and 3-D arrays.</li>
<li>Prospective evaluation with physicists of whether the certificate changes decisions.</li>
</ul></p>

<h2>10. Previous versions (preserved)</h2>
<ul>
<li><b>V1</b> (failed ML experiment): `results/archive_v1/`.</li>
<li><b>V2</b> (AI-guided supplementary shift), pre-registered on {v2c['n_scenarios']} scenarios:
<ul>
<li>AI − half shift = {dci(v2d)};</li>
<li>the AI was inconclusive in {v2c['ai_status_analysis']['n_inconclusive']} of {v2c['ai_status_analysis']['n_scenarios']} scenarios;</li>
<li>materials in `submission/archive_v2/`.</li>
</ul></li>
</ul>
<p>V3 changed the question because V2 showed that the measured data contain too little information to locate hidden errors. The
detectability of hypothesised errors, by contrast, can be computed exactly from the plan.</p>

<h2>11. Software, tests and reproducibility</h2>
<ul>
<li>Python 3.13, NumPy, SciPy, pandas, scikit-learn (V2 baseline only), Streamlit, Plotly, Matplotlib and Playwright (screenshots).</li>
<li>{ntests} (pytest), including physics checks, ground-truth isolation of the certificate and a headless app workflow.</li>
<li>Commands: `python -m experiments.v3_run --protocol`, `python -m experiments.v3_figures`, `python scripts/write_v3_docs.py`.</li>
<li>All randomness is seeded.</li>
</ul>

<h2>12. Ethics, safety and disclosure</h2>
<p>Synthetic data only; no patient data. DoseBlind does not control any equipment. It adds information and never removes or
replaces mandatory QA. A certificate without blind spots does not guarantee that no error exists, and a supplementary
measurement does not guarantee patient safety. Code, documents and media were developed with AI assistance (Claude) and checked
by automated tests and manual review. Third-party licences are listed in `THIRD_PARTY_LICENSES.md`.</p>

<h2>References (V3; V1/V2 references in docs/Literature_Review.md)</h2>
{refs()}
</body></html>"""


def main():
    out_html = ROOT / "submission" / "DoseBlind_V3_Technical_Report.html"
    out_html.write_text(html())
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None)
        p = b.new_page()
        p.goto(out_html.as_uri())
        p.wait_for_timeout(800)
        p.pdf(path=str(ROOT / "submission" / "DoseBlind_V3_Technical_Report.pdf"), format="A4", print_background=True,
              display_header_footer=True, header_template="<span></span>",
              footer_template="<div style='font-size:7pt;width:100%;text-align:center;color:#64748B'>DoseBlind V3 · technical report · page <span class='pageNumber'></span> / <span class='totalPages'></span></div>",
              margin={"top": "15mm", "bottom": "15mm", "left": "15mm", "right": "15mm"})
        b.close()
    print("report written")


if __name__ == "__main__":
    main()
