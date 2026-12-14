"""DoseBlind AI - interactive research prototype (Streamlit).

Run:  streamlit run app/streamlit_app.py
"""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import joblib  # noqa: E402

from ai.features import FEATURE_NAMES, compute_features  # noqa: E402
from ai.selection import recommend  # noqa: E402
from app import viz  # noqa: E402
from simulation.core import (FIELD_TYPES, DetectorConfig, DeviationConfig, Observation,  # noqa: E402
                             ScenarioConfig, candidate_shifts, make_scenario, measure)
from simulation.metrics import evaluate  # noqa: E402

st.set_page_config(page_title="DoseBlind AI", page_icon=os.path.join(ROOT, "media", "logo", "doseblind_icon_64.png")
                   if os.path.exists(os.path.join(ROOT, "media", "logo", "doseblind_icon_64.png")) else None,
                   layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.4rem; max-width: 1400px;}
h1, h2, h3 {letter-spacing: -0.01em;}
.db-hero {background: linear-gradient(120deg,#0B1426 0%,#0E2A3F 60%,#0B3B47 100%); border:1px solid #1E3A5F;
          border-radius:16px; padding:28px 32px; margin-bottom:18px;}
.db-hero h1 {color:#F0FDFF; margin:0; font-size:2.4rem;}
.db-hero p.tag {color:#22D3EE; font-size:1.15rem; margin:4px 0 0 0;}
.db-card {background:#111D33; border:1px solid #1E3A5F; border-radius:12px; padding:16px 18px; height:100%;}
.db-card h4 {color:#22D3EE; margin-top:0;}
.db-warn {background:#2A1A0B; border-left:4px solid #F59E0B; padding:10px 14px; border-radius:6px; color:#FDE68A;}
.db-note {background:#0E2A3F; border-left:4px solid #22D3EE; padding:10px 14px; border-radius:6px;}
.db-step {display:inline-block; background:#0E3A5A; color:#E2E8F0; padding:4px 10px; border-radius:999px; margin:2px; font-size:0.85rem;}
</style>
""", unsafe_allow_html=True)

DISCLAIMER = ("Research prototype using synthetic simulated data only. Not a medical device, not clinically "
              "validated, and not for clinical decision-making.")


@st.cache_resource
def load_model():
    p = os.path.join(ROOT, "models", "risk_model.joblib")
    if not os.path.exists(p):
        return None
    return joblib.load(p)


@st.cache_data
def load_summary():
    p = os.path.join(ROOT, "results", "summary_metrics.json")
    return json.load(open(p)) if os.path.exists(p) else None


MODEL = load_model()
ss = st.session_state

# ------------------------------------------------------------------ sidebar
logo = os.path.join(ROOT, "media", "logo", "doseblind_logo_horizontal.png")
if os.path.exists(logo):
    st.sidebar.image(logo, width="stretch")
PAGES = ["Overview", "Simulation Lab", "AI Analysis", "Performance & Validation",
         "Scientific Background", "About"]
page = st.sidebar.radio("Navigate", PAGES, key="page")
st.sidebar.caption(DISCLAIMER)
if MODEL is None:
    st.sidebar.error("Trained model not found. Run: python -m experiments.train_model")


# ------------------------------------------------------------------ helpers
def cfg_from_controls(c) -> ScenarioConfig:
    return ScenarioConfig(
        field_type=c["field_type"], field_size=c["field_size"], seed=int(c["seed"]),
        detector=DetectorConfig(spacing=c["spacing"], size=c["size"], noise_rel=c["noise"] / 100.0),
        deviations=DeviationConfig(n_min=c["n_err"], n_max=c["n_err"],
                                   sigma_range=(c["err_sigma"], c["err_sigma"] + 1e-6),
                                   extended_prob=0.0,
                                   amp_range=(c["err_amp"], c["err_amp"] + 1e-6),
                                   hot_prob={"hot spots": 1.0, "cold spots": 0.0, "mixed": 0.5}[c["polarity"]]),
        max_shift=c["max_shift"])


def reset():
    for k in ["scn", "m0", "risk", "rec", "m1", "compare", "blind"]:
        ss.pop(k, None)


def stage():
    return [k for k in ["scn", "m0", "blind", "rec", "m1", "compare"] if k in ss]


# ------------------------------------------------------------------ pages
def page_overview():
    st.markdown("""<div class="db-hero"><h1>DoseBlind AI</h1>
    <p class="tag">Detect the unseen. Measure with confidence.</p>
    <p style="color:#CBD5E1;margin-top:10px;">A simulation research prototype that tests whether AI can choose
    where to place <b>one supplementary detector-array measurement</b> during radiotherapy QA, so that localised dose
    deviations falling between detectors are more likely to be measured. <b>Pre-registered result: in this
    simulation it was not better than the standard half-spacing shift.</b></p></div>""", unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.markdown("""<div class="db-card"><h4>The problem</h4>Detector arrays sample a dose distribution at
    discrete points (typically millimetres apart) and average over each detector's sensitive area. A small hot or cold
    spot that falls between detectors can be under-sampled and pass QA unnoticed.</div>""", unsafe_allow_html=True)
    c2.markdown("""<div class="db-card"><h4>Our approach</h4>After the initial measurement, a trained
    gradient-boosted ensemble estimates where an out-of-tolerance deviation is still plausible, using only plan
    information, geometry and measured residuals. A coverage optimiser then ranks every feasible whole-array
    translation and recommends one.</div>""", unsafe_allow_html=True)
    c3.markdown("""<div class="db-card"><h4>What it is not</h4>Not a treatment planning system, not a dose
    reconstruction tool, not a medical device and not clinically validated. All results come from a transparent
    2-D synthetic simulation and are reported with their limitations.</div>""", unsafe_allow_html=True)
    st.subheader("Scientific workflow")
    st.markdown("".join(f'<span class="db-step">{i+1}. {s}</span>' for i, s in enumerate([
        "Reference (planned) dose", "Hidden delivered dose with synthetic deviations",
        "Initial array measurement (area-averaged + noise)", "Residuals vs. expected readings",
        "AI risk map from observable features", "Rank feasible array translations",
        "One supplementary measurement", "Combined evaluation vs. baselines"])), unsafe_allow_html=True)
    fig = os.path.join(ROOT, "media", "infographics", "workflow_diagram.png")
    if os.path.exists(fig):
        st.image(fig, width="stretch")
    s = load_summary()
    st.subheader("Project status")
    if s and "confirm" in s:
        S = s["confirm"]["strategies"]
        a, f, h = S["ai"]["sensitivity"], S["fixed_half"]["sensitivity"], S["single"]["sensitivity"]
        P = s["confirm"]["paired_ai_vs"]["ai_minus_fixed_half"]
        A = s["confirm"]["ai_status_analysis"]
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Confirmatory scenarios (independent)", s["confirm"]["n_scenarios"])
        k2.metric("Sensitivity, single measurement", f"{100*h[0]:.1f}%")
        k3.metric("Sensitivity, + half-spacing shift", f"{100*f[0]:.1f}%")
        k4.metric("Sensitivity, + AI-guided shift", f"{100*a[0]:.1f}%", f"{100*(a[0]-f[0]):+.1f} pts vs half-shift",
                  delta_color="off")
        st.markdown(
            f'<div class="db-warn"><b>Honest result.</b> On the pre-registered confirmatory set, AI-guided selection '
            f'was <b>not better</b> than the standard half-spacing shift: Δ = {P["sensitivity_difference"][0]:+.3f} '
            f'(95% CI {P["sensitivity_difference"][1]:+.3f} to {P["sensitivity_difference"][2]:+.3f}; scenario-level '
            f'p = {P["cluster_signflip_p"]:.2f}). No statistically significant difference was demonstrated; this alone '
            f'does not establish equivalence. The AI was inconclusive in {A["n_inconclusive"]} of {A["n_scenarios"]} '
            f'scenarios. Recommended default: the half-spacing shift.</div>', unsafe_allow_html=True)
        st.caption("Computed by experiments/run_experiments.py on synthetic scenarios evaluated once under "
                   "docs/Confirmatory_Protocol.md (details on the Performance page). Simulation evidence only.")
    else:
        st.info("Run `python -m experiments.run_experiments` to generate validation results.")
    st.markdown(f'<div class="db-warn">{DISCLAIMER}</div>', unsafe_allow_html=True)


def controls():
    with st.expander("Scenario & detector controls", expanded="scn" not in ss):
        a, b, c, d = st.columns(4)
        ctl = {}
        ctl["field_type"] = a.selectbox("Field type", FIELD_TYPES, index=0)
        ctl["field_size"] = a.slider("Field size (mm)", 30.0, 80.0, 60.0, 1.0)
        ctl["seed"] = a.number_input("Random seed", 0, 10_000_000, 7, 1)
        ctl["spacing"] = b.select_slider("Detector spacing (mm)", [5.0, 6.0, 7.0, 8.0, 10.0], 7.0)
        ctl["size"] = b.select_slider("Detector size (mm, square side)", [0.8, 1.5, 2.5, 4.0, 5.0], 0.8)
        ctl["noise"] = b.slider("Measurement noise (1 sd, % of reading)", 0.0, 3.0, 1.0, 0.1)
        ctl["n_err"] = c.slider("Number of deviations", 0, 4, 2)
        ctl["err_sigma"] = c.slider("Deviation size σ (mm)", 1.0, 12.0, 2.5, 0.5)
        ctl["err_amp"] = c.slider("Deviation magnitude (% of D_ref,max)", 2.0, 15.0, 7.0, 0.5)
        ctl["polarity"] = d.selectbox("Deviation type", ["mixed", "hot spots", "cold spots"])
        ctl["max_shift"] = d.slider("Permitted array translation per axis (mm)", 1.0, 10.0, 10.0, 1.0)
        d.caption("Translations are limited to [0, min(permitted, spacing)) on each axis in 1 mm steps.")
        if ctl["size"] > ctl["spacing"] / 1.2:
            st.warning("Detector size is close to the spacing; this geometry is unusual.")
    return ctl


def page_lab():
    st.title("Interactive Simulation Lab")
    st.caption("Dose in % of the reference maximum (D_ref,max); coordinates in mm at the measurement plane. " + DISCLAIMER)
    ctl = controls()
    b = st.columns(4) + st.columns(4)
    if b[0].button("Generate Scenario", type="primary", width="stretch"):
        reset()
        try:
            cfg = cfg_from_controls(ctl)
            ss.scn = make_scenario(cfg)
            ss.ctl = ctl
        except ValueError as e:
            st.error(f"Invalid parameters: {e}")
    if b[1].button("Run Initial Measurement", width="stretch", disabled="scn" not in ss):
        ss.m0 = measure(ss.scn, (0.0, 0.0))
        for k in ["blind", "rec", "m1", "compare"]:
            ss.pop(k, None)
    if b[2].button("Analyze Blind Spots", width="stretch", disabled="m0" not in ss or MODEL is None):
        obs = Observation(ss.scn.plan, [ss.m0])
        t = time.perf_counter()
        p, sd, mask = MODEL.risk_map(obs)
        F, idx = compute_features(obs)
        dist = np.full(mask.size, np.nan); dist[idx] = F[:, 0]
        ss.blind = {"p": p, "sd": sd, "mask": mask, "dist": dist.reshape(mask.shape),
                    "ms": (time.perf_counter() - t) * 1000, "F": F, "idx": idx}
    if b[3].button("Run AI Recommendation", width="stretch", disabled="blind" not in ss):
        obs = Observation(ss.scn.plan, [ss.m0])
        t = time.perf_counter()
        ss.rec = recommend(obs, "ai", model=MODEL)
        ss.rec_ms = (time.perf_counter() - t) * 1000
        ss.pop("m1", None); ss.pop("compare", None)
    if b[4].button("Perform Supplementary Measurement", width="stretch", disabled="rec" not in ss):
        ss.m1 = measure(ss.scn, ss.rec.shift)
    if b[5].button("Compare Results", width="stretch", disabled="m1" not in ss):
        obs = Observation(ss.scn.plan, [ss.m0])
        rows = []
        for stg, label in [("single", "Single measurement (1 meas.)"), ("random", "Random shift"),
                           ("fixed_half", "Half-spacing shift"), ("heuristic_geom", "Geometry/gradient heuristic"),
                           ("heuristic_resid", "Residual heuristic"), ("ai", "AI-guided")]:
            r = recommend(obs, stg, model=MODEL)
            ms = [ss.m0] if r.shift is None else [ss.m0, measure(ss.scn, r.shift)]
            ev = evaluate(ss.scn, ms)
            rows.append({"Strategy": label, "Measurements": len(ms),
                         "Shift (mm)": "-" if r.shift is None else f"({r.shift[0]:.0f}, {r.shift[1]:.0f})",
                         "Deviations detected": f"{ev['n_detected']}/{ev['n_deviations']}",
                         "True flags": ev["true_flags"], "False flags": ev["false_flags"]})
        ss.compare = pd.DataFrame(rows)
    if b[6].button("Reset Scenario", width="stretch"):
        reset()
    exp_disabled = "m0" not in ss
    if not exp_disabled:
        b[7].download_button("Export Results", data=export_bytes(), file_name="doseblind_scenario_export.zip",
                             mime="application/zip", width="stretch")
    else:
        b[7].button("Export Results", disabled=True, width="stretch")

    st.markdown("**Progress:** " + " → ".join(
        (f"✅ {n}" if k in ss else f"⬜ {n}") for k, n in [("scn", "Scenario"), ("m0", "Initial"), ("blind", "Blind spots"),
                                                        ("rec", "Recommendation"), ("m1", "Supplementary"), ("compare", "Compare")]))
    if "scn" not in ss:
        st.info("Set the controls and press **Generate Scenario**.")
        return
    scn = ss.scn
    g, tol = scn.plan.grid, scn.plan.config.tolerance
    show_truth = st.toggle("Show simulation ground truth (retrospective demonstration only; never used by the AI)", False)
    c1, c2 = st.columns(2)
    f1 = viz.heat(scn.plan.reference, g, "Reference (planned) dose")
    if "m0" in ss:
        viz.add_detectors(f1, ss.m0, tol)
    if "m1" in ss:
        viz.add_detectors(f1, ss.m1, tol, name="Supplementary array", color=viz.ORANGE, symbol="diamond")
    if show_truth:
        viz.add_truth(f1, scn.truth.deviations)
    c1.plotly_chart(f1, width="stretch")
    if show_truth:
        f2 = viz.heat(scn.truth.deviation_map, g, "GROUND TRUTH: delivered − reference", viz.DEV_CS,
                      "Dose difference (% of D_ref,max)",
                      zmin=-max(3.0, float(np.abs(scn.truth.deviation_map).max())),
                      zmax=max(3.0, float(np.abs(scn.truth.deviation_map).max())))
        if "m0" in ss:
            viz.add_detectors(f2, ss.m0, tol, show_flags=True)
        if "m1" in ss:
            viz.add_detectors(f2, ss.m1, tol, name="Supplementary array", color=viz.ORANGE, symbol="diamond")
        c2.plotly_chart(f2, width="stretch")
    elif "m0" in ss:
        c2.plotly_chart(viz.residual_scatter(ss.m0, tol), width="stretch")
    else:
        c2.info("Run the initial measurement to see detector residuals.")
    if "m0" in ss:
        m = ss.m0
        k = st.columns(4)
        k[0].metric("Detectors in evaluated region", int(m.valid.sum()))
        k[1].metric("Flagged detectors (initial)", int(m.flags(tol).sum()))
        k[2].metric("Max |residual| (initial)", f"{np.max(np.abs(m.residual[m.valid])) if m.valid.any() else 0:.2f}%")
        k[3].metric("Action threshold τ", f"{tol:g}% of D_ref,max")
    if "blind" in ss:
        bl = ss.blind
        c3, c4 = st.columns(2)
        f3 = viz.heat(bl["p"], g, "AI risk p(x) of an UNDETECTED out-of-tolerance deviation", viz.RISK_CS,
                      "Calibrated probability", 0, max(0.2, float(np.nanmax(bl["p"]))))
        viz.add_detectors(f3, ss.m0, tol, show_flags=False, size=5)
        if "rec" in ss:
            from simulation.core import detector_positions
            pos = detector_positions(scn.plan.config.detector, ss.rec.shift)
            inr = scn.plan.reference.ravel()[np.clip(np.rint(pos[:, 1] + g.half_width).astype(int), 0, g.n - 1) * g.n
                                             + np.clip(np.rint(pos[:, 0] + g.half_width).astype(int), 0, g.n - 1)] >= 10
            f3.add_trace(go.Scatter(x=pos[inr, 0], y=pos[inr, 1], mode="markers", name="Recommended array position",
                                    marker=dict(symbol="diamond-open", size=7, color=viz.ORANGE)))
        c3.plotly_chart(f3, width="stretch")
        f4 = viz.heat(bl["dist"], g, "Geometric under-sampling: distance to nearest detector", viz.RISK_CS, "mm")
        c4.plotly_chart(f4, width="stretch")
        st.caption(f"Risk map computed in {bl['ms']:.0f} ms from observable features only "
                   "(reference dose, detector geometry, residuals, noise model).")
    if "rec" in ss:
        r = ss.rec
        box = {"ok": st.success, "low_evidence": st.warning, "not_distinguishable": st.warning}[r.status]
        box(f"**Recommended whole-array translation: Δx = {r.shift[0]:.0f} mm, Δy = {r.shift[1]:.0f} mm** "
            f"(status: {r.status}). {r.message}")
    if "m1" in ss:
        st.subheader("Combined measurement results")
        m0, m1 = ss.m0, ss.m1
        k = st.columns(3)
        k[0].metric("Flags: initial", int(m0.flags(tol).sum()))
        k[1].metric("Flags: supplementary", int(m1.flags(tol).sum()))
        k[2].metric("Total detector readings", int(m0.valid.sum() + m1.valid.sum()))
        st.caption("A flag is a confirmed measurement finding (|measured − expected| ≥ τ). "
                   "AI risk alone is never reported as a finding.")
    if "compare" in ss:
        st.subheader("Retrospective comparison on this scenario (uses ground truth for scoring only)")
        st.dataframe(ss.compare, width="stretch", hide_index=True)
        st.caption("One scenario is anecdotal; see Performance & Validation for the pre-registered confirmatory statistics.")


def export_bytes():
    from app.export import export_zip
    return export_zip(ss.scn, ss.get("m0"), ss.get("m1"), ss.get("rec"), ss.get("compare"), DISCLAIMER)


def page_ai():
    st.title("AI Analysis")
    if "blind" not in ss:
        st.info("Go to **Simulation Lab** and run: Generate Scenario → Run Initial Measurement → Analyze Blind Spots "
                "→ Run AI Recommendation.")
        return
    bl, scn = ss.blind, ss.scn
    p = bl["p"][bl["mask"]]
    k = st.columns(4)
    k[0].metric("Max predicted risk", f"{np.max(p):.2f}")
    k[1].metric("Points with p ≥ 0.5", int((p >= 0.5).sum()))
    k[2].metric("Mean ensemble spread (sd)", f"{np.nanmean(bl['sd'][bl['mask']]):.3f}")
    k[3].metric("Points evaluated (D_ref ≥ 10%)", int(bl["mask"].sum()))
    c1, c2 = st.columns(2)
    c1.plotly_chart(viz.heat(bl["sd"], scn.plan.grid, "Ensemble disagreement (epistemic-uncertainty proxy)",
                             viz.RISK_CS, "sd of member probabilities"), width="stretch")
    if "rec" in ss:
        r = ss.rec
        c2.plotly_chart(viz.candidate_map(r), width="stretch")
        order = np.argsort(-r.scores)[:10]
        st.subheader("Candidate ranking (top 10 of %d feasible translations)" % len(r.scores))
        st.dataframe(pd.DataFrame({"Rank": np.arange(1, len(order) + 1),
                                   "Δx (mm)": r.candidates[order, 0], "Δy (mm)": r.candidates[order, 1],
                                   "Risk-weighted coverage score": np.round(r.scores[order], 3)}),
                     hide_index=True, width="stretch")
        st.markdown(f"**Recommended translation:** Δx = {r.shift[0]:.0f} mm, Δy = {r.shift[1]:.0f} mm — status "
                    f"`{r.status}`. {r.message}  \nSelection time: {ss.get('rec_ms', 0):.0f} ms.")
        if r.status != "ok":
            st.warning("Evidence is insufficient for a region-specific recommendation. DoseBlind AI reports this "
                       "instead of inventing certainty.")
    else:
        c2.info("Press **Run AI Recommendation** in the Simulation Lab to rank candidate positions.")
    st.subheader("Input features at the highest-risk points")
    F, idx = bl["F"], bl["idx"]
    top = np.argsort(-p)[:8]
    st.dataframe(pd.DataFrame(F[top], columns=FEATURE_NAMES).round(2).assign(predicted_risk=np.round(p[top], 3)),
                 width="stretch", hide_index=True)
    tr = MODEL.meta.get("test_pixel_metrics", {}) if MODEL is not None else {}
    if tr:
        imp = tr.get("permutation_importance_delta_AP", {})
        fig = go.Figure(go.Bar(x=list(imp.values())[:10][::-1], y=list(imp.keys())[:10][::-1], orientation="h",
                               marker_color=viz.CYAN))
        fig.update_layout(paper_bgcolor=viz.PANEL, plot_bgcolor=viz.NAVY, font=dict(color=viz.TEXT), height=360,
                          title="Permutation importance on development-test points (drop in average precision)",
                          margin=dict(l=140, r=20, t=50, b=40))
        st.plotly_chart(fig, width="stretch")
    st.subheader("Detected vs. potentially missed")
    if "m1" in ss:
        tol = scn.plan.config.tolerance
        st.write(f"Confirmed findings (flags) — initial: **{int(ss.m0.flags(tol).sum())}**, supplementary: "
                 f"**{int(ss.m1.flags(tol).sum())}**. High predicted risk in regions with no flag remains a "
                 "*potential* (unconfirmed) concern, not a detected deviation.")
    st.markdown('<div class="db-warn">Probabilities are learned from synthetic training distributions (Gaussian hot/cold '
                'spots, 4–12 % magnitude, 1.5–14 mm σ). They may not transfer to real clinical errors. Sparse '
                'measurements cannot reveal every unmeasured error; a low risk value is not a guarantee.</div>',
                unsafe_allow_html=True)


def page_perf():
    st.title("Performance & Validation")
    s = load_summary()
    if not s:
        st.error("No results found. Run `python -m experiments.run_experiments`.")
        return
    st.caption(s["note"] + " " + s["budget_note"] + " CI: " + s["ci_method"])
    names = {"single": "Single (1 meas.)", "random": "Random shift", "fixed_half": "Half-spacing shift",
             "heuristic_geom": "Geometry heuristic", "heuristic_resid": "Residual heuristic", "ai": "AI-guided",
             "ai_gated": "AI-gated policy", "oracle": "Oracle (not deployable)"}
    labels = {"confirm": "Confirmatory (independent, primary)", "confirm_stress": "Confirmatory stress (stripe deviations)",
              "test": "Development-test (NOT independent)", "stress": "Development stress (NOT independent)"}
    split = st.radio("Dataset", [k for k in labels if k in s], horizontal=True, format_func=labels.get)
    st.caption(s.get("splits", {}).get(split, ""))
    S = s[split]["strategies"]
    st.write(f"**{s[split]['n_scenarios']} scenarios, {s[split]['n_deviations']} injected deviations.**")
    metric = st.selectbox("Metric", ["sensitivity", "rescue_rate_of_initially_missed", "flag_precision",
                                     "control_false_alarm_rate", "missed_rate"])
    keys = [k for k in names if k in S and not (metric == "rescue_rate_of_initially_missed" and k == "single")]
    vals = [S[k][metric] for k in keys]
    st.plotly_chart(viz.bar_compare([names[k] for k in keys], [v[0] for v in vals], [v[1] for v in vals],
                                    [v[2] for v in vals], metric.replace("_", " ").capitalize() + " (95% CI)", "fraction"),
                    width="stretch")
    tab = pd.DataFrame([{"Strategy": names[k], "Measurements": S[k]["measurements_per_scenario"],
                         "Sensitivity": "%.3f [%.3f, %.3f]" % tuple(S[k]["sensitivity"]),
                         "Rescue of initially missed": "%.3f [%.3f, %.3f]" % tuple(S[k]["rescue_rate_of_initially_missed"]) if k != "single" else "-",
                         "Flag precision": "%.3f [%.3f, %.3f]" % tuple(S[k]["flag_precision"]),
                         "Control false-alarm rate": "%.3f [%.3f, %.3f]" % tuple(S[k]["control_false_alarm_rate"]),
                         "OOT area sampled": round(S[k]["mean_oot_sampled_fraction"], 3),
                         "Extra detections /100 suppl. meas.": round(S[k]["extra_deviations_detected_per_100_supplementary_measurements"], 1),
                         "Median selection time (ms)": round(S[k]["median_selection_runtime_ms"], 1)} for k in names if k in S])
    st.dataframe(tab, hide_index=True, width="stretch")
    st.subheader("Paired comparisons (same scenarios, same budget)")
    P = s[split]["paired_ai_vs"]
    st.dataframe(pd.DataFrame([{"Comparison": k.replace("ai_gated_minus_", "AI-gated − ").replace("ai_minus_", "AI − "),
                                "Δ sensitivity [95% CI]": "%+.3f [%+.3f, %+.3f]" % tuple(v["sensitivity_difference"]),
                                "Only first detected": v.get("ai_only_detected", v.get("ai_gated_only_detected")),
                                "Only second detected": v["other_only_detected"],
                                "Sign-flip p (scenario level)": "%.3g" % v["cluster_signflip_p"],
                                "Clustered McNemar p": "%.3g" % v["clustered_mcnemar_p"],
                                "Holm-adj. p": ("%.3g" % v["cluster_signflip_p_holm"]) if "cluster_signflip_p_holm" in v else "-",
                                "Exact McNemar p (assumes independence)": ("%.3g" % v["mcnemar_exact_p_independence_assumed"])
                                if "mcnemar_exact_p_independence_assumed" in v else "-"} for k, v in P.items()]),
                 hide_index=True, width="stretch")
    st.caption("Deviations in the same scenario share one supplementary shift and are not independent, so inference "
               "uses scenario-level tests. 'No significant difference' does not mean 'equivalent'.")
    if "ai_status_analysis" in s[split]:
        A = s[split]["ai_status_analysis"]
        st.subheader("How often was the AI conclusive?")
        st.write(f"**Inconclusive in {A['n_inconclusive']} of {A['n_scenarios']} scenarios "
                 f"({100*A['fraction_inconclusive']:.1f}%).** Only status 'ok' indicates a clear advantage of the "
                 "AI-preferred shift over the half-spacing shift on the model's own objective.")
        st.dataframe(pd.DataFrame([{"Status": k, "Scenarios": v["n_scenarios"],
                                    "AI shift = half-shift": v["ai_shift_identical_to_half_shift"],
                                    "Initially missed deviations": v["n_initially_missed"],
                                    "Rescue: half-shift": v["rescue_rate"]["fixed_half"], "Rescue: AI": v["rescue_rate"]["ai"],
                                    "Rescue: oracle": v["rescue_rate"]["oracle"]} for k, v in A["by_status"].items()]),
                     hide_index=True, width="stretch")
    st.subheader("Sensitivity by experimental condition")
    strat = s[split]["stratified_sensitivity"]
    col = st.selectbox("Stratify by", list(strat.keys()))
    st.dataframe(pd.DataFrame(strat[col]), hide_index=True, width="stretch")
    figdir = os.path.join(ROOT, "results", "figures")
    if os.path.isdir(figdir):
        figs = sorted(f for f in os.listdir(figdir) if f.endswith(".png"))
        if figs:
            st.subheader("Result figures")
            cols = st.columns(2)
            for i, f in enumerate(figs):
                cols[i % 2].image(os.path.join(figdir, f), width="stretch")
    tr = MODEL.meta.get("test_pixel_metrics") if MODEL is not None else None
    if tr:
        st.subheader("Risk-model point-level metrics (development-test scenarios)")
        st.write({k: (round(v, 4) if isinstance(v, float) else v) for k, v in tr.items()
                  if k in ("n_points", "prevalence", "roc_auc", "average_precision", "brier_calibrated", "brier_uncalibrated")})
        st.caption("Point-level discrimination is not evidence of clinical effectiveness. A high AUC on this rare "
                   "label did not translate into better shift choices; the deviation-level comparison on the "
                   "confirmatory set is the primary endpoint.")


def page_science():
    st.title("Scientific Background")
    st.markdown(open(os.path.join(ROOT, "docs", "app_science.md"), encoding="utf-8").read())


def page_about():
    st.title("About DoseBlind AI")
    st.markdown(open(os.path.join(ROOT, "docs", "app_about.md"), encoding="utf-8").read())


{"Overview": page_overview, "Simulation Lab": page_lab, "AI Analysis": page_ai,
 "Performance & Validation": page_perf, "Scientific Background": page_science, "About": page_about}[page]()
