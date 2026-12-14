"""Build the editable pitch deck submission/DoseBlind_AI_Pitch_Deck.pptx (16:9) from real results.

Usage: python scripts/build_deck.py
"""
import json
import pathlib

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Emu, Inches, Pt

ROOT = pathlib.Path(__file__).resolve().parents[1]
S = json.loads((ROOT / "results" / "summary_metrics.json").read_text())
T, X = S["test"]["strategies"], S["stress"]["strategies"]
PT = S["test"]["paired_ai_vs"]
NAVY, PANEL, CYAN, TEXT, MUTED, RED, ORANGE = (RGBColor(0x0B, 0x14, 0x26), RGBColor(0x11, 0x1D, 0x33),
                                               RGBColor(0x22, 0xD3, 0xEE), RGBColor(0xE2, 0xE8, 0xF0),
                                               RGBColor(0x94, 0xA3, 0xB8), RGBColor(0xEF, 0x44, 0x44),
                                               RGBColor(0xF5, 0x9E, 0x0B))

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def slide(title, kicker=None, notes=""):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = NAVY
    if kicker:
        tb(s, kicker, 0.6, 0.35, 8, 0.4, 14, CYAN)
    if title:
        tb(s, title, 0.6, 0.7, 12.2, 1.0, 32, RGBColor(0xF0, 0xFD, 0xFF), bold=True)
    tb(s, "DoseBlind AI · research prototype · synthetic data · not a medical device", 0.6, 7.0, 10, 0.3, 10, MUTED)
    s.notes_slide.notes_text_frame.text = notes
    return s


def tb(s, text, x, y, w, h, size, color, bold=False, bullets=None):
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    lines = bullets if bullets else [text]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = p.add_run()
        r.text = ln
        r.font.size, r.font.bold, r.font.color.rgb, r.font.name = Pt(size), bold, color, "Calibri"
        p.space_after = Pt(10 if bullets else 0)
    return box


def pic(s, path, x, y, w=None, h=None):
    return s.shapes.add_picture(str(ROOT / path), Inches(x), Inches(y),
                                width=Inches(w) if w else None, height=Inches(h) if h else None)


def table(s, rows, x, y, w, colw=None):
    t = s.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(0.4 * len(rows))).table
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            c = t.cell(i, j)
            c.text = str(v)
            c.fill.solid()
            c.fill.fore_color.rgb = NAVY if i == 0 else (RGBColor(0x0E, 0x3A, 0x5A) if "AI" in str(r[0]) else PANEL)
            for p in c.text_frame.paragraphs:
                for run in p.runs:
                    run.font.size, run.font.color.rgb = Pt(14), (CYAN if i == 0 else TEXT)
    if colw:
        for j, cw in enumerate(colw):
            t.columns[j].width = Inches(cw)


# 1 Title
s = slide(None, notes="Introduce the project in one sentence: where should the next QA measurement go?")
pic(s, "media/logo/doseblind_logo_horizontal.png", 0.6, 1.4, w=7.2)
tb(s, "An AI-guided adaptive measurement strategy for identifying potentially missed dose deviations in radiotherapy QA",
   0.8, 3.6, 6.8, 1.5, 22, TEXT)
tb(s, "STEM for Tomorrow 2026 · simulation-based research prototype", 0.8, 5.3, 7, 0.5, 16, MUTED)
pic(s, "media/screenshots/06_lab_recommendation.png", 8.0, 1.3, w=4.9)

# 2 Problem
s = slide("The problem: detector arrays have blind spots", "1 · PROBLEM",
          "Explain spacing and area averaging. Quote the simulated single-measurement sensitivity.")
pic(s, "media/infographics/infographic_problem.png", 0.6, 1.8, h=5.0)
tb(s, "", 8.3, 2.0, 4.6, 4.5, 18, TEXT, bullets=[
    "Detectors sit 5–10 mm apart and average over their area.",
    "Small hot/cold spots between detectors may raise no flag.",
    f"Simulation: one measurement detected {T['single']['sensitivity'][0]*100:.1f}% of hidden deviations (held-out test).",
    "Passing QA ≠ proof of no error."])

# 3 Why sampling matters
st = {r["sigma_bin"]: r for r in S["test"]["stratified_sensitivity"]["sigma_bin"]}
sp = {r["spacing_mm"]: r for r in S["test"]["stratified_sensitivity"]["spacing_mm"]}
s = slide("Why spatial sampling matters", "2 · PHYSICS", "Use the stratified figure: larger spacing and smaller deviations → more misses.")
pic(s, "results/figures/fig3_stratified.png", 0.5, 1.9, w=12.3)
tb(s, f"Single measurement: {sp[5.0]['det_single']:.2f} sensitivity at 5 mm spacing → {sp[10.0]['det_single']:.2f} at 10 mm; "
      f"only {st['1.5-2.5']['det_single']:.2f} for the smallest deviations (σ 1.5–2.5 mm).", 0.6, 6.2, 12, 0.6, 16, TEXT)

# 4 Solution
s = slide("Our solution: put ONE extra measurement where it matters", "3 · SOLUTION",
          "Four steps. Emphasise: whole-array translation, equal budget, only measured flags count.")
pic(s, "media/infographics/infographic_solution.png", 0.6, 1.8, h=5.0)
tb(s, "", 8.3, 2.0, 4.6, 4.6, 18, TEXT, bullets=[
    "Measure → estimate missed-deviation risk → rank array shifts → re-measure.",
    "Rigid translation of the whole array (realistic hardware action).",
    "Says 'inconclusive' when evidence is weak.",
    "AI risk is never reported as a finding."])

