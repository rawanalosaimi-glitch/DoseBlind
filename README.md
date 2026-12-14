<p align="center"><img src="media/logo/doseblind_logo_horizontal_dark.png" width="560" alt="DoseBlind"></p>

# DoseBlind: a QA Blind-Spot Certificate
**Detect the unseen. Measure with confidence.**

Before a radiotherapy plan is delivered for patient-specific QA, DoseBlind computes **which physically plausible MLC-leaf and
jaw errors the planned detector-array measurement could miss**. For each leaf row and jaw it reports the **minimum
detectable error (MDE95)**, flags **blind spots** (MDE95 > 1 mm), and recommends whether this plan needs **0, 1 or 2
supplementary shifted measurements**.

It is a deterministic physics calculation: a hypothesis library, area-averaged detector response and a noise model.
It uses **no machine learning**. This is a research prototype on synthetic data: not a medical device and not clinically
validated. It never replaces mandatory QA.

> Repository name note: the folder and repository keep the historical name `DoseBlind-AI`. The V2 machine-learning approach
> was tested, gave a pre-registered null result, and is kept as an archived baseline. V3 deliberately uses no ML.

## Key results: V3 pre-registered confirmatory evaluation (1000 fresh synthetic plans, 843 relevant errors, 152 error-free controls)
| Measurement policy | Extra measurements / plan | Sensitivity [95% CI] | Single-leaf errors |
|---|---|---|---|
| Initial array only | 0.00 | 0.900 [0.880, 0.921] | 0.810 |
| +1 half-spacing shift (conventional) | 1.00 | 0.970 [0.958, 0.981] | 0.934 |
| +1 V2 AI-guided shift (archived ML) | 1.00 | 0.975 [0.964, 0.985] | 0.945 |
| +1 certificate-optimised shift | 1.00 | 0.976 [0.966, 0.986] | 0.950 |
| Spacing rule 0/1/2 by pitch | 1.05 | 0.975 [0.964, 0.986] | 0.942 |
| **Certificate allocation, T=0.80** | 0.98 | 0.976 [0.966, 0.986] | 0.948 |
| +2 one-third shifts (always) | 2.00 | 0.981 [0.972, 0.989] | 0.959 |
| **Certificate allocation, T=0.92** | 1.45 | 0.982 [0.973, 0.991] | 0.961 |
| +1 oracle shift (not deployable) | 1.00 | 0.993 [0.987, 0.998] | 0.986 |

| Pre-registered endpoint | Result | Verdict |
|---|---|---|
| Primary: allocation T=0.80 vs half shift (about 1 extra each) | Δ +0.006 [-0.002, +0.014], p = 0.27 | **not met** |
| S1: allocation T=0.92 vs always two extra | Δ +0.001 [+0.000, +0.004] with **27% fewer** extra deliveries | **met** |
| S2: allocation vs a pitch-only rule | Δ +0.001, p = 1.00 | not met |
| S3: certificate prediction quality | AUC 0.998, ECE 0.006, Brier 0.0113 (naive geometric check 0.0153) | **met** |

**Honest bottom line.**
- The certificate reliably predicts, before measuring, which errors a given measurement will miss.
- Used for allocation, it gave the same sensitivity as "always two extra" with about a quarter fewer supplementary deliveries.
- It did **not** beat the conventional half-spacing shift at a one-measurement budget.
- A simple pitch-based rule (chosen post hoc) captured most of the saving.
- For error shapes outside its library (stripes) its choices **lost sensitivity**: Δ -0.039 vs the half shift.

Full details: [`docs/V3_Validation_Report.md`](docs/V3_Validation_Report.md). Method:
[`docs/V3_Method.md`](docs/V3_Method.md). Protocol: [`docs/V3_Confirmatory_Protocol.md`](docs/V3_Confirmatory_Protocol.md).
Prior art: [`docs/V3_Prior_Art_Matrix.md`](docs/V3_Prior_Art_Matrix.md).

## Version history (nothing removed)
| Version | Question | Outcome | Where |
|---|---|---|---|
| V1 | Can ML predict missed deviations? | Failed (label design flaw) | `results/archive_v1/` |
| V2 | Can AI choose a better supplementary shift? | Pre-registered null: AI − half shift = −0.001; inconclusive in 586/600 | `results/`, `docs/Validation_Report.md`, V2 app pages |
| V3 | Can we certify what a measurement cannot see, and use it to allocate measurements? | Certificate validated; allocation saves deliveries vs always-two; not better than the conventional single shift | `results/v3/`, `docs/V3_*` |

## Quick start
Requires **Python 3.10+** (tested with Python 3.13).
```bash
./run_app.sh            # macOS / Linux  (run_app.bat on Windows)
# or
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```
Open **Blind-Spot Certificate** and press *Compute certificate*, then inject a physical error to test the prediction.

## Reproduce
```bash
python -m pytest                                   # full test suite
python -m experiments.v3_run --split v3_dev --shape physical --n 300 --out results/v3/dev   # development
python -m experiments.v3_run --protocol            # frozen confirmatory run (about 4 min on 4 cores)
python -m experiments.v3_figures                   # figures + post-hoc spacing-rule analysis
python scripts/write_v3_docs.py                    # headline.json + docs/V3_Validation_Report.md
# V2 (archived): experiments.train_model / run_experiments / make_figures / posthoc
```

## Repository structure
```
observability/  V3 blind-spot certificate (hypothesis library, detector model, MDE95, allocation)
simulation/     planar dose, physical error model (physical.py), detector array, measurement, metrics
experiments/    V3 runner + figures; V2 training/experiments (archived)
ai/             V2 ML model and strategies (kept as a compared baseline)
app/            Streamlit app: Overview, Blind-Spot Certificate, V3 Validation, V2 archive pages
tests/          pytest suite
results/v3/     V3 dev + confirmatory results, figures, headline.json   (results/ = V2, archive_v1 = V1)
docs/           V3 method, protocol, validation report, prior-art matrix; V1/V2 documents
media/          logo, thumbnail, infographics, real screenshots (archive_v2/ for V2), gallery
submission/     report PDF, deck, demo video, Devpost texts, Arabic explanation, judges' Q&A
```

## Deploy (requires your own GitHub + Streamlit accounts)
See [`DEPLOYMENT.md`](DEPLOYMENT.md): main file `app/streamlit_app.py`, Python 3.13, no secrets.

## Integrity notes
- Synthetic data only. Ground truth is isolated: the certificate takes `PlanInfo` only (tested).
- The pre-registration commit precedes the confirmatory results commit (`git log`).
- All negative results are reported. We make no claim of worldwide originality, clinical validity or legal clearance.
- AI-assisted development (Claude). Third-party licenses: `THIRD_PARTY_LICENSES.md`. License: MIT.
