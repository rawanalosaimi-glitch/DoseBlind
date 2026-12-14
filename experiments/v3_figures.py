"""V3 figures + post-hoc (exploratory, clearly labelled) analyses from the frozen V3 results.

python -m experiments.v3_figures
"""
from __future__ import annotations

import itertools
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from experiments.common import ROOT

V3 = os.path.join(ROOT, "results", "v3")
FIG = os.path.join(V3, "figures")
NAMES = {"single": "Initial only", "random": "+1 random", "fixed_half": "+1 half-spacing\n(conventional)",
         "heuristic_geom": "+1 gradient\nheuristic", "ai_v2": "+1 V2 AI", "certificate": "+1 certificate\nshift",
         "oracle": "+1 oracle\n(not deployable)", "fixed_thirds": "+2 thirds\n(always)",
         "certificate_two": "+2 certificate\nshifts", "spacing_rule": "Spacing rule", "cert_alloc_1": "Certificate\nallocation T=0.80",
         "cert_alloc_2": "Certificate\nallocation T=0.92"}
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})


def posthoc_spacing_rules():
    """All 27 'k extra by spacing' rules evaluated on the confirmatory physical set (POST HOC)."""
    dv = pd.read_csv(os.path.join(V3, "confirm_physical", "errors.csv"))
    sc = pd.read_csv(os.path.join(V3, "confirm_physical", "scenarios.csv"))
    sp = sc[sc.strategy == "single"].set_index("scenario").spacing_mm
    rel = dv[dv.relevant == 1].set_index("scenario")
    out = []
    for rule in itertools.product([0, 1, 2], repeat=3):
        m = dict(zip([5.0, 7.0, 10.0], rule))
        k = sp.map(m)
        cols = {0: "det_single", 1: "det_fixed_half", 2: "det_fixed_thirds"}
        det = [rel.loc[i, cols[k[i]]] for i in rel.index]
        out.append({"rule_5_7_10mm": list(rule), "mean_extra": float(k.mean()), "sensitivity": float(np.mean(det))})
    s = json.load(open(os.path.join(V3, "confirm_physical", "summary.json")))["strategies"]
    for name in ["cert_alloc_1", "cert_alloc_2"]:
        better = [r for r in out if r["mean_extra"] <= s[name]["extra_measurements_per_plan"] + 1e-9
                  and r["sensitivity"] >= s[name]["sensitivity"][0] - 1e-9]
        s[name]["dominated_by_spacing_rules"] = better
    res = {"note": "POST HOC exploratory analysis (not pre-registered): every rule that assigns 0/1/2 extra "
                   "measurements by detector pitch, evaluated on the confirmatory physical set. Choosing the best "
                   "rule on the test data is optimistic for the rules.",
           "rules": sorted(out, key=lambda r: r["mean_extra"]),
           "cert_alloc_1": {"extra": s["cert_alloc_1"]["extra_measurements_per_plan"], "sensitivity": s["cert_alloc_1"]["sensitivity"][0],
                            "rules_at_least_as_good_and_cheap": s["cert_alloc_1"]["dominated_by_spacing_rules"]},
           "cert_alloc_2": {"extra": s["cert_alloc_2"]["extra_measurements_per_plan"], "sensitivity": s["cert_alloc_2"]["sensitivity"][0],
                            "rules_at_least_as_good_and_cheap": s["cert_alloc_2"]["dominated_by_spacing_rules"]}}
    json.dump(res, open(os.path.join(V3, "posthoc_spacing_rules.json"), "w"), indent=1)
    return res