# 5 How the AI works
s = slide("How the AI works", "4 · AI", "Explain label = missed deviation; features observable; ensemble + calibration; leakage tests.")
tb(s, "", 0.6, 1.8, 6.3, 5, 17, TEXT, bullets=[
    "Target: probability that a point lies in an out-of-tolerance deviation MISSED by the first measurement.",
    "19 observable features: distance to detector, plan gradient, nearby residuals / noise, local flags.",
    "5 × gradient-boosted trees (scikit-learn), bootstrap over scenarios, isotonic calibration.",
    "Ground truth isolated in code; verified by automated tests.",
    "Optimiser: maximise risk-weighted coverage over all feasible shifts."])
pic(s, "results/figures/fig5_calibration_importance.png", 7.0, 2.1, w=5.9)

# 6 Prototype
s = slide("Interactive prototype (real screenshots)", "5 · DEMO", "Walk through the buttons in the Simulation Lab.")
pic(s, "media/screenshots/04_lab_initial_measurement.png", 0.6, 1.8, w=6.0)
pic(s, "media/screenshots/07_lab_comparison.png", 6.8, 1.8, w=6.0)
tb(s, "Streamlit + Plotly · 6 pages · Generate → Measure → Analyze → Recommend → Supplementary → Compare → Export",
   0.6, 6.0, 12, 0.6, 16, MUTED)

# 7 Methodology
s = slide("Fair experimental methodology", "6 · METHODS", "Stress fairness: same budget, same candidate set, scenario-level splits, oracle as upper bound.")
tb(s, "", 0.6, 1.8, 12, 5, 19, TEXT, bullets=[
    "800 train / 200 validation / 600 held-out test scenarios — split by whole scenario.",
    "Stress test: 200 scenarios with stripe-shaped errors never seen in training.",
    "Equal budget: every 2-measurement strategy gets exactly ONE supplementary shift.",
    "Baselines: random, fixed half-spacing shift, two non-AI heuristics (ablation), ground-truth oracle.",
    "Statistics: cluster bootstrap 95% CIs (B = 2000), exact McNemar paired tests.",
    "43 automated tests incl. leakage checks; clean-install verified."])

# 8 Results
s = slide("Actual results (synthetic held-out test)", "7 · RESULTS", "Read the table; then say clearly: AI vs half-shift is NOT significant.")
rows = [["Strategy", "Meas.", "Sensitivity [95% CI]"]]
for k, n in [("single", "Single"), ("random", "Random shift"), ("fixed_half", "Half-spacing shift"), ("ai", "AI-guided"), ("oracle", "Oracle (not deployable)")]:
    v = T[k]["sensitivity"]
    rows.append([n, T[k]["measurements_per_scenario"], f"{v[0]:.3f} [{v[1]:.3f}, {v[2]:.3f}]"])
table(s, rows, 0.6, 1.9, 6.4, [2.6, 0.9, 2.9])
d = PT["ai_minus_fixed_half"]["sensitivity_difference"]
tb(s, "", 7.4, 1.9, 5.5, 4.5, 17, TEXT, bullets=[
    f"AI vs random: +{PT['ai_minus_random']['sensitivity_difference'][0]:.3f} (p < 0.001).",
    f"AI vs half-shift: {d[0]:+.3f} (95% CI {d[1]:+.3f} to {d[2]:+.3f}) — not significant.",
    f"Stress test: half-shift {X['fixed_half']['sensitivity'][0]:.3f} vs AI {X['ai']['sensitivity'][0]:.3f} (n.s.).",
    "First version (re-targeting flagged errors) was worse — documented."])

# 9 Limitations
s = slide("Limitations & future validation", "8 · HONESTY", "Be direct: this is simulation only; next step is a phantom study.")
tb(s, "", 0.6, 1.8, 6, 5, 18, TEXT, bullets=[
    "2-D synthetic simulation; idealised detectors.",
    "Gaussian training errors; imperfect transfer to new shapes.",
    "No significant gain over the standard half-shift yet.",
    "Not a medical device; no clinical claims."])
tb(s, "", 6.9, 1.8, 6, 5, 18, CYAN, bullets=[
    "1. Phantom study with a real array & known errors.",
    "2. Realistic detector + MLC error models.",
    "3. Retrospective clinical QA data (with approval).",
    "4. Prospective study, QMS & regulatory review."])

# 10 Impact
s = slide("Impact & conclusion", "9 · IMPACT", "Close with the tagline.")
tb(s, "", 0.6, 1.8, 7.3, 4.5, 19, TEXT, bullets=[
    "A reproducible benchmark for smarter QA sampling.",
    "AI that knows when it is unsure.",
    "Honest evidence: better than random, comparable to the standard shift, room to grow (oracle 0.933).",
    "Open source · one-command reproduction."])
pic(s, "media/logo/doseblind_mark_transparent.png", 8.6, 1.9, w=3.8)
tb(s, "Detect the unseen. Measure with confidence.", 0.6, 6.1, 12, 0.6, 24, CYAN, bold=True)

out = ROOT / "submission" / "DoseBlind_AI_Pitch_Deck.pptx"
prs.save(out)
print("deck", out, len(prs.slides), "slides")
