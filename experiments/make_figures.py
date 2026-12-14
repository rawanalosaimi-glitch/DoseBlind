"""Generate result figures from results/*.csv|json and the trained model.

Usage: python -m experiments.make_figures
"""
from __future__ import annotations

import json
import os

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from ai.selection import recommend  # noqa: E402
from experiments.common import ROOT, sample_config  # noqa: E402
from simulation.core import Observation, detector_positions, make_scenario, measure  # noqa: E402

OUT = os.path.join(ROOT, "results", "figures")
SPLITNAME = {"confirm": "Confirmatory set (independent, primary)", "confirm_stress": "Confirmatory stress set (stripe deviations)",
             "test": "Development-test set (NOT independent)", "stress": "Development stress set (NOT independent)"}
NAMES = {"single": "Single\n(1 meas.)", "random": "Random\nshift", "fixed_half": "Half-spacing\nshift",
         "heuristic_geom": "Geometry\nheuristic", "heuristic_resid": "Residual\nheuristic", "ai": "AI-guided",
         "ai_gated": "AI-gated\npolicy", "oracle": "Oracle\n(not deploy.)"}
COL = {"single": "#64748B", "random": "#94A3B8", "fixed_half": "#14B8A6", "heuristic_geom": "#0D9488",
       "heuristic_resid": "#0F766E", "ai": "#06B6D4", "ai_gated": "#67E8F9", "oracle": "#CBD5E1"}
NAVY = "#0B1426"

plt.rcParams.update({"figure.dpi": 150, "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titleweight": "bold", "font.family": "DejaVu Sans"})


def bars(ax, S, metric, keys, title):
    v = np.array([S[k][metric] for k in keys])
    x = np.arange(len(keys))
    ax.bar(x, v[:, 0], color=[COL[k] for k in keys], edgecolor=NAVY, linewidth=0.6)
    ax.errorbar(x, v[:, 0], yerr=[v[:, 0] - v[:, 1], v[:, 2] - v[:, 0]], fmt="none", ecolor="#111827", capsize=4)
    for i, val in enumerate(v[:, 0]):
        ax.text(i, v[i, 2] + 0.01, f"{val:.3f}", ha="center", fontsize=8)
    ax.set_xticks(x, [NAMES[k] for k in keys], fontsize=8)
    ax.set_title(title, fontsize=10)