def fig_tradeoff(ph):
    s = json.load(open(os.path.join(V3, "confirm_physical", "summary.json")))["strategies"]
    fig, ax = plt.subplots(figsize=(9.5, 5.6))
    for r in ph["rules"]:
        ax.plot(r["mean_extra"], r["sensitivity"], "o", color="#CBD5E1", ms=5, zorder=1)
    ax.plot([], [], "o", color="#CBD5E1", label="Spacing-only rules (all 27, post hoc)")
    style = {"single": "#64748B", "fixed_half": "#0F766E", "fixed_thirds": "#0F766E", "spacing_rule": "#94A3B8",
             "cert_alloc_1": "#0891B2", "cert_alloc_2": "#0891B2", "certificate": "#7C3AED", "certificate_two": "#7C3AED",
             "ai_v2": "#B45309", "random": "#94A3B8", "heuristic_geom": "#94A3B8", "oracle": "#DC2626"}
    for k, c in style.items():
        v = s[k]; x = v["extra_measurements_per_plan"]; y, lo, hi = v["sensitivity"]
        mk = "D" if k.startswith("cert_alloc") else ("s" if k in ("fixed_half", "fixed_thirds") else "o")
        ax.errorbar(x, y, yerr=[[y - lo], [hi - y]], fmt=mk, color=c, ms=9 if mk == "D" else 7, capsize=3, zorder=3)
        lab = {"single": ("Initial array only", (0.05, 0.0)), "fixed_half": ("+1 half-spacing (conventional)", (-0.62, -0.006)),
               "cert_alloc_1": ("Certificate allocation T=0.80", (-0.66, 0.006)), "cert_alloc_2": ("Certificate allocation T=0.92", (-0.25, -0.012)),
               "fixed_thirds": ("+2 thirds (always)", (0.05, -0.006)), "oracle": ("+1 oracle (not deployable)", (0.05, 0.0)),
               "certificate_two": ("+2 certificate shifts", (0.05, 0.0))}.get(k)
        if lab:
            ax.annotate(lab[0], (x + lab[1][0], y + lab[1][1]), fontsize=8, color=c)
        else:
            ax.plot([], [], mk, color=c, label=NAMES[k].replace("\n", " ") + f": {y:.3f}")
    ax.annotate("", xy=(1.45, 0.9955), xytext=(2.0, 0.9955), arrowprops=dict(arrowstyle="->", color="#0891B2", lw=2))
    ax.text(1.5, 0.9975, "−27% supplementary deliveries,\nsame sensitivity (pre-registered S1)", fontsize=8.5, color="#0891B2")
    ax.set_xlabel("Supplementary measurements per plan (mean)"); ax.set_ylabel("Sensitivity for relevant physical errors")
    ax.set_title("Confirmatory set (1000 fresh synthetic plans): detection vs measurement cost", fontsize=11)
    ax.set_xlim(-0.15, 2.4); ax.set_ylim(0.88, 1.005); ax.legend(loc="lower right", fontsize=8, frameon=False)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "v3_fig1_tradeoff.png"), dpi=160); plt.close(fig)


def fig_calibration():
    s = json.load(open(os.path.join(V3, "confirm_physical", "summary.json")))["calibration"]
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.4))
    ax = axs[0]
    ax.plot([0, 1], [0, 1], "--", color="#94A3B8", lw=1)
    for k, c, lab in [("pred_single", "#0891B2", "Certificate, initial array"), ("pred_fixed_half", "#0F766E", "Certificate, + half shift")]:
        t = s[k]["table"]
        ax.plot([r["mean_pred"] for r in t], [r["observed"] for r in t], "o-", color=c, label=f"{lab} (ECE {s[k]['ece']:.3f})")
        for r in t:
            ax.annotate(str(r["n"]), (r["mean_pred"], r["observed"]), fontsize=7, xytext=(4, -10), textcoords="offset points", color=c)
    ax.set_xlabel("Predicted detection probability (before measuring)"); ax.set_ylabel("Observed detection rate (simulator)")
    ax.set_title("Is the certificate right? (numbers = errors per bin)", fontsize=10); ax.legend(fontsize=8, frameon=False)
    ax = axs[1]
    labs = ["Certificate\n(initial array)", "Naive noise-free\ngeometry check"]
    br = [s["pred_single"]["brier"], s["naive_single"]["brier"]]; au = [s["pred_single"]["auc"], s["naive_single"]["auc"]]
    b = ax.bar(labs, br, color=["#0891B2", "#94A3B8"])
    for bb, a_, v in zip(b, au, br):
        ax.text(bb.get_x() + bb.get_width() / 2, v, f"Brier {v:.4f}\nAUC {a_:.3f}", ha="center", va="bottom", fontsize=8.5)
    ax.set_ylim(0, max(br) * 1.5); ax.set_ylabel("Brier score (lower is better)")
    ax.set_title("Prediction quality vs a simpler predictor", fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "v3_fig2_calibration.png"), dpi=160); plt.close(fig)


