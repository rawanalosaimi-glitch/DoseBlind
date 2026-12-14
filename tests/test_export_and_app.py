import json
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_results_files_consistent():
    sm = ROOT / "results" / "summary_metrics.json"
    csv = ROOT / "results" / "experiment_results.csv"
    if not sm.exists():
        pytest.skip("experiments not run")
    import pandas as pd
    s = json.loads(sm.read_text())
    df = pd.read_csv(csv)
    for split in ("test", "stress", "confirm", "confirm_stress"):
        d = df[df.split == split]
        assert s[split]["n_scenarios"] == d.scenario.nunique()
        for st, v in s[split]["strategies"].items():
            dd = d[d.strategy == st]
            sens = dd.n_detected.sum() / dd.n_deviations.sum()
            assert abs(sens - v["sensitivity"][0]) < 1e-9
            assert v["sensitivity"][1] <= v["sensitivity"][0] <= v["sensitivity"][2]


def test_equal_budget():
    csv = ROOT / "results" / "experiment_results.csv"
    if not csv.exists():
        pytest.skip("experiments not run")
    import pandas as pd
    df = pd.read_csv(csv)
    assert (df[df.strategy == "single"].n_measurements == 1).all()
    assert (df[df.strategy != "single"].n_measurements == 2).all()


def test_streamlit_app_smoke():
    """Run the app headless with Streamlit's testing API and click through the workflow."""
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / "app" / "streamlit_app.py"), default_timeout=120)
    at.run()
    assert not at.exception
    at.sidebar.radio[0].set_value("V2 Lab (AI shift)").run()
    labels = ["Generate Scenario", "Run Initial Measurement", "Analyze Blind Spots", "Run AI Recommendation",
              "Perform Supplementary Measurement", "Compare Results"]
    for lab in labels:
        btn = [b for b in at.button if b.label == lab]
        assert btn, lab
        btn[0].click().run()
        assert not at.exception, (lab, at.exception)
    assert "compare" in at.session_state
    for p in ["V2 AI Analysis", "V2 Validation", "Scientific Background", "About", "Overview", "V3 Validation", "Blind-Spot Certificate"]:
        at.sidebar.radio[0].set_value(p).run()
        assert not at.exception, p
    at.sidebar.radio[0].set_value("V2 Lab (AI shift)").run()
    [b for b in at.button if b.label == "Reset Scenario"][0].click().run()
    assert "scn" not in at.session_state


def test_export_zip_contents():
    import io, zipfile
    from app.export import export_zip
    from simulation.core import ScenarioConfig, make_scenario, measure
    s = make_scenario(ScenarioConfig(seed=2))
    data = export_zip(s, measure(s), measure(s, (3.0, 3.0)))
    z = zipfile.ZipFile(io.BytesIO(data))
    names = set(z.namelist())
    assert {"scenario.json", "initial_measurement.csv", "supplementary_measurement.csv", "reference_dose_pct.csv"} <= names
    meta = json.loads(z.read("scenario.json"))
    assert meta["config"]["seed"] == 2
    assert b"deviation" not in z.read("initial_measurement.csv")  # no ground truth exported


def test_certificate_page_workflow():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / "app" / "streamlit_app.py"), default_timeout=120)
    at.run()
    at.sidebar.radio[0].set_value("Blind-Spot Certificate").run()
    [b for b in at.button if b.label == "Compute certificate"][0].click().run()
    assert not at.exception, at.exception
    assert "cert_key" in at.session_state
    [b for b in at.button if b.label == "Deliver, measure and compare"][0].click().run()
    assert not at.exception, at.exception
    res, peak = at.session_state["inj"]
    assert len(res) == 4 and peak > 0
    for r in at.radio:
        if r.label == "Dataset":
            for opt in r.options:
                r.set_value(opt).run()
                assert not at.exception