def main():
    os.makedirs(OUT, exist_ok=True)
    s = json.load(open(os.path.join(ROOT, "results", "summary_metrics.json")))
    dv = pd.read_csv(os.path.join(ROOT, "results", "deviation_results.csv"))
    keys = list(NAMES)

    # Fig 1: sensitivity test & stress
    fig, axs = plt.subplots(1, 2, figsize=(15, 4.8))
    for ax, sp in zip(axs, ["confirm", "confirm_stress"]):
        bars(ax, s[sp]["strategies"], "sensitivity", keys,
             f"{SPLITNAME[sp]}: deviation-level sensitivity\n"
             f"(n = {s[sp]['n_deviations']} deviations, {s[sp]['n_scenarios']} scenarios; 95% cluster-bootstrap CI)")
        lo = min(v["sensitivity"][1] for v in s[sp]["strategies"].values())
        ax.set_ylim(max(0, lo - 0.08), 1.0)
        ax.set_ylabel("Sensitivity")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig1_sensitivity.png")); plt.close(fig)

    # Fig 2: rescue rate
    k2 = [k for k in keys if k != "single"]
    fig, axs = plt.subplots(1, 2, figsize=(15, 4.8))
    for ax, sp in zip(axs, ["confirm", "confirm_stress"]):
        bars(ax, s[sp]["strategies"], "rescue_rate_of_initially_missed", k2,
             f"{SPLITNAME[sp]}: fraction of initially MISSED deviations\n"
             "detected after ONE supplementary measurement (95% CI)")
        ax.set_ylim(0, 1.0); ax.set_ylabel("Rescue rate")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig2_rescue_rate.png")); plt.close(fig)

    # Fig 3: stratified (test)
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.4))
    st = s["confirm"]["stratified_sensitivity"]
    for ax, col, lab in zip(axs, ["spacing_mm", "sigma_bin", "amp_bin"],
                            ["Detector spacing (mm)", "Deviation σ (mm)", "|Amplitude| (% of D_ref,max)"]):
        t = pd.DataFrame(st[col])
        x = np.arange(len(t))
        for k in ["single", "random", "fixed_half", "heuristic_resid", "ai", "oracle"]:
            ax.plot(x, t[f"det_{k}"], marker="o", color=COL[k], lw=2.4 if k == "ai" else 1.4,
                    ls="--" if k == "oracle" else "-", label=NAMES[k].replace("\n", " "))
        ax.set_xticks(x, [f"{a}\n(n={n})" for a, n in zip(t[col], t["n_deviations"])], fontsize=8)
        ax.set_xlabel(lab); ax.set_ylabel("Sensitivity"); ax.set_ylim(0.4, 1.02)
        ax.set_title(f"Confirmatory set: sensitivity by {lab.split(' (')[0].lower()}", fontsize=10)
    axs[0].legend(fontsize=7, loc="lower left")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig3_stratified.png")); plt.close(fig)

    # Fig 4: paired differences forest plot (cluster-aware p-values)
    fig, ax = plt.subplots(figsize=(11, 6.2))
    rows = []
    short = {"confirm": "CONFIRM", "confirm_stress": "CONFIRM-stress", "test": "dev-test", "stress": "dev-stress"}
    for sp in ["confirm", "confirm_stress", "test", "stress"]:
        for k in ["ai_minus_fixed_half", "ai_minus_random", "ai_minus_heuristic_geom", "ai_gated_minus_fixed_half"]:
            v = s[sp]["paired_ai_vs"][k]
            a, b = k.split("_minus_")
            lab = f"{short[sp]}: {NAMES[a].split(chr(10))[0]} − {NAMES[b].replace(chr(10), ' ')}"
            rows.append((lab, *v["sensitivity_difference"], v["cluster_signflip_p"], sp.startswith("confirm")))
    for i, (lab, e, lo, hi, p, conf) in enumerate(rows[::-1]):
        c = "#0F172A" if conf else "#94A3B8"
        ax.plot([lo, hi], [i, i], color=c); ax.plot(e, i, "o", color=COL["ai"] if conf else "#CBD5E1", ms=7, mec=c)
        ax.text(max(hi, 0) + 0.004, i, f"{e:+.3f}  (p={p:.2g})", va="center", fontsize=8, color=c)
    ax.axvline(0, color="#EF4444", ls="--", lw=1)
    ax.axhline(len(rows) / 2 - 0.5, color="#CBD5E1", lw=0.8)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows[::-1]], fontsize=8)
    ax.set_xlabel("Difference in deviation-level sensitivity (95% cluster-bootstrap CI); p = scenario-level sign-flip test")
    ax.set_title("Paired comparisons (same scenarios, same budget). Dark = confirmatory (independent); grey = development sets",
                 fontsize=9.5)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig4_paired_differences.png")); plt.close(fig)

    # Fig 7: how often is the AI conclusive?
    fig, axs = plt.subplots(1, 2, figsize=(14, 4.6))
    sps = ["confirm", "confirm_stress", "test", "stress"]
    stc = {"ok": "#06B6D4", "not_distinguishable": "#F59E0B", "low_evidence": "#64748B"}
    bottom = np.zeros(len(sps))
    for stt in ["ok", "not_distinguishable", "low_evidence"]:
        vals = np.array([s[sp]["ai_status_analysis"]["by_status"][stt]["fraction_of_scenarios"] for sp in sps])
        axs[0].bar(range(len(sps)), vals, bottom=bottom, color=stc[stt], label=stt, edgecolor=NAVY, lw=0.5)
        for j, (b, v) in enumerate(zip(bottom, vals)):
            n = s[sps[j]]["ai_status_analysis"]["by_status"][stt]["n_scenarios"]
            axs[0].text(j, b + v / 2, f"{n}", ha="center", va="center", fontsize=8, color="white" if stt != "not_distinguishable" else "black")
        bottom += vals
    axs[0].set_xticks(range(len(sps)), [short[x] for x in sps], fontsize=8)
    axs[0].set_ylabel("Fraction of scenarios"); axs[0].set_ylim(0, 1.18); axs[0].legend(fontsize=8, loc="upper center", ncol=3)
    axs[0].set_title("AI recommendation status (numbers = scenarios).\nOnly 'ok' indicates a clear advantage over the half-spacing shift", fontsize=9.5)
    sa = s["confirm"]["ai_status_analysis"]["by_status"]
    labs = ["ok", "not_distinguishable", "low_evidence"]
    w = 0.25
    for j, k in enumerate(["fixed_half", "ai", "oracle"]):
        vals = [sa[l]["rescue_rate"][k] or 0 for l in labs]
        axs[1].bar(np.arange(3) + (j - 1) * w, vals, w, color=COL[k], edgecolor=NAVY, lw=0.5, label=NAMES[k].replace(chr(10), " "))
    axs[1].set_xticks(range(3), [f"{l}\n({sa[l]['n_initially_missed']} initially missed dev.)" for l in labs], fontsize=8)
    axs[1].set_ylim(0, 1); axs[1].set_ylabel("Rescue rate"); axs[1].legend(fontsize=8)
    axs[1].set_title("Confirmatory set: rescue rate by AI status (small subgroups, exploratory)", fontsize=9.5)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig7_ai_status.png")); plt.close(fig)

    # Fig 5: calibration + importance
    tr = json.load(open(os.path.join(ROOT, "models", "training_report.json")))["test_pixel_metrics"]
    fig, axs = plt.subplots(1, 2, figsize=(13, 4.4))
    rel = [r for r in tr["reliability"] if r["n"] > 0]
    axs[0].plot([0, 1], [0, 1], ls="--", color="#94A3B8")
    axs[0].scatter([r["mean_pred"] for r in rel], [r["obs_freq"] for r in rel],
                   s=[20 + 80 * np.log10(r["n"]) for r in rel], color=COL["ai"], edgecolor=NAVY, zorder=3)
    for r in rel:
        axs[0].annotate(f"n={r['n']}", (r["mean_pred"], r["obs_freq"]), fontsize=7, xytext=(4, -10), textcoords="offset points")
    axs[0].set_xlabel("Mean predicted probability (bin)"); axs[0].set_ylabel("Observed frequency")
    axs[0].set_title(f"Reliability on development-test points (Brier = {tr['brier_calibrated']:.4f}, "
                     f"prevalence = {tr['prevalence']:.4f})", fontsize=10)
    imp = list(tr["permutation_importance_delta_AP"].items())[:10][::-1]
    axs[1].barh([k for k, _ in imp], [v for _, v in imp], color=COL["ai"])
    axs[1].set_xlabel("Drop in average precision when permuted")
    axs[1].set_title("Permutation feature importance (development-test points)", fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig5_calibration_importance.png")); plt.close(fig)

    # Fig 6: illustrative example scenario where strategies disagree
    cand = dv[(dv.split == "test") & (dv.det_single == 0) & (dv.det_ai == 1) & (dv.det_fixed_half == 0)]
    i = int(cand.scenario.iloc[0]) if len(cand) else 0
    example_figure(i, os.path.join(OUT, "fig6_example_scenario.png"),
                   note="Illustrative example deliberately chosen because the strategies disagree; not representative.")
    print("figures written to", OUT, "| example scenario test index", i)
    with open(os.path.join(OUT, "example_scenario.json"), "w") as fh:
        json.dump({"split": "test", "scenario_index": i,
                   "selection_rule": "first held-out test scenario in which a deviation missed by the initial measurement was detected by AI-guided but not by the half-spacing shift"}, fh, indent=2)


def example_figure(i, path, note="", split="test"):
    model = joblib.load(os.path.join(ROOT, "models", "risk_model.joblib"))
    cfg = sample_config(split, i)
    scn = make_scenario(cfg)
    m0 = measure(scn)
    obs = Observation(scn.plan, [m0])
    p, sd, mask = model.risk_map(obs)
    rec = recommend(obs, "ai", model=model)
    half = recommend(obs, "fixed_half")
    g = scn.plan.grid
    ext = [g.coords[0], g.coords[-1], g.coords[0], g.coords[-1]]
    fig, axs = plt.subplots(1, 4, figsize=(18, 4.6))
    im = axs[0].imshow(scn.plan.reference, origin="lower", extent=ext, cmap="viridis")
    v = m0.valid
    axs[0].scatter(m0.positions[v, 0], m0.positions[v, 1], s=8, facecolors="none", edgecolors="white", lw=0.6)
    fl = m0.flags(cfg.tolerance)
    axs[0].scatter(m0.positions[fl, 0], m0.positions[fl, 1], s=40, marker="x", color="#EF4444")
    axs[0].set_title(f"Reference dose + initial array\n({cfg.field_type}, s={cfg.detector.spacing:g} mm, a={cfg.detector.size:g} mm)", fontsize=9)
    plt.colorbar(im, ax=axs[0], fraction=0.046, label="% of D_ref,max")
    im = axs[1].imshow(scn.truth.deviation_map, origin="lower", extent=ext, cmap="RdBu_r", vmin=-12, vmax=12)
    axs[1].scatter(m0.positions[v, 0], m0.positions[v, 1], s=6, color="k")
    axs[1].set_title("GROUND TRUTH (hidden from AI):\ndelivered − reference", fontsize=9)
    plt.colorbar(im, ax=axs[1], fraction=0.046, label="% of D_ref,max")
    im = axs[2].imshow(np.where(mask, p, np.nan), origin="lower", extent=ext, cmap="inferno")
    for r, c, lab in [(rec, "#22D3EE", "AI-recommended"), (half, "#A3E635", "half-spacing")]:
        pos = detector_positions(cfg.detector, r.shift)
        ii = np.clip(np.rint(pos + g.half_width).astype(int), 0, g.n - 1)
        pos = pos[scn.plan.reference[ii[:, 1], ii[:, 0]] >= cfg.low_dose_cut]
        axs[2].scatter(pos[:, 0], pos[:, 1], s=7, marker="D", facecolors="none", edgecolors=c, lw=0.6,
                       label=f"{lab} ({r.shift[0]:.0f},{r.shift[1]:.0f}) mm")
    axs[2].legend(fontsize=7, loc="lower left")
    axs[2].set_title("AI risk of an UNDETECTED deviation\n(observable features only)", fontsize=9)
    plt.colorbar(im, ax=axs[2], fraction=0.046, label="calibrated probability")
    sc = axs[3].scatter(rec.candidates[:, 0], rec.candidates[:, 1], c=rec.scores, cmap="inferno", marker="s", s=60)
    axs[3].scatter(*rec.shift, marker="*", s=300, color="#22D3EE", edgecolor="k", label="recommended")
    axs[3].set_xlabel("Δx (mm)"); axs[3].set_ylabel("Δy (mm)"); axs[3].legend(fontsize=7)
    axs[3].set_title(f"Candidate translations ranked\nstatus: {rec.status}", fontsize=9)
    plt.colorbar(sc, ax=axs[3], fraction=0.046, label="risk-weighted coverage J(t)")
    for a in axs[:3]:
        a.set_xlim(-55, 55); a.set_ylim(-55, 55); a.set_xlabel("x (mm)"); a.set_ylabel("y (mm)")
    fig.suptitle(f"Synthetic development-test scenario #{i}. {note}", fontsize=9, y=0.02)
    fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(path); plt.close(fig)


if __name__ == "__main__":
    main()
