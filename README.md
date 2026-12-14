<p align="center"><img src="media/logo/doseblind_logo_horizontal_dark.png" width="560" alt="DoseBlind AI"></p>

# DoseBlind AI
**Detect the unseen. Measure with confidence.**

An AI-guided adaptive measurement strategy for identifying potentially missed dose deviations in radiotherapy QA:
**a simulation-based research prototype**, not a medical device and not clinically validated.

After an initial detector-array measurement, a calibrated gradient-boosted ensemble estimates where an
out-of-tolerance deviation may still be **undetected**, and a transparent optimiser recommends **one whole-array
translation** for a supplementary measurement. If the evidence is inconclusive, it says so.

## Key results (synthetic held-out test: 600 scenarios, 878 deviations; equal budget)
| Strategy | Meas. | Sensitivity [95% CI] |
|---|---|---|
| Single measurement | 1 | 0.813 [0.788, 0.840] |
| Random shift | 2 | 0.877 [0.854, 0.901] |
| Fixed half-spacing shift | 2 | 0.900 [0.879, 0.919] |
| **AI-guided** | 2 | **0.908 [0.886, 0.927]** |
| Oracle (ground truth, not deployable) | 2 | 0.933 [0.916, 0.949] |

AI beats random shifts (p < 0.001). Its advantage over the half-spacing shift is **not statistically significant**
(+0.008, 95% CI −0.005 to +0.021). On unseen stripe-shaped errors (stress test) the half-spacing shift was slightly
better. Full report: [`docs/Validation_Report.md`](docs/Validation_Report.md).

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
python -m pytest                          # 43 tests (≈ 10 s)
python -m experiments.train_model         # trains models/risk_model.joblib (≈ 4 min on 4 CPU cores)
python -m experiments.run_experiments     # results/*.csv, summary_metrics.json (≈ 1 min)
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
experiments/  training, held-out experiments, figures, post-hoc analysis
tests/        pytest suite (simulation, leakage/ground-truth isolation, model, app workflow, export)
configs/      experiment.json
models/       risk_model.joblib + training_report.json
results/      CSV results, summary_metrics.json, experiment_config.json, figures/, archive_v1/ (superseded first run)
docs/         literature review, prior-art matrix, model, protocol, model card, validation, tests, audit, limitations
media/        logo, thumbnail, infographics, real app screenshots, gallery
submission/   technical report PDF, pitch deck, demo video, Devpost texts, Arabic explanation, judges' Q&A
scripts/      build scripts for brand, screenshots, gallery, video, report, deck
```

## Deploy (requires your own account)
**Streamlit Community Cloud (free):** push this folder to a GitHub repository → share.streamlit.io → *New app* →
choose the repo, branch, main file `app/streamlit_app.py`, Python 3.13 under *Advanced settings* → *Deploy*.
Hugging Face Spaces (Docker SDK) also works with the included `Dockerfile`.

## Integrity notes
* Synthetic data only; no patient data. Ground truth is isolated from the AI and verified by tests.
* Negative and non-significant findings are reported; the superseded first run is archived in `results/archive_v1/`.
* References were verified only as far as described in `docs/Literature_Review.md`. No novelty or patent claim.
* AI-assisted development (Claude). Third-party licenses: `THIRD_PARTY_LICENSES.md`. License: MIT.