def fig_by_type():
    s = json.load(open(os.path.join(V3, "confirm_physical", "summary.json")))["strategies"]
    ks = ["single", "fixed_half", "ai_v2", "certificate", "cert_alloc_1", "cert_alloc_2", "fixed_thirds", "oracle"]
    types = ["single_leaf", "leaf_group", "bank", "jaw"]
    fig, ax = plt.subplots(figsize=(10, 4.2))
    w = 0.1
    cols = ["#64748B", "#0F766E", "#B45309", "#7C3AED", "#0891B2", "#22D3EE", "#14B8A6", "#DC2626"]
    for j, k in enumerate(ks):
        ax.bar(np.arange(4) + (j - 3.5) * w, [s[k]["by_type"].get(t, np.nan) for t in types], w, color=cols[j],
               label=NAMES[k].replace("\n", " ") + f" ({s[k]['extra_measurements_per_plan']:.2f} extra)")
    ax.set_xticks(range(4)); ax.set_xticklabels(["Single leaf", "Leaf group (2-4)", "Whole bank", "Jaw"])
    ax.set_ylim(0.75, 1.01); ax.set_ylabel("Sensitivity"); ax.legend(fontsize=7, ncol=2, frameon=False, loc="lower left")
    ax.set_title("Single-leaf errors are the true blind spot (confirmatory physical set)", fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "v3_fig3_by_type.png"), dpi=160); plt.close(fig)


def fig_robustness():
    rows = []
    for name, lab in [("confirm_physical", "Physical errors\n(primary set)"), ("confirm_gaussian", "Gaussian blobs\n(V2 model)"),
                      ("confirm_stripe", "Stripes\n(V2 model)")]:
        p = os.path.join(V3, name, "summary.json")
        if not os.path.exists(p):
            continue
        s = json.load(open(p))
        for comp, c in [("cert_alloc_1_minus_fixed_half", "#0891B2"), ("cert_alloc_2_minus_fixed_thirds", "#0F766E")]:
            d = s["paired"][comp]["difference"]
            rows.append((lab, comp, d, c, s["strategies"][comp.split("_minus_")[0]]["extra_measurements_per_plan"]))
    fig, ax = plt.subplots(figsize=(9, 4.2))
    for i, (lab, comp, d, c, ex) in enumerate(rows):
        ax.errorbar(d[0], i, xerr=[[d[0] - d[1]], [d[2] - d[0]]], fmt="o", color=c, capsize=3)
        ax.text(0.031, i, f"{d[0]:+.3f}  ({ex:.2f} extra)", va="center", fontsize=8)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([f"{r[0].replace(chr(10), ' ')}: {'T=0.80 vs half shift' if 'alloc_1' in r[1] else 'T=0.92 vs always two'}" for r in rows], fontsize=8)
    ax.axvline(0, color="#64748B", lw=1); ax.axvline(-0.02, color="#DC2626", lw=1, ls=":")
    ax.set_xlim(-0.06, 0.05); ax.set_xlabel("Δ sensitivity (certificate policy − fixed policy), 95% CI")
    ax.set_title("Paired differences on all confirmatory sets (red dotted line = −0.02 robustness flag)", fontsize=10)
    ax.invert_yaxis(); fig.tight_layout(); fig.savefig(os.path.join(FIG, "v3_fig4_robustness.png"), dpi=160); plt.close(fig)


