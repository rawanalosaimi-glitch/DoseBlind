"""Render brand assets and concept infographics (HTML/SVG -> PNG via headless Chromium).

Usage: python scripts/build_brand.py
Concept graphics are labelled "Concept illustration" - they are not screenshots.
Numbers shown on graphics are read from results/v3/confirm_physical/summary.json (V3, current) and
results/summary_metrics.json (V2, archived).
"""
import json
import os
import pathlib

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
M = ROOT / "media"
MARK = (M / "logo" / "doseblind_mark.svg").read_text()
S = json.loads((ROOT / "results" / "summary_metrics.json").read_text())
T = S["confirm"]["strategies"]   # V2 pre-registered confirmatory set (archived)
V3 = json.loads((ROOT / "results" / "v3" / "confirm_physical" / "summary.json").read_text())
V3S = V3["strategies"]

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
            f"</div>{t}</div></div>")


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


def leaf_svg(w=560, h=560, shifted=True):
    """Concept: square field, detector lattice, MLC leaf rows; one leaf row between detector rows = blind spot."""
    s = [f"<svg width='{w}' height='{h}' viewBox='0 0 520 520' xmlns='http://www.w3.org/2000/svg'>"]
    s.append("<rect width='520' height='520' rx='24' fill='#0B1426' stroke='#1E3A5F'/>")
    s.append("<rect x='110' y='110' width='300' height='300' rx='10' fill='#0F7C8C' opacity='.55'/>")
    for k in range(13):  # leaf rows
        y = 70 + k * 30
        s.append(f"<line x1='40' x2='480' y1='{y}' y2='{y}' stroke='#1E3A5F' stroke-width='1'/>")
    s.append("<rect x='40' y='250' width='190' height='30' fill='#EF4444' opacity='.55'/>")
    s.append("<rect x='290' y='250' width='190' height='30' fill='#EF4444' opacity='.25'/>")
    s.append("<text x='48' y='243' font-size='17' fill='#FCA5A5' font-family='Inter'>blind spot: MDE95 = 2 mm</text>")
    for i in range(6):
        for j in range(6):
            s.append(f"<rect x='{60+i*80-7}' y='{60+j*80-7}' width='14' height='14' rx='3' fill='#E2E8F0'/>")
            if shifted:
                s.append(f"<rect x='{60+i*80+33}' y='{60+j*80+33}' width='14' height='14' rx='3' fill='none' stroke='#22D3EE' stroke-width='3'/>")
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
    C = V3["calibration"]["pred_single"]
    ca2, th2, sg = V3S["cert_alloc_2"], V3S["fixed_thirds"], V3S["single"]
    saved = 100 * (1 - ca2["extra_measurements_per_plan"] / 2)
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
            "<tspan fill='#22D3EE'>Blind</tspan></text>"
            "<text x='302' y='190' font-family='Inter,Segoe UI,Arial,sans-serif' font-size='26' fill='#94A3B8'>"
            "Detect the unseen. Measure with confidence.</text></svg>")
        # --- thumbnail 3:2
        th = f"""<div class='bg' style='width:1500px;height:1000px;padding:80px;position:relative'>
          <div style='position:absolute;right:70px;top:170px'>{leaf_svg(600, 600, False)}</div>
          <div style='margin-top:110px'>{wordmark(92, False)}</div>
          <h1 style='font-size:50px;margin-top:56px;max-width:760px;line-height:1.18'>Which errors can your QA measurement
          <span class='rd'>not</span> see?</h1>
          <p style='font-size:27px;margin-top:26px;max-width:740px;line-height:1.45;color:#CBD5E1'>A plan-specific
          <b class='cy'>Blind-Spot Certificate</b> for detector-array QA: minimum detectable MLC/jaw error per leaf row,
          computed before delivery and checked on independent, pre-registered simulations.</p>
          <div style='margin-top:40px'><span class='tag'>Research prototype · synthetic data · not a medical device</span></div>
          <div class='label'>Concept illustration</div></div>"""
        render(pw, th, 1500, 1000, M / "thumbnail" / "doseblind_thumbnail_1500x1000.png")
        bn = f"""<div class='bg' style='width:1920px;height:640px;padding:70px 90px;position:relative'>
          <div style='position:absolute;right:120px;top:50px'>{leaf_svg(540, 540, False)}</div>
          <div style='margin-top:80px'>{wordmark(100)}</div>
          <p style='font-size:30px;margin-top:40px;color:#CBD5E1'>Blind-Spot Certificate for detector-array radiotherapy QA</p></div>"""
        render(pw, bn, 1920, 640, M / "thumbnail" / "doseblind_banner_1920x640.png")
        # --- problem infographic
        pr = f"""<div class='bg' style='width:1500px;height:1000px;padding:60px 70px;position:relative'>
          <div class='tag'>The problem</div>
          <h1 style='font-size:52px;margin-top:22px'>A passing QA result does not tell you <span class='cy'>what the array could not see</span></h1>
          <div style='display:flex;gap:50px;margin-top:40px;align-items:center'>
            <div>{leaf_svg(540, 540, False)}</div>
            <div style='font-size:27px;line-height:1.5;max-width:720px'>
              <p><b class='cy'>1 · Sparse sampling.</b> Detectors sit 5–10 mm apart; an MLC leaf is about 5 mm wide.</p><br>
              <p><b class='cy'>2 · Area averaging + noise.</b> Each reading smooths sharp dose edges.</p><br>
              <p><b class='rd'>3 · Plan-specific blind spots.</b> A leaf row that falls between detector rows can move by
              millimetres without producing any flag.</p><br>
              <p class='mu' style='font-size:23px'>On {V3['n_scenarios']} fresh synthetic plans, one array measurement detected
              <b style='color:#F0FDFF'>{100*sg['sensitivity'][0]:.1f}%</b> of relevant leaf/jaw errors, but only
              <b style='color:#F0FDFF'>{100*sg['by_type']['single_leaf']:.1f}%</b> of single-leaf errors.</p>
            </div></div>
          <div class='label'>Concept illustration · numbers from DoseBlind V3 synthetic experiments</div></div>"""
        render(pw, pr, 1500, 1000, M / "infographics" / "infographic_problem.png")
        # --- solution infographic
        steps = [("Hypothesise", "Physical error library: every leaf row × bank and both jaws, ±0.5–3 mm edge shifts."),
                 ("Simulate the array", "Each hypothesis → area-averaged detector response + declared noise model."),
                 ("Certify", "Detection probability and MDE95 per location; blind spot if MDE95 &gt; 1 mm."),
                 ("Allocate", "0, 1 or 2 supplementary shifted measurements per plan, only where needed.")]
        cards = "".join(f"<div class='card' style='flex:1'><div style='font-size:54px;font-weight:800' class='cy'>{i+1}</div>"
                        f"<div style='font-size:29px;font-weight:700;margin:8px 0 12px'>{a}</div>"
                        f"<div style='font-size:21px;line-height:1.45;color:#CBD5E1'>{b}</div></div>" for i, (a, b) in enumerate(steps))
        so = f"""<div class='bg' style='width:1500px;height:1000px;padding:60px 70px;position:relative'>
          <div class='tag'>Our solution</div>
          <h1 style='font-size:50px;margin-top:22px'>Certify the measurement's blind spots <span class='cy'>before</span> delivery</h1>
          <div style='display:flex;gap:24px;margin-top:46px'>{cards}</div>
          <div class='card' style='margin-top:34px;font-size:23px;line-height:1.55'>
            Pre-registered, independent test ({V3['n_scenarios']} plans, {V3['n_relevant_errors']} relevant errors):
            certificate predictions AUC <b class='cy'>{C['auc']:.3f}</b>, calibration error {C['ece']:.3f}.
            Allocation matched "always two extra measurements" ({100*th2['sensitivity'][0]:.1f}% vs {100*ca2['sensitivity'][0]:.1f}%)
            with <b class='cy'>{saved:.0f}% fewer</b> supplementary deliveries.<br><span class='or'>Not better than the standard
            half-spacing shift at a one-measurement budget (primary endpoint not met); weaker for error shapes outside its library.</span></div>
          <div class='label'>Results from results/v3/confirm_physical/summary.json</div></div>"""
        render(pw, so, 1500, 1000, M / "infographics" / "infographic_solution.png")
        box = lambda t, sub, c="#22D3EE": (f"<div class='card' style='border-color:{c};text-align:center;padding:18px'>"
                                           f"<div style='font-size:25px;font-weight:700;color:{c}'>{t}</div>"
                                           f"<div style='font-size:18px;color:#CBD5E1;margin-top:6px'>{sub}</div></div>")
        ar = f"""<div class='bg' style='width:1500px;height:1000px;padding:55px 70px;position:relative'>
          <div class='tag'>System architecture</div>
          <div style='display:grid;grid-template-columns:1fr 1fr 1fr;gap:26px;margin-top:40px'>
            {box('simulation/core.py', 'reference dose · detector array · measure()', '#14B8A6')}
            {box('simulation/physical.py', 'MLC leaf / leaf-group / bank / jaw edge-shift errors', '#14B8A6')}
            {box('Ground truth (isolated)', 'delivered dose — read only by measure() and metrics', '#EF4444')}
            {box('observability/certificate.py', 'hypothesis library · area averaging · noise model · MDE95 · allocation', '#22D3EE')}
            {box('PlanInfo only', 'the certificate never sees measurements or ground truth', '#22D3EE')}
            {box('simulation/metrics.py', 'flags · detection matching (evaluation only)', '#EF4444')}
            {box('experiments/v3_run.py', 'dev + pre-registered confirmatory evaluation, paired tests', '#F59E0B')}
            {box('results/v3/', 'CSV · summary.json · figures · post-hoc analyses', '#F59E0B')}
            {box('archive: ai/ + V2 results', 'V2 ML model kept as a compared baseline (null result)', '#64748B')}
            {box('app/streamlit_app.py', 'Certificate · V3 validation · V2 archive pages', '#14B8A6')}
            {box('tests/', 'pytest: physics, certificate, leakage, app workflow', '#14B8A6')}
            {box('docs/', 'protocol · method · literature & prior-art matrix', '#14B8A6')}
          </div>
          <p style='font-size:22px;margin-top:40px;color:#CBD5E1;line-height:1.5'>Data flow: plan + detector geometry →
          <b class='cy'>certificate</b> (MDE95 map, blind spots, 0/1/2 extra shifts) → simulated delivery (hidden) →
          measure() → evaluation against ground truth (experiments only).</p>
          <div class='label'>Architecture diagram of the implemented code</div></div>"""
        render(pw, ar, 1500, 1000, M / "infographics" / "system_architecture.png")
        wf = ["Planned dose<br>+ detector geometry", "Physical error library<br><span class='mu'>leaf rows · banks · jaws</span>",
              "Area-averaged<br>detector response", "Noise model →<br>detection probability",
              "MDE95 per location<br><span class='rd'>blind spots</span>", "Allocate 0/1/2<br>supplementary shifts",
              "Deliver &amp; measure<br><span class='mu'>(simulated)</span>", "Verify predictions on<br>independent data"]
        items = "".join(f"<div class='card' style='text-align:center;font-size:22px;padding:22px 10px;line-height:1.35'>"
                        f"<div class='cy' style='font-size:34px;font-weight:800'>{i+1}</div>{t}</div>" for i, t in enumerate(wf))
        wfh = f"""<div class='bg' style='width:1500px;height:620px;padding:50px 60px;position:relative'>
          <div class='tag'>How DoseBlind works</div>
          <div style='display:grid;grid-template-columns:repeat(4,1fr);gap:22px;margin-top:34px'>{items}</div>
          <div class='label'>Workflow of the implemented V3 method</div></div>"""
        render(pw, wfh, 1500, 620, M / "infographics" / "workflow_diagram.png")


if __name__ == "__main__":
    main()
