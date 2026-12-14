"""V3 pages: Blind-Spot Certificate (interactive) and V3 validation results."""
from __future__ import annotations

import json
import os

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from app import viz
from experiments.v3_run import T_ALLOC_1, T_ALLOC_2, SPACING_RULE, fixed_patterns
from observability.certificate import BLIND_SPOT_MM, compute_certificate, predicted_detection
from simulation.core import (FIELD_TYPES, DetectorConfig, DeviationConfig, Grid, ScenarioConfig,
                             detector_positions, make_scenario, measure)
from simulation.metrics import evaluate
from simulation.physical import PlanGeometry

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ss = st.session_state
MDE_COLORS = {0.5: "#14B8A6", 1.0: "#22D3EE", 2.0: "#F59E0B", 3.0: "#F97316", float("inf"): "#EF4444"}


def load_v3(name):
    p = os.path.join(ROOT, "results", "v3", name, "summary.json")
    return json.load(open(p)) if os.path.exists(p) else None


@st.cache_data(show_spinner=False)
def _certificate(field_type, field_size, seed, spacing, size, noise):
    cfg = ScenarioConfig(field_type=field_type, field_size=field_size, seed=int(seed),
                         detector=DetectorConfig(spacing=spacing, size=size, noise_rel=noise / 100.0),
                         deviations=DeviationConfig(shape="physical"))
    scn = make_scenario(cfg)
    cert = compute_certificate(scn.plan)
    S = cert.shifts
    pats = fixed_patterns(S, spacing)
    idx = {k: [cert.index_of(x) for x in v] for k, v in pats.items()}
    return cfg, scn.plan.reference, cert, pats, idx


def _alloc(cert, idx, T):
    for k in (0, 1, 2):
        if cert.expected_detection(idx[k]) >= T:
            return k
    return 2


def _mde_label(v):
    return "not within 3 mm" if not np.isfinite(v) else f"{v:g} mm"


def certificate_figure(ref, grid, cfg, cert, idx, k, title):
    fig = viz.heat(ref, grid, title, height=560)
    geo = PlanGeometry(ref, grid)
    rows = cert.mde_table(idx[k])
    for r in rows:
        if r["type"] != "leaf":
            continue
        yc, cx, _ = geo.bands[r["loc"]]
        x0, x1 = (-grid.half_width, cx) if r["side"] < 0 else (cx, grid.half_width)
        col = MDE_COLORS.get(r["mde95"], "#EF4444")
        fig.add_shape(type="rect", x0=x0, x1=x1, y0=yc - 2.5, y1=yc + 2.5, line=dict(width=0),
                      fillcolor=col, opacity=0.33 if r["mde95"] > BLIND_SPOT_MM else 0.12, layer="above")
    shifts = [(0.0, 0.0)] + [tuple(cert.shifts[i]) for i in idx[k]]
    cols = [viz.CYAN, viz.ORANGE, "#A78BFA"]
    for j, sh in enumerate(shifts):
        P = detector_positions(cfg.detector, sh)
        m = (np.abs(P) <= grid.half_width).all(1)
        fig.add_trace(go.Scatter(x=P[m, 0], y=P[m, 1], mode="markers",
                                 name="initial array" if j == 0 else f"supplementary shift {j}: ({sh[0]:g}, {sh[1]:g}) mm",
                                 marker=dict(symbol="square-open", size=6, color=cols[j], line=dict(width=1.2))))
    for v, c in MDE_COLORS.items():
        fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers", marker=dict(size=10, color=c, symbol="square"),
                                 name=f"leaf-row MDE95: {_mde_label(v)}"))
    return fig


