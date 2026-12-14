"""Render brand assets and concept infographics (HTML/SVG -> PNG via headless Chromium).

Usage: python scripts/build_brand.py
Concept graphics are labelled "Concept illustration" - they are not screenshots.
Numbers shown on graphics are read from results/summary_metrics.json.
"""
import json
import os
import pathlib

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
M = ROOT / "media"
MARK = (M / "logo" / "doseblind_mark.svg").read_text()
S = json.loads((ROOT / "results" / "summary_metrics.json").read_text())
T = S["confirm"]["strategies"]   # pre-registered confirmatory set (primary)

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Inter',sans-serif;color:#E2E8F0;background:transparent}
.bg{background:radial-gradient(1200px 700px at 75% 30%,#0E3A4A 0%,#0B1426 55%,#070D1A 100%)}
h1{font-weight:800;letter-spacing:-0.02em}
.cy{color:#22D3EE}.rd{color:#EF4444}.or{color:#F59E0B}.mu{color:#94A3B8}
.card{background:rgba(17,29,51,.85);border:1px solid #1E3A5F;border-radius:22px;padding:28px}
.tag{display:inline-block;border:1px solid #22D3EE;color:#22D3EE;border-radius:999px;padding:6px 16px;font-size:20px}
.label{position:absolute;right:30px;bottom:22px;font-size:17px;color:#64748B}
"""


def page(html, w, h):
    return f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body style='width:{w}px;height:{h}px'>{html}</body></html>"


def wordmark(size=88, tagline=True):
    t = (f"<div style='font-size:{size*0.30}px;color:#94A3B8;margin-top:6px;font-weight:500'>"
         "Detect the unseen. Measure with confidence.</div>") if tagline else ""
    return (f"<div style='display:flex;align-items:center;gap:{size*0.3}px'>"
            f"<div style='width:{size*1.6}px;height:{size*1.6}px'>{MARK.replace('width=\"512\" height=\"512\"', 'width=\"100%\" height=\"100%\"')}</div>"
            f"<div><div style='font-size:{size}px;font-weight:800;letter-spacing:-0.03em;line-height:1'>"
            f"<span style='color:#F0FDFF'>Dose</span><span style='color:#22D3EE'>Blind</span>"
            f"<span style='color:#F0FDFF;font-weight:300'> AI</span></div>{t}</div></div>")


def grid_svg(w=520, h=520, shifted=False, risk=True):
    s = []
    s.append(f"<svg width='{w}' height='{h}' viewBox='0 0 520 520' xmlns='http://www.w3.org/2000/svg'>")
    s.append("<defs><radialGradient id='d' cx='50%' cy='50%' r='55%'><stop offset='0' stop-color='#22D3EE' stop-opacity='.55'/>"
             "<stop offset='.7' stop-color='#0F7C8C' stop-opacity='.35'/><stop offset='1' stop-color='#0B1426' stop-opacity='0'/></radialGradient>"
             "<radialGradient id='h' cx='50%' cy='50%' r='50%'><stop offset='0' stop-color='#EF4444'/><stop offset='1' stop-color='#F59E0B' stop-opacity='0'/></radialGradient></defs>")
    s.append("<rect width='520' height='520' rx='24' fill='#0B1426' stroke='#1E3A5F'/>")
    s.append("<circle cx='260' cy='260' r='230' fill='url(#d)'/>")
    s.append("<circle cx='318' cy='206' r='34' fill='url(#h)'/>")
    if risk:
        s.append("<circle cx='318' cy='206' r='52' fill='none' stroke='#F59E0B' stroke-dasharray='6 6' stroke-width='2'/>")
    for i in range(6):
        for j in range(6):
            s.append(f"<rect x='{60+i*80-7}' y='{60+j*80-7}' width='14' height='14' rx='3' fill='#E2E8F0'/>")
            if shifted:
                s.append(f"<rect x='{60+i*80+20}' y='{60+j*80-20+0}' width='14' height='14' rx='3' fill='none' stroke='#22D3EE' stroke-width='3'/>")
    s.append("</svg>")
    return "".join(s)


def render(pw, html, w, h, out, transparent=False):
    b = pw.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None)
    p = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
    p.set_content(page(html, w, h))
    p.wait_for_timeout(300)
    out = pathlib.Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    p.screenshot(path=str(out), omit_background=transparent, type="png")
    b.close()
    print("wrote", out.relative_to(ROOT))


def main():
    single, half, ai = (T[k]["sensitivity"][0] for k in ("single", "fixed_half", "ai"))
    pai = S["confirm"]["paired_ai_vs"]["ai_minus_fixed_half"]
    with sync_playwright() as pw:
        # --- logos
        for px in (1024, 512, 64):
            render(pw, f"<div style='width:{px}px;height:{px}px'>{MARK.replace('width=\"512\" height=\"512\"', 'width=\"100%\" height=\"100%\"')}</div>",
                   px, px, M / "logo" / ("doseblind_mark_transparent.png" if px == 1024 else f"doseblind_icon_{px}.png"), True)
        render(pw, f"<div style='padding:30px 40px'>{wordmark(80)}</div>", 1100, 260,
               M / "logo" / "doseblind_logo_horizontal.png", True)
        render(pw, f"<div class='bg' style='width:1100px;height:260px;padding:30px 40px'>{wordmark(80)}</div>", 1100, 260,
               M / "logo" / "doseblind_logo_horizontal_dark.png")
        (M / "logo" / "doseblind_logo_horizontal.svg").write_text(
            "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1100 260' width='1100' height='260'>"
            "<g transform='translate(30,10) scale(0.47)'>" + MARK.split(">", 1)[1].rsplit("</svg>", 1)[0] + "</g>"
            "<text x='300' y='140' font-family='Inter,Segoe UI,Arial,sans-serif' font-size='86' font-weight='800' fill='#F0FDFF'>Dose"
            "<tspan fill='#22D3EE'>Blind</tspan><tspan font-weight='300'> AI</tspan></text>"
            "<text x='302' y='190' font-family='Inter,Segoe UI,Arial,sans-serif' font-size='26' fill='#94A3B8'>"
            "Detect the unseen. Measure with confidence.</text></svg>")
        # --- thumbnail 3:2
        th = f"""<div class='bg' style='width:1500px;height:1000px;padding:80px;position:relative'>
          <div style='position:absolute;right:70px;top:150px'>{grid_svg(600, 600, True)}</div>
          <div style='margin-top:120px'>{wordmark(92, False)}</div>
          <h1 style='font-size:44px;margin-top:60px;max-width:760px;line-height:1.2'>Where should the <span class='cy'>next</span> QA
          measurement go?</h1>
          <p style='font-size:27px;margin-top:26px;max-width:740px;line-height:1.45;color:#CBD5E1'>Can a calibrated AI risk map
          choose a better supplementary detector-array shift than the standard one? A pre-registered simulation study with an honest answer.</p>
          <div style='margin-top:46px'><span class='tag'>Radiotherapy QA research prototype · synthetic data</span></div>
          <div class='label'>Concept illustration</div></div>"""
        render(pw, th, 1500, 1000, M / "thumbnail" / "doseblind_thumbnail_1500x1000.png")
        # --- banner
        bn = f"""<div class='bg' style='width:1920px;height:640px;padding:70px 90px;position:relative'>
          <div style='position:absolute;right:120px;top:60px'>{grid_svg(520, 520, True)}</div>
          <div style='margin-top:80px'>{wordmark(100)}</div>
          <p style='font-size:30px;margin-top:40px;color:#CBD5E1'>Simulation study of AI-guided adaptive measurement for radiotherapy quality assurance</p></div>"""
        render(pw, bn, 1920, 640, M / "thumbnail" / "doseblind_banner_1920x640.png")
        # --- problem infographic
        pr = f"""<div class='bg' style='width:1500px;height:1000px;padding:60px 70px;position:relative'>
          <div class='tag'>The problem</div>
          <h1 style='font-size:54px;margin-top:22px'>Detector arrays see dose only <span class='cy'>where detectors are</span></h1>
          <div style='display:flex;gap:50px;margin-top:40px;align-items:center'>
            <div>{grid_svg(560, 560, False)}</div>
            <div style='font-size:28px;line-height:1.5;max-width:700px'>
              <p><b class='cy'>1 · Sparse sampling.</b> Detectors sit several millimetres apart.</p><br>
              <p><b class='cy'>2 · Area averaging.</b> Each detector averages over its sensitive area, smoothing sharp peaks.</p><br>
              <p><b class='rd'>3 · Blind spots.</b> A small hot or cold spot between detectors can produce no flag at all.</p><br>
              <p class='mu' style='font-size:24px'>In our simulation, a single measurement detected
              <b style='color:#F0FDFF'>{single*100:.1f}%</b> of injected deviations on the independent confirmatory set
              and only <b style='color:#F0FDFF'>{S['confirm_stress']['strategies']['single']['sensitivity'][0]*100:.1f}%</b> of the unseen stripe-shaped deviations in the confirmatory stress set.</p>
            </div></div>
          <div class='label'>Concept illustration · numbers from DoseBlind AI synthetic experiments</div></div>"""
        render(pw, pr, 1500, 1000, M / "infographics" / "infographic_problem.png")
        # --- solution infographic
        steps = [("Measure", "Routine array measurement; compare with expected readings from the plan."),
                 ("Estimate", "Gradient-boosted ensemble predicts the risk of an <b>undetected</b> deviation from observable features only."),
                 ("Rank", "Score every feasible whole-array translation by risk-weighted coverage."),
                 ("Re-measure", "Perform ONE supplementary measurement. Only measured flags count as findings.")]
        cards = "".join(f"<div class='card' style='flex:1'><div style='font-size:54px;font-weight:800' class='cy'>{i+1}</div>"
                        f"<div style='font-size:30px;font-weight:700;margin:8px 0 12px'>{a}</div>"
                        f"<div style='font-size:22px;line-height:1.45;color:#CBD5E1'>{b}</div></div>" for i, (a, b) in enumerate(steps))
        so = f"""<div class='bg' style='width:1500px;height:1000px;padding:60px 70px;position:relative'>
          <div class='tag'>What we tested</div>
          <h1 style='font-size:52px;margin-top:22px'>Can AI put the extra measurement <span class='cy'>where it is most informative?</span></h1>
          <div style='display:flex;gap:24px;margin-top:50px'>{cards}</div>
          <div class='card' style='margin-top:36px;font-size:24px;line-height:1.5'>
            Pre-registered confirmatory set (600 independent scenarios, {S['confirm']['n_deviations']} deviations), equal budget:
            sensitivity <b>{single:.3f}</b> (single) → <b>{half:.3f}</b> (fixed half-spacing shift) vs <b class='cy'>{ai:.3f}</b> (AI-guided).
            AI − half-shift = {pai['sensitivity_difference'][0]:+.3f} (95% CI {pai['sensitivity_difference'][1]:+.3f} to {pai['sensitivity_difference'][2]:+.3f}).
            <b>Answer: AI was not better than the standard shift.</b></div>
          <div class='label'>Concept illustration · results from results/summary_metrics.json</div></div>"""
        render(pw, so, 1500, 1000, M / "infographics" / "infographic_solution.png")
        # --- architecture
        box = lambda t, sub, c="#22D3EE": (f"<div class='card' style='border-color:{c};text-align:center;padding:18px'>"
                                           f"<div style='font-size:25px;font-weight:700;color:{c}'>{t}</div>"
                                           f"<div style='font-size:18px;color:#CBD5E1;margin-top:6px'>{sub}</div></div>")
        ar = f"""<div class='bg' style='width:1500px;height:1000px;padding:55px 70px;position:relative'>
          <div class='tag'>System architecture</div>
          <div style='display:grid;grid-template-columns:1fr 1fr 1fr;gap:26px;margin-top:40px'>
            {box('simulation/core.py', 'Reference dose · deviations · detector array · measure()', '#14B8A6')}
            {box('Ground truth (isolated)', 'delivered dose, deviation list — read only by measure() and metrics', '#EF4444')}
            {box('simulation/metrics.py', 'flags · detection matching · coverage (evaluation only)', '#EF4444')}
            {box('Observation', 'plan + measurements — NO ground truth', '#22D3EE')}
            {box('ai/features.py', '19 observable features per grid point', '#22D3EE')}
            {box('ai/model.py', '5× HistGradientBoosting ensemble + isotonic calibration', '#22D3EE')}
            {box('ai/selection.py', 'risk-weighted coverage over feasible array shifts; status ok / inconclusive', '#22D3EE')}
            {box('experiments/', 'train_model · run_experiments (dev + pre-registered confirmatory) · make_figures', '#F59E0B')}
            {box('results/', 'CSV · summary_metrics.json · figures · config', '#F59E0B')}
            {box('app/streamlit_app.py', '6-page interactive Streamlit + Plotly dashboard', '#14B8A6')}
            {box('tests/', '45 pytest tests incl. leakage & app workflow', '#14B8A6')}
            {box('models/risk_model.joblib', 'trained model + training_report.json', '#14B8A6')}
          </div>
          <p style='font-size:22px;margin-top:40px;color:#CBD5E1;line-height:1.5'>Data flow: plan → simulated delivery (hidden) →
          <b class='cy'>measure()</b> → Observation → features → calibrated risk p(x) → ranked translation → supplementary
          measure() → evaluation against ground truth (experiments only).</p>
          <div class='label'>Architecture diagram of the implemented code</div></div>"""
        render(pw, ar, 1500, 1000, M / "infographics" / "system_architecture.png")
        # --- workflow
        wf = ["Reference (planned) dose", "Hidden delivered dose<br><span class='rd'>synthetic deviations</span>",
              "Initial array measurement<br>area-averaged + noise", "Residuals vs. expected",
              "AI risk map p(x)<br><span class='mu'>observable features only</span>", "Rank feasible<br>array translations",
              "ONE supplementary<br>measurement", "Combined flags<br>vs. baselines"]
        items = "".join(f"<div class='card' style='text-align:center;font-size:22px;padding:22px 10px;line-height:1.35'>"
                        f"<div class='cy' style='font-size:34px;font-weight:800'>{i+1}</div>{t}</div>" for i, t in enumerate(wf))
        wfh = f"""<div class='bg' style='width:1500px;height:620px;padding:50px 60px;position:relative'>
          <div class='tag'>Scientific workflow</div>
          <div style='display:grid;grid-template-columns:repeat(4,1fr);gap:22px;margin-top:34px'>{items}</div>
          <div class='label'>Workflow of the implemented simulation</div></div>"""
        render(pw, wfh, 1500, 620, M / "infographics" / "workflow_diagram.png")


if __name__ == "__main__":
    main()
