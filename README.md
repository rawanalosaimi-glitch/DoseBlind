<p align="center"><img src="media/logo/doseblind_logo_horizontal_dark.png" width="560" alt="DoseBlind AI"></p>

# DoseBlind AI
**Detect the unseen. Measure with confidence.**

A simulation study, with an interactive app, of an **AI-guided adaptive measurement strategy** for radiotherapy QA.
It asks whether AI can find potentially missed dose deviations by choosing where to take one extra measurement.
This is **a research prototype**: it is not a medical device and it is not clinically validated.

**How it works.** After an initial detector-array measurement, a calibrated gradient-boosted ensemble estimates
where an out-of-tolerance deviation may still be **undetected**. A transparent optimiser then recommends **one
whole-array translation** for a supplementary measurement. If the evidence is inconclusive, it says so.

## Key results — pre-registered confirmatory set (600 independent scenarios, 938 deviations; equal budget)
| Strategy | Meas. | Sensitivity [95% CI] |
|---|---|---|
| Single measurement | 1 | 0.830 [0.806, 0.854] |
| Random shift | 2 | 0.897 [0.876, 0.916] |
| Fixed half-spacing shift (standard) | 2 | 0.907 [0.888, 0.926] |
| AI-guided | 2 | 0.906 [0.888, 0.924] |
| AI-gated policy (AI only if status "ok") | 2 | 0.912 [0.893, 0.927] |
| Oracle (ground truth, not deployable) | 2 | 0.947 [0.931, 0.961] |

**Bottom line: AI-guided selection was not better than the standard half-spacing shift.**
* The difference was −0.001 (95% CI −0.012 to +0.010, scenario-level sign-flip p = 1.0). No statistically significant
  difference was demonstrated. That alone does not prove equivalence. The CI also lies within a pre-specified,
  arbitrary ±2-point margin, so the AI added no measurable benefit.
* The AI was inconclusive in 586/600 scenarios.
* An earlier, apparent advantage over random shifts came from a development-test set that was not independent. It did
  not replicate (p = 0.28).
* On unseen stripe-shaped errors the half-spacing shift was numerically better (0.869 vs 0.838).

Protocol: [`docs/Confirmatory_Protocol.md`](docs/Confirmatory_Protocol.md). Full report:
[`docs/Validation_Report.md`](docs/Validation_Report.md).

## Quick start
Requires **Python 3.10+** (tested with Python 3.13.18).

```bash
# one-click launchers (create a virtual environment on first run)
./run_app.sh            # macOS / Linux
run_app.bat             # Windows (double-click)

# or manually
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app/streamlit_app.py                     # opens http://localhost:8501
```

Docker: `docker build -t doseblind . && docker run -p 8501:8501 doseblind`

## Reproduce everything
```bash
python -m pytest                          # 45 tests (≈ 10 s)
python -m experiments.train_model         # trains models/risk_model.joblib (≈ 4 min on 4 CPU cores)
python -m experiments.run_experiments     # dev-test, dev-stress, confirmatory and confirmatory-stress sets (≈ 4 min)
python -m experiments.make_figures        # results/figures/
python -m experiments.posthoc             # exploratory subgroup analysis
python scripts/write_results_docs.py      # regenerates docs/Validation_Report.md and docs/AI_Model_Card.md
```
All randomness is seeded; results are deterministic on the same library versions (`requirements.txt`).

## Repository structure
```
app/          Streamlit app (6 pages) + Plotly helpers + export
simulation/   dose model, deviations, detector array, measurement, evaluation metrics
ai/           features, trainable risk model, measurement-selection strategies
experiments/  training, development + confirmatory experiments, figures, post-hoc analysis
tests/        pytest suite (simulation, leakage/ground-truth isolation, model, app workflow, export)
configs/      experiment.json
models/       risk_model.joblib + training_report.json
results/      CSV results, summary_metrics.json, experiment_config.json, figures/,
              archive_v1/ (failed first run), archive_v2_devtest_original/ (original v2 outputs)
docs/         literature review, prior-art matrix, model, protocol, model card, validation, tests, audit, limitations
media/        logo, thumbnail, infographics, real app screenshots, gallery
submission/   technical report PDF, pitch deck, demo video, Devpost texts, Arabic explanation, judges' Q&A
scripts/      build scripts for brand, screenshots, gallery, video, report, deck
```

## Deploy on Streamlit Community Cloud (requires your own GitHub + Streamlit account)
See [`DEPLOYMENT.md`](DEPLOYMENT.md). In short:
1. Push this folder as the root of a GitHub repository named `DoseBlind-AI`. A **private** repository works with
   Streamlit Community Cloud once you grant access.
2. Go to share.streamlit.io, choose **Create app**, then select the repository, branch `main` and main file
   `app/streamlit_app.py`.
3. Under *Advanced settings* choose **Python 3.13**, then click *Deploy*.

The app needs no secrets. Docker is also supported (`Dockerfile`).

## Integrity notes
* Synthetic data only; no patient data. Ground truth is isolated from the AI and verified by tests.
* Negative and non-significant findings are reported. The failed first run is archived in `results/archive_v1/`, and the
  original development-test outputs in `results/archive_v2_devtest_original/`. The confirmatory evaluation was
  pre-registered in git before its data were generated (see `git log`).
* References were verified only as far as described in `docs/Literature_Review.md`. No novelty or patent claim.
* AI-assisted development (Claude). Third-party licenses: `THIRD_PARTY_LICENSES.md`. License: MIT.