def page_certificate():
    st.title("Blind-Spot Certificate")
    st.markdown("""<div class="db-note"><b>Question answered before anything is delivered:</b> for <i>this</i> plan
    and <i>this</i> detector array, which plausible MLC-leaf and jaw errors could the measurement miss, how large
    must they be before the array reliably catches them (the <b>minimum detectable error, MDE95</b>), and how many
    supplementary shifted measurements does this plan need? The certificate uses only the plan and the detector
    geometry and noise model: no measurement and no ground truth.</div>""", unsafe_allow_html=True)
    with st.expander("Plan and detector settings", expanded=True):
        a, b, c = st.columns(3)
        ft = a.selectbox("Field type", FIELD_TYPES, index=0, key="c_ft")
        fs = a.slider("Field size (mm)", 40.0, 75.0, 60.0, 1.0, key="c_fs")
        seed = a.number_input("Plan seed", 0, 10_000_000, 11, 1, key="c_seed")
        sp = b.select_slider("Detector spacing (mm)", [5.0, 7.0, 10.0], 10.0, key="c_sp")
        sz = b.select_slider("Detector size (mm)", [0.8, 2.5, 5.0], 2.5, key="c_sz")
        nz = b.slider("Detector noise (1 sd, % of reading)", 0.3, 1.0, 0.5, 0.1, key="c_nz")
        pol = c.radio("Measurement budget policy", [f"Standard budget (T = {T_ALLOC_1})",
                                                     f"High assurance (T = {T_ALLOC_2})"], key="c_pol")
        c.caption("T = target predicted detection over the hypothesis library. Both thresholds were frozen on "
                  "development data before the confirmatory test.")
    if sz > sp / 1.4:
        st.warning("Detector size must be at most spacing / 1.4 in this simulation; reduce the size.")
        return
    if st.button("Compute certificate", type="primary"):
        ss.cert_key = (ft, fs, int(seed), sp, sz, nz)
        ss.pop("inj", None)
    if "cert_key" not in ss:
        st.info("Set the plan and press **Compute certificate** (about 0.2 s).")
        return
    cfg, ref, cert, pats, idx = _certificate(*ss.cert_key)
    T = T_ALLOC_1 if pol.startswith("Standard") else T_ALLOC_2
    k = _alloc(cert, idx, T)
    grid = Grid()
    pl = [cert.expected_detection(idx[i]) for i in (0, 1, 2)]
    bs = [cert.blind_spots(idx[i]) for i in (0, 1, 2)]
    n_loc = len(cert.mde_table([]))
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Locations checked (leaf rows × banks + jaws)", n_loc)
    m2.metric("Blind spots with the initial array", bs[0], help=f"Locations with MDE95 > {BLIND_SPOT_MM:g} mm")
    m3.metric("Predicted library detection, initial array", f"{100*pl[0]:.0f}%")
    m4.metric("Recommended supplementary measurements", k,
              f"{'conventional: 1' if k != 1 else 'same as conventional'}", delta_color="off")
    st.markdown(f"**Recommendation:** {['No supplementary measurement needed: the initial array already reaches the target.', 'Add ONE supplementary measurement at the half-spacing shift.', 'Add TWO supplementary measurements at one-third/two-thirds spacing shifts.'][k]} "
                f"Target T = {T}: predicted library detection {100*pl[k]:.0f}%, blind spots {bs[k]}.")
    left, right = st.columns([3, 2])
    view = left.radio("Show certificate for", ["Initial array only", "With recommended supplementary measurements"],
                      horizontal=True, index=1)
    kk = 0 if view.startswith("Initial") else k
    left.plotly_chart(certificate_figure(ref, grid, cfg, cert, idx, kk,
                                         "Planned dose with leaf-row blind-spot certificate (colour = MDE95)"),
                      width="stretch")
    tab = pd.DataFrame({"Policy": ["Initial array only", "+ half-spacing shift (conventional)", "+ two one-third shifts"],
                        "Extra measurements": [0, 1, 2],
                        "Predicted library detection": [f"{100*p:.1f}%" for p in pl],
                        f"Blind spots (MDE95 > {BLIND_SPOT_MM:g} mm)": bs,
                        "Chosen by certificate": ["✔" if i == k else "" for i in range(3)]})
    right.markdown("**What each option buys for this plan**")
    right.dataframe(tab, hide_index=True, width="stretch")
    rows = pd.DataFrame(cert.mde_table(idx[kk]))
    rows["location"] = [f"leaf row y={r.y:+.1f} mm, {'left' if r.side < 0 else 'right'} bank" if r.type == "leaf"
                        else f"{'lower' if r.side < 0 else 'upper'} jaw" for r in rows.itertuples()]
    rows["MDE95"] = rows.mde95.map(_mde_label)
    rows["P(detect 1 mm)"] = (100 * rows.p1mm).round(0).astype(int).astype(str) + "%"
    right.markdown("**Weakest locations** (largest MDE95)")
    right.dataframe(rows.sort_values(["mde95", "p1mm"], ascending=[False, True])[["location", "MDE95", "P(detect 1 mm)"]].head(8),
                    hide_index=True, width="stretch")
    right.caption("MDE95 = smallest leaf/jaw displacement in the library (0.5, 1, 2, 3 mm) detected with ≥95% "
                  "probability for both directions. Computed from the plan, detector area averaging and the declared "
                  "noise model.")

    st.subheader("Test the certificate: inject a physical error")
    st.caption("Defaults to the weakest leaf row of the recommended measurement plan, i.e. where the certificate says "
               "the measurement is least able to see an error.")
    geo = PlanGeometry(ref, grid)
    leaf_rows = [r for r in cert.mde_table(idx[k]) if r["type"] == "leaf"]
    weakest = max(leaf_rows, key=lambda r: (r["mde95"], -r["p1mm"])) if leaf_rows else None
    a, b, c, d = st.columns(4)
    et = a.selectbox("Error type", ["single leaf", "jaw"], key="inj_t")
    if et == "single leaf" and geo.bands:
        bi = b.selectbox("Leaf row (y, mm)", list(range(len(geo.bands))), format_func=lambda i: f"{geo.bands[i][0]:+.1f}",
                         index=weakest["loc"] if weakest else len(geo.bands) // 2, key=f"inj_b_{ss.cert_key}")
    else:
        bi = None
    side = c.radio("Side", ["left / lower", "right / upper"], index=0 if (weakest is None or weakest["side"] < 0) else 1,
                   key=f"inj_s_{ss.cert_key}")
    dl = d.select_slider("Displacement (mm)", [-3.0, -2.0, -1.0, -0.5, 0.5, 1.0, 2.0, 3.0], 1.0, key="inj_d")
    if st.button("Deliver, measure and compare"):
        sg = -1 if side.startswith("left") else 1
        dm = geo.leaf_map([bi], sg, dl) if bi is not None else geo.jaw_map(sg, dl)
        from simulation.core import Deviation, GroundTruth, Scenario
        scn = make_scenario(cfg)
        kpk = int(np.argmax(np.abs(dm)))
        X, Y = grid.mesh()
        dev = Deviation(float(X.flat[kpk]), float(Y.flat[kpk]), 0.0, float(dm.flat[kpk]), kind="map", dmap=dm,
                        etype=et, delta=dl)
        scn._truth = GroundTruth(np.clip(ref + dm, 0, None), [dev], dm)
        res = []
        for name, kk2 in [("Initial array only", 0), ("+ half-spacing shift (conventional)", 1),
                          ("+ two one-third shifts", 2), ("Certificate-recommended", k)]:
            shs = [(0.0, 0.0)] + pats[kk2]
            ms = [measure(scn, s) for s in shs]
            ev = evaluate(scn, ms)
            res.append({"Measurement plan": name, "Extra measurements": kk2,
                        "Certificate-predicted P(detect)": f"{100*predicted_detection(scn.plan, dm, shs):.0f}%",
                        "Simulated result": "DETECTED" if ev["detected_vector"][0] else "missed",
                        "Flags": ev["true_flags"] + ev["false_flags"]})
        ss.inj = (res, float(np.abs(dm).max()))
    if "inj" in ss:
        res, pk = ss.inj
        st.caption(f"Peak dose change of the injected error: {pk:.1f}% of D_ref,max (tolerance {cfg.tolerance:g}%).")
        st.dataframe(pd.DataFrame(res), hide_index=True, width="stretch")
        st.caption("The certificate's prediction is computed before delivery; the simulated result uses the full "
                   "simulator (area-averaged detector readings + noise + flag attribution).")


def _row(s, k):
    v = s["strategies"][k]
    return v


def page_v3_validation():
    st.title("V3 Validation: pre-registered confirmatory results")
    P = load_v3("confirm_physical")
    if P is None:
        st.info("Run `python -m experiments.v3_run --protocol` to generate the V3 confirmatory results.")
        return
    st.markdown("""<div class="db-note">Protocol, thresholds and code were committed to git (docs/V3_Confirmatory_Protocol.md)
    <b>before</b> the confirmatory scenarios were generated. They were generated from fresh seeds never used in development
    and evaluated once. All data are synthetic.</div>""", unsafe_allow_html=True)
    names = {"single": "Initial array only", "random": "+1 random shift", "fixed_half": "+1 half-spacing shift (conventional)",
             "heuristic_geom": "+1 gradient heuristic shift", "ai_v2": "+1 V2 AI-guided shift",
             "certificate": "+1 certificate-optimised shift", "oracle": "+1 oracle shift (not deployable)",
             "fixed_thirds": "+2 one-third shifts (always)", "certificate_two": "+2 certificate-optimised shifts",
             "spacing_rule": "Spacing rule (0/1/2 by pitch)", "cert_alloc_1": "Certificate allocation, T=0.80 (V3)",
             "cert_alloc_2": "Certificate allocation, T=0.92 (V3)"}
    sets = {"Physical errors (primary, 1000 plans)": "confirm_physical",
            "Gaussian deviations (V2 model, robustness)": "confirm_gaussian",
            "Stripe deviations (V2 model, robustness)": "confirm_stripe"}
    pick = st.radio("Dataset", list(sets), horizontal=True)
    s = load_v3(sets[pick])
    if s is None:
        st.warning("Results for this set are missing.")
        return
    rows = []
    for k, n in names.items():
        v = s["strategies"][k]
        se = v["sensitivity"]
        fa = v["control_false_alarm_rate"]
        rows.append({"Strategy": n, "Extra measurements / plan": round(v["extra_measurements_per_plan"], 2),
                     "Sensitivity": f"{se[0]:.3f} [{se[1]:.3f}, {se[2]:.3f}]", "Missed errors": v["missed_errors"],
                     "Control false-alarm rate": "–" if fa is None else f"{fa[0]:.3f}"})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    st.caption(f"{s['n_scenarios']} scenarios, {s['n_relevant_errors']} relevant errors (peak |ΔD| ≥ tolerance), "
               f"{s['n_error_free_controls']} error-free controls. 95% CIs: scenario-level bootstrap (2000 resamples).")
    prs = []
    for k, v in s["paired"].items():
        d = v["difference"]
        prs.append({"Comparison": k.replace("_minus_", "  −  "), "Δ sensitivity": f"{d[0]:+.3f} [{d[1]:+.3f}, {d[2]:+.3f}]",
                    "A-only / B-only": f"{v['b_a_only']} / {v['c_b_only']}",
                    "Exact McNemar p": f"{v['exact_mcnemar_p']:.4f}", "Scenario sign-flip p": f"{v['cluster_signflip_p']:.4f}"})
    st.markdown("**Paired comparisons** (the first row is the pre-registered primary endpoint)")
    st.dataframe(pd.DataFrame(prs), hide_index=True, width="stretch")
    if "calibration" in s:
        st.markdown("**Is the certificate right?** Predicted detection probability vs what the simulator actually detected")
        c = s["calibration"]
        st.dataframe(pd.DataFrame([{"Predictor": {"pred_single": "Certificate (initial array)",
                                                  "pred_certificate": "Certificate (+1 certificate shift)",
                                                  "pred_fixed_half": "Certificate (+1 half shift)",
                                                  "naive_single": "Naive noise-free geometry check"}[k],
                                    "AUC": f"{v['auc']:.3f}", "Brier": f"{v['brier']:.4f}", "ECE": f"{v['ece']:.4f}",
                                    "Mean predicted": f"{v['mean_pred']:.3f}", "Observed": f"{v['observed']:.3f}"}
                                   for k, v in c.items()]), hide_index=True, width="stretch")
    for f in ["v3_fig1_tradeoff.png", "v3_fig2_calibration.png", "v3_fig3_by_type.png"]:
        p = os.path.join(ROOT, "results", "v3", "figures", f)
        if os.path.exists(p):
            st.image(p, width="stretch")
    st.markdown("Development history, rejected ideas and V1/V2 results: see *Scientific Background* and the "
                "V2 archive pages. Nothing has been removed.")
