"""Build the editable V3 pitch deck submission/DoseBlind_V3_Pitch_Deck.pptx (16:9) from results/v3/headline.json.

Usage: python scripts/build_deck.py
"""
import json
import pathlib

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Emu, Inches, Pt

ROOT = pathlib.Path(__file__).resolve().parents[1]
H = json.loads((ROOT / "results" / "v3" / "headline.json").read_text())
SN, EX, MS = H["sens"], H["extra"], H["missed"]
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
    tb(s, "DoseBlind · research prototype · synthetic data · not a medical device", 0.6, 7.0, 10, 0.3, 10, MUTED)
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
            c.fill.fore_color.rgb = NAVY if i == 0 else (RGBColor(0x0E, 0x3A, 0x5A) if "Certificate" in str(r[0]) else PANEL)
            for p in c.text_frame.paragraphs:
                for run in p.runs:
                    run.font.size, run.font.color.rgb = Pt(13), (CYAN if i == 0 else TEXT)
    if colw:
        for j, cw in enumerate(colw):
            t.columns[j].width = Inches(cw)



def f3(v):
    return f"{v[0]:.3f} [{v[1]:.3f}, {v[2]:.3f}]"


P, S1, S3, R, CE = H["primary"], H["S1"], H["S3"], H["robust"], H["cert"]

# 1 Title
s = slide(None, notes="One sentence: before delivery, DoseBlind tells you which plausible errors this QA measurement cannot see.")
pic(s, "media/logo/doseblind_logo_horizontal.png", 0.6, 1.4, w=7.2)
tb(s, "A plan-specific Blind-Spot Certificate for detector-array radiotherapy QA", 0.8, 3.5, 6.8, 1.5, 24, TEXT)
tb(s, "STEM for Tomorrow 2026 · simulation-based research prototype · pre-registered confirmatory test", 0.8, 5.3, 7, 0.5, 15, MUTED)
pic(s, "media/screenshots/04_certificate_map_recommended.png", 8.0, 1.3, w=4.9)

# 2 Problem
s = slide("A passing QA result does not say what it could not see", "1 · PROBLEM",
          "Detectors are 5-10 mm apart, MLC leaves 5 mm wide. A 1 mm leaf error can fall between detectors.")
pic(s, "media/infographics/infographic_problem.png", 0.6, 1.8, h=5.0)
tb(s, "", 8.3, 1.9, 4.6, 4.8, 17, TEXT, bullets=[
    "Arrays sample dose every 5-10 mm and average over each detector's area.",
    "MLC leaves are 5 mm wide: one leaf can sit between detector rows.",
    f"Our simulation: one measurement detected {SN['single'][0]*100:.1f}% of physical MLC/jaw errors; single-leaf errors only {H['single_leaf']['single']*100:.0f}%.",
    "Published studies report sensitivity per device and on average, not per plan."])

# 3 Solution
s = slide("DoseBlind: a Blind-Spot Certificate before delivery", "2 · IDEA",
          "Plan + detector geometry + noise -> detection probability of every plausible error -> blind spots -> extra measurement only if needed.")
pic(s, "media/infographics/infographic_solution.png", 0.6, 1.8, h=5.0)
tb(s, "", 8.3, 1.9, 4.6, 4.8, 17, TEXT, bullets=[
    "Error library: every leaf row x bank and both jaws, +/-0.5-3 mm.",
    "Physics forward model: area-averaged detector response + noise -> P(detect).",
    "Minimum detectable error (MDE95) per location; blind spot if > 1 mm.",
    "Recommends 0, 1 or 2 shifted extra measurements.",
    "No machine learning: deterministic, fast, explainable."])

# 4 Demo
s = slide("Interactive prototype (real screenshots)", "3 · DEMO", "Compute certificate -> see blind spots -> inject an error in the weakest row -> compare policies.")
pic(s, "media/screenshots/05_certificate_map_initial.png", 0.6, 1.8, w=6.0)
pic(s, "media/screenshots/06_certificate_injected_error.png", 6.8, 1.8, w=6.0)
tb(s, "Demo plan: 22 blind spots with one measurement -> 2 with the recommended shift -> 0 with high assurance. "
      "A +1 mm leaf error in the weakest row is missed by the half shift and caught by the two-shift pattern.",
   0.6, 5.9, 12.2, 0.9, 15, MUTED)

# 5 Method
s = slide("Fair, pre-registered test", "4 · METHOD",
          "Development on one seed range; thresholds frozen; protocol and hashes committed to git before the confirmatory data existed.")
tb(s, "", 0.6, 1.8, 12.2, 5, 17, TEXT, bullets=[
    "Development: 300 plans (thresholds T = 0.80 / 0.92 frozen there).",
    "Protocol + SHA-256 hashes committed to git BEFORE confirmatory data were generated.",
    f"Confirmatory: {H['n_plans']} fresh plans, {H['n_relevant']} relevant errors, {H['n_controls']} error-free controls.",
    "Strong baselines: conventional half-spacing shift, two-shift pattern, pitch rule, geometric heuristic, the V2 ML model, oracle.",
    "Robustness: 2 x 300 plans with error shapes the certificate does NOT model (Gaussian blobs, stripes).",
    "Exact McNemar + scenario sign-flip + bootstrap CIs; all negative results reported."])

