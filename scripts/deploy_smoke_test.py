"""Smoke-test a running DoseBlind AI server the way a deployed app is used.

Opens every page in headless Chromium and runs the Simulation Lab workflow. Fails if a Streamlit exception
box appears or a page does not render.

Usage: python scripts/deploy_smoke_test.py [URL]   (default http://localhost:8501)
"""
import os
import sys
import urllib.request

from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8501"
PAGES = ["Overview", "Simulation Lab", "AI Analysis", "Performance & Validation", "Scientific Background", "About"]
BUTTONS = ["Generate Scenario", "Run Initial Measurement", "Analyze Blind Spots", "Run AI Recommendation",
           "Perform Supplementary Measurement", "Compare Results"]


def idle(p, ms=1500):
    p.wait_for_timeout(500)
    p.wait_for_function("() => !document.querySelector('[data-testid=\"stStatusWidget\"]')", timeout=120_000)
    p.wait_for_timeout(ms)


def no_exception(p, where):
    n = p.locator("[data-testid='stException']").count()
    assert n == 0, f"Streamlit exception on {where}"


def main():
    health = urllib.request.urlopen(URL + "/_stcore/health", timeout=30).read().decode()
    assert health.strip() == "ok", health
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None)
        p = b.new_page(viewport={"width": 1600, "height": 1000})
        p.goto(URL)
        p.wait_for_selector("text=DoseBlind AI", timeout=120_000)
        idle(p)
        for pg in PAGES:
            p.locator("[data-testid='stSidebar']").get_by_text(pg, exact=True).click()
            idle(p)
            no_exception(p, pg)
            print("page ok:", pg)
        p.locator("[data-testid='stSidebar']").get_by_text("Simulation Lab", exact=True).click()
        idle(p)
        for btn in BUTTONS:
            p.get_by_role("button", name=btn).click()
            idle(p, 2000)
            no_exception(p, btn)
            print("button ok:", btn)
        assert p.get_by_text("Combined measurement results").count() > 0 or p.get_by_text("Compar").count() > 0
        b.close()
    print("DEPLOY SMOKE TEST PASSED", URL)


if __name__ == "__main__":
    main()
