"""Drive the REAL running Streamlit app with Playwright: screenshots + screen recording.

Usage:
  streamlit run app/streamlit_app.py --server.port 8599 &
  CHROME_PATH=/opt/pw-browsers/chromium python scripts/capture_app.py
Outputs: media/screenshots/*.png (1500x1000) + capture_timeline.json
Demo scenario (illustrative, chosen because it shows a deviation recovered by the AI-guided shift):
  multi_region field, 60 mm, spacing 10 mm, detector 0.8 mm, noise 1 %, 2 deviations, sigma 2.5 mm, 7 %, mixed, seed 3.
"""
import json
import os
import pathlib
import time

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
SHOTS = ROOT / "media" / "screenshots"
RAW = ROOT / "media" / "video_raw"
URL = "http://localhost:8599"
LOG = []
T0 = None


def mark(label):
    LOG.append({"t": round(time.time() - T0, 2), "event": label})


def wait_idle(p, extra=1200):
    p.wait_for_timeout(400)
    try:
        p.wait_for_selector("[data-testid='stStatusWidget']", state="detached", timeout=60000)
    except Exception:
        pass
    p.wait_for_timeout(extra)


def shot(p, name):
    p.screenshot(path=str(SHOTS / name))
    mark(f"screenshot {name}")


def nav(p, label):
    p.locator("[data-testid='stSidebar']").get_by_text(label, exact=True).click()
    wait_idle(p, 1500)
    mark(f"page {label}")


def click(p, name):
    p.get_by_role("button", name=name, exact=True).click()
    mark(f"click {name}")
    wait_idle(p, 1800)


def main():
    global T0
    SHOTS.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None)
        ctx = b.new_context(viewport={"width": 1500, "height": 1000}, device_scale_factor=1)
        p = ctx.new_page()
        T0 = time.time()
        p.goto(URL)
        p.wait_for_selector("text=Detect the unseen", timeout=90000)
        wait_idle(p, 2500)
        shot(p, "01_overview.png")
        p.mouse.move(1000, 600); p.mouse.wheel(0, 700); p.wait_for_timeout(1500)
        shot(p, "02_overview_status.png")
        nav(p, "Simulation Lab")
        # scenario controls
        fi = p.locator("input[aria-label='Field type']")
        fi.click(); p.wait_for_timeout(500)
        p.get_by_role("option", name="multi_region").click()
        wait_idle(p, 500)
        sl = p.locator("[data-testid='stSlider']").filter(has_text="Detector spacing").get_by_role("slider")
        sl.focus(); p.keyboard.press("ArrowRight"); wait_idle(p, 300); sl.focus(); p.keyboard.press("ArrowRight")
        wait_idle(p, 600)
        seed = p.locator("[data-testid='stNumberInput']").filter(has_text="Random seed").locator("input")
        seed.fill("3"); seed.press("Enter")
        wait_idle(p, 1500)
        mark("controls set")
        shot(p, "03_lab_controls.png")
        click(p, "Generate Scenario")
        click(p, "Run Initial Measurement")
        shot(p, "04_lab_initial_measurement.png")
        click(p, "Analyze Blind Spots")
        p.mouse.wheel(0, 900); p.wait_for_timeout(1500)
        shot(p, "05_lab_risk_map.png")
        click(p, "Run AI Recommendation")
        p.mouse.wheel(0, 900); p.wait_for_timeout(1500)
        shot(p, "06_lab_recommendation.png")
        click(p, "Perform Supplementary Measurement")
        click(p, "Compare Results")
        p.mouse.wheel(0, 3000); p.wait_for_timeout(1500)
        shot(p, "07_lab_comparison.png")
        p.mouse.wheel(0, -6000); p.wait_for_timeout(800)
        p.get_by_text("Show simulation ground truth").click()
        wait_idle(p, 2000)
        p.mouse.wheel(0, 250); p.wait_for_timeout(1200)
        shot(p, "08_lab_ground_truth.png")
        nav(p, "AI Analysis")
        shot(p, "09_ai_analysis.png")
        p.mouse.wheel(0, 900); p.wait_for_timeout(1500)
        shot(p, "10_ai_ranking.png")
        nav(p, "Performance & Validation")
        p.mouse.move(1000, 600); p.mouse.wheel(0, 250); p.wait_for_timeout(1500)
        shot(p, "11_performance.png")
        p.mouse.move(1000, 600); p.mouse.wheel(0, 700); p.wait_for_timeout(1500)
        shot(p, "12_performance_table.png")
        nav(p, "Scientific Background")
        shot(p, "13_science.png")
        nav(p, "About")
        shot(p, "14_about.png")
        p.wait_for_timeout(1000)
        ctx.close()
        b.close()
    (SHOTS / "capture_timeline.json").write_text(json.dumps(LOG, indent=1))
    print("done", len(LOG), "events")


if __name__ == "__main__":
    main()