# 6 Results table
s = slide("Results on 1000 fresh plans", "5 · RESULTS", "Read the highlighted rows. Equal sensitivity to always-two with ~27% fewer extra measurements.")
rows = [["Policy", "Extra / plan", "Sensitivity [95% CI]", "Missed"]]
for k, n in [("single", "Single measurement"), ("fixed_half", "Half-spacing shift (conventional)"),
             ("certificate", "Certificate-chosen single shift"), ("fixed_thirds", "Always two shifts"),
             ("spacing_rule", "Pitch rule (dev-tuned)"), ("cert_alloc_1", "Certificate allocation T=0.80"),
             ("cert_alloc_2", "Certificate allocation T=0.92"), ("oracle", "Oracle (not deployable)")]:
    rows.append([n, f"{EX[k]:.2f}", f3(SN[k]), MS[k]])
table(s, rows, 0.6, 1.8, 12.2, [4.6, 1.8, 4.0, 1.8])

# 7 Endpoints
s = slide("What was and was not shown", "6 · VERDICT", "Be direct: the primary endpoint was not met.")
tb(s, "", 0.6, 1.8, 6.1, 5, 16, TEXT, bullets=[
    f"MET - certificate prediction is calibrated: ECE {S3['ece']:.4f}, AUC {S3['auc']:.3f}.",
    f"MET - allocation T=0.92 matched always-two ({S1['diff'][0]:+.3f}) with {S1['saved_pct']:.0f}% fewer extra measurements.",
    f"NOT MET (primary) - allocation T=0.80 vs half shift: {P['diff'][0]:+.3f} [{P['diff'][1]:+.3f}, {P['diff'][2]:+.3f}], p = {P['p']:.2f}.",
    "NOT MET - no gain over a simple pitch rule."])
pic(s, "results/v3/figures/v3_fig2_calibration.png", 6.9, 1.9, w=6.0)

# 8 Limits
g, st = R["gaussian"], R["stripe"]
s = slide("Limitations", "7 · HONESTY", "Simulation only; weaker on error shapes outside the library.")
tb(s, "", 0.6, 1.8, 12.2, 5, 17, TEXT, bullets=[
    "2-D synthetic plans; idealised MLC and detectors; no patient or clinical data.",
    f"Outside the library the certificate optimises for the wrong hypotheses: stripes, allocation - half = {st['alloc1_vs_half'][0]:+.3f} [{st['alloc1_vs_half'][1]:+.3f}, {st['alloc1_vs_half'][2]:+.3f}].",
    "A post-hoc pitch rule achieved most of the saving.",
    "No blind spot does not mean no error; a supplementary measurement does not guarantee safety.",
    "Not a medical device; no originality or patent-clearance claim."])

# 9 Different
s = slide("How it differs from closest work", "8 · CONTEXT", "Closest: error-sensitivity studies, merged half-pitch measurements, ML QA prediction.")
table(s, [["Closest approach", "What it gives", "DoseBlind difference"],
          ["Error-injection sensitivity studies", "Average per device / per error type", "Per plan, before delivery, per leaf and jaw"],
          ["Merged half-pitch measurements", "Always one extra shifted measurement", "Says which plans need 0, 1 or 2 and what stays blind"],
          ["ML QA pass/fail prediction", "Predicts gamma pass rate", "Predicts what the measurement cannot see; no ML"],
          ["Log-file reconstruction", "After delivery", "Before delivery, hypothesis-based"]],
      0.6, 1.9, 12.2, [3.8, 4.0, 4.4])
tb(s, "Based on a reasonable public search (publications, products, GitHub, Devpost); not an exhaustive or legal search.",
   0.6, 5.6, 12, 0.6, 14, MUTED)

# 10 Close
s = slide("What DoseBlind adds", "9 · IMPACT", "Close with the tagline.")
tb(s, "", 0.6, 1.8, 7.3, 4.5, 18, TEXT, bullets=[
    "Turns an implicit QA limitation into explicit, plan-specific information.",
    f"Fast (median {CE['median_ms']:.0f} ms), deterministic, explainable.",
    "Calibrated predictions validated on fresh pre-registered data.",
    "Next: real MLC failure statistics, real arrays, phantom study."])
pic(s, "media/logo/doseblind_mark_transparent.png", 8.6, 1.9, w=3.8)
tb(s, "Detect the unseen. Measure with confidence.", 0.6, 6.1, 12, 0.6, 24, CYAN, bold=True)

out = ROOT / "submission" / "DoseBlind_V3_Pitch_Deck.pptx"
prs.save(out)
print("deck", out, len(prs.slides), "slides")
