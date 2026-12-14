"""Drive the REAL running Streamlit app with Playwright: screenshots + screen recording.

Usage:
  streamlit run app/streamlit_app.py --server.port 8599 &
  CHROME_PATH=/opt/pw-browsers/chromium python scripts/capture_app.py
Outputs: media/screenshots/*.png (1500x1000) + capture_timeline.json
V3 demo plan (illustrative, chosen because the certificate's remaining blind spot is easy to show):
  rectangular field, 60 mm, plan seed 11, spacing 10 mm, detector 2.5 mm, noise 0.5 %.
  Injected test error: single leaf, row y = +22.5 mm, right bank, +1 mm (the weakest location).
The V2 screenshots are kept in media/screenshots/archive_v2/.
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
        p.mouse.move(1000, 600); p.mouse.wheel(0, 650); p.wait_for_timeout(1500)
        shot(p, "02_overview_results.png")
        nav(p, "Blind-Spot Certificate")
        click(p, "Compute certificate")
        p.mouse.move(1000, 600); p.mouse.wheel(0, 330); p.wait_for_timeout(1500)
        shot(p, "03_certificate_summary.png")
        p.mouse.wheel(0, 360); p.wait_for_timeout(1500)
        shot(p, "04_certificate_map_recommended.png")
        p.get_by_text("Initial array only", exact=True).first.click(); wait_idle(p, 1800)
        shot(p, "05_certificate_map_initial.png")
        p.get_by_text("With recommended supplementary measurements", exact=True).first.click(); wait_idle(p, 1500)
        p.mouse.wheel(0, 900); p.wait_for_timeout(1200)
        click(p, "Deliver, measure and compare")
        p.mouse.move(1000, 600); p.mouse.wheel(0, 2000); p.wait_for_timeout(1500)
        shot(p, "06_certificate_injected_error.png")
        p.mouse.wheel(0, -4000); p.wait_for_timeout(800)
        p.get_by_text("High assurance (T = 0.92)", exact=True).click(); wait_idle(p, 1800)
        p.mouse.move(1000, 600); p.mouse.wheel(0, 330); p.wait_for_timeout(1500)
        shot(p, "07_certificate_high_assurance.png")
        nav(p, "V3 Validation")
        shot(p, "08_v3_validation.png")
        p.mouse.move(1000, 600); p.mouse.wheel(0, 600); p.wait_for_timeout(1500)
        shot(p, "09_v3_paired_calibration.png")
        p.mouse.wheel(0, 700); p.wait_for_timeout(1500)
        shot(p, "10_v3_tradeoff_figure.png")
        nav(p, "V2 Validation")
        p.mouse.move(1000, 600); p.mouse.wheel(0, 250); p.wait_for_timeout(1500)
        shot(p, "11_v2_validation_archive.png")
        nav(p, "Scientific Background")
        shot(p, "12_science.png")
        nav(p, "About")
        shot(p, "13_about.png")
        p.wait_for_timeout(1000)
        ctx.close()
        b.close()
    (SHOTS / "capture_timeline.json").write_text(json.dumps(LOG, indent=1))
    print("done", len(LOG), "events")


if __name__ == "__main__":
    main()
