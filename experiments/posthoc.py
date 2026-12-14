"""Post-hoc (exploratory, NOT pre-specified) subgroup analysis by AI recommendation status.

Usage: python -m experiments.posthoc   -> results/posthoc_status_subgroups.json
"""
import json
import os

import pandas as pd

from experiments.common import ROOT

STRATS = ["random", "fixed_half", "heuristic_geom", "heuristic_resid", "ai", "oracle"]


def main():
    df = pd.read_csv(os.path.join(ROOT, "results", "experiment_results.csv"))
    dv = pd.read_csv(os.path.join(ROOT, "results", "deviation_results.csv"))
    out = {"note": "Exploratory post-hoc analysis (test/stress = development sets; confirm/confirm_stress = confirmatory sets). Subgroups are small; not used for any design decision.",
           "metric": "rescue rate = fraction of deviations missed by the initial measurement that are detected after one supplementary measurement"}
    for sp in ["test", "stress", "confirm", "confirm_stress"]:
        st = df[(df.split == sp) & (df.strategy == "ai")][["scenario", "status"]]
        d = dv[dv.split == sp].merge(st, on="scenario")
        out[sp] = {}
        for s, g in d.groupby("status"):
            m = g[g.det_single == 0]
            out[sp][s] = {"n_scenarios": int(g.scenario.nunique()), "n_deviations": int(len(g)),
                          "n_initially_missed": int(len(m)),
                          "rescue_rate": {k: (round(float(m[f"det_{k}"].mean()), 3) if len(m) else None) for k in STRATS}}
    with open(os.path.join(ROOT, "results", "posthoc_status_subgroups.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
