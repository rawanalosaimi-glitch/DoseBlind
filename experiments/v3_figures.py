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
        dx, dy = {"fixed_half": (-0.35, 0.004), "ai_v2": (0.05, -0.011), "heuristic_geom": (0.06, -0.006),
                  "certificate": (0.06, 0.002), "random": (0.06, -0.004), "oracle": (0.06, 0.0),
                  "cert_alloc_1": (-0.32, 0.009), "spacing_rule": (0.07, -0.01), "cert_alloc_2": (-0.05, 0.007),
                  "fixed_thirds": (0.05, -0.012), "certificate_two": (0.05, 0.003), "single": (0.05, 0.0)}[k]
        ax.annotate(NAMES[k].replace("\n", " "), (x + dx, y + dy), fontsize=8, color=c)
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