if __name__ == "__main__":
    os.makedirs(FIG, exist_ok=True)
    ph = posthoc_spacing_rules()
    print("posthoc alloc_1 dominated by:", ph["cert_alloc_1"]["rules_at_least_as_good_and_cheap"])
    print("posthoc alloc_2 dominated by:", ph["cert_alloc_2"]["rules_at_least_as_good_and_cheap"])
    fig_tradeoff(ph); fig_calibration(); fig_by_type(); fig_robustness()
    print("figures written to", FIG)


def fig_example_certificate():
    """Illustrative certificate for the demo plan used in the app/video (not a representative sample)."""
    from experiments.v3_run import fixed_patterns
    from observability.certificate import compute_certificate
    from simulation.core import DetectorConfig, DeviationConfig, Grid, ScenarioConfig, detector_positions, make_scenario
    from simulation.physical import PlanGeometry
    cfg = ScenarioConfig(field_type="rectangular", field_size=60.0, seed=11,
                         detector=DetectorConfig(spacing=10.0, size=2.5, noise_rel=0.005), deviations=DeviationConfig(shape="physical"))
    scn = make_scenario(cfg); g = Grid(); ref = scn.plan.reference
    cert = compute_certificate(scn.plan); pats = fixed_patterns(cert.shifts, 10.0)
    geo = PlanGeometry(ref, g)
    cmap = {0.5: "#14B8A6", 1.0: "#22D3EE", 2.0: "#F59E0B", 3.0: "#F97316"}
    fig, axs = plt.subplots(1, 3, figsize=(13.5, 4.8))
    for ax, k, t in zip(axs, (0, 1, 2), ("Initial array only", "+ half-spacing shift (1 extra)", "+ one-third shifts (2 extra)")):
        ix = [cert.index_of(x) for x in pats[k]]
        ax.imshow(ref, extent=[-60, 60, -60, 60], origin="lower", cmap="Greys_r", vmin=0, vmax=110)
        nb = 0
        for r in cert.mde_table(ix):
            if r["type"] != "leaf":
                continue
            yc, cx, _ = geo.bands[r["loc"]]
            x0, x1 = (-60, cx) if r["side"] < 0 else (cx, 60)
            c = cmap.get(r["mde95"], "#EF4444")
            if r["mde95"] > 1.0:
                nb += 1
            ax.fill_between([x0, x1], yc - 2.5, yc + 2.5, color=c, alpha=0.55 if r["mde95"] > 1.0 else 0.18, lw=0)
        for j, sh in enumerate([(0.0, 0.0)] + pats[k]):
            P = detector_positions(cfg.detector, sh)
            ax.plot(P[:, 0], P[:, 1], "s", mfc="none", mec=["#0EA5E9", "#F59E0B", "#A855F7"][j], ms=3.2, mew=0.9)
        ax.set_xlim(-60, 60); ax.set_ylim(-60, 60); ax.set_xlabel("x (mm)")
        ax.set_title(f"{t}\nblind spots (MDE95 > 1 mm): {cert.blind_spots(ix)}; library detection {100*cert.expected_detection(ix):.0f}%", fontsize=9)
    axs[0].set_ylabel("y (mm)")
    from matplotlib.patches import Patch
    fig.legend(handles=[Patch(color=c, label=f"leaf row MDE95 {v:g} mm") for v, c in cmap.items()] +
               [Patch(color="#EF4444", label="MDE95 > 3 mm")], loc="lower center", ncol=5, fontsize=8, frameon=False, bbox_to_anchor=(0.5, -0.01))
    fig.suptitle("Illustrative Blind-Spot Certificate (demo plan: rectangular 60 mm field, 10 mm pitch, 2.5 mm detectors)", fontsize=10)
    fig.tight_layout(rect=(0, 0.06, 1, 0.92)); fig.savefig(os.path.join(FIG, "v3_fig5_example_certificate.png"), dpi=160); plt.close(fig)


if __name__ == "__main__":
    fig_example_certificate()
