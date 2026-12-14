## Inspiration
In radiotherapy, patient-specific quality assurance (QA) often uses a detector array: a grid of small detectors placed in a phantom to measure the delivered dose. As a medical physics student I learned that these detectors sit several millimetres apart and each one averages the dose over its own area. A small hot or cold spot that falls *between* detectors can therefore pass QA unnoticed. A common remedy is to repeat the measurement with the array shifted by half a detector spacing. That made us ask a simple question: **if we take one extra measurement, can AI tell us where to put it?**

## What it does
DoseBlind AI is a simulation-based research prototype (not a medical device) with three parts:

1. **A transparent 2-D QA simulator.** It generates synthetic reference dose maps (rectangular, circular, wedged, multi-region, concave high-gradient), hides random hot/cold spots in the "delivered" dose, and simulates a detector array with finite spacing, area averaging and measurement noise.
2. **A trained AI risk model.** After the initial measurement, a calibrated ensemble of gradient-boosted trees estimates, for every point, the probability that an out-of-tolerance deviation is present **and was missed**. It uses only information a physicist would have: the plan, the detector geometry and the measured residuals. The hidden ground truth is isolated in code and never reaches the model (checked by automated tests).
3. **A measurement recommender.** It scores every feasible translation of the whole array by risk-weighted coverage and recommends one, or says the evidence is inconclusive.

An interactive Streamlit app lets you run the full workflow: Generate Scenario → Initial Measurement → Analyze Blind Spots → AI Recommendation → Supplementary Measurement → Compare → Export. It also has pages for AI analysis, validation results, scientific background and limitations.

## How we built it
- **Python, NumPy, SciPy** for the dose model, detector area-averaging (sub-sampled integration), noise and the evaluation logic.
- **scikit-learn** `HistGradientBoostingClassifier` (5-member bootstrap ensemble) with isotonic calibration. 19 features: distance to the nearest detector, plan gradient and curvature, nearby residuals and their noise-normalised size, and local flags.
- **Fair experiments:** 800 training, 200 validation and 600 held-out test scenarios, split by whole scenario. Model selection and calibration used only validation data. We compared six strategies with the **same budget** (one supplementary measurement): random shift, the standard half-spacing shift, two non-AI heuristics, and AI-guided. A ground-truth "oracle" is shown as a non-deployable upper bound. A 200-scenario **stress test** used stripe-shaped errors that the model never saw in training.
- **Statistics:** cluster-bootstrap 95% confidence intervals and exact McNemar tests on paired outcomes.
- **Streamlit + Plotly** for the dashboard, **pytest** (43 tests, including leakage checks and a headless app walkthrough), and Matplotlib for figures.

## Results (synthetic data)
On the 600-scenario held-out test set (878 hidden deviations):

| Strategy | Measurements | Sensitivity [95% CI] |
|---|---|---|
| Single measurement | 1 | 0.813 [0.788, 0.840] |
| Random shift | 2 | 0.877 [0.854, 0.901] |
| Half-spacing shift (standard) | 2 | 0.900 [0.879, 0.919] |
| **AI-guided shift** | 2 | **0.908 [0.886, 0.927]** |
| Oracle (not deployable) | 2 | 0.933 [0.916, 0.949] |

- Any second measurement helped a lot. AI-guided was **significantly better than a random shift** (+0.031, p < 0.001).
- Compared with the standard half-spacing shift, AI-guided was slightly better (+0.008), but **this difference was not statistically significant** (95% CI −0.005 to +0.021, p = 0.28).
- On the stress test with unseen stripe-shaped errors, the half-spacing shift was slightly better than AI (0.895 vs 0.883, not significant). This shows a real generalisation limit.
- Error-free control scenarios rarely produced false alarms (≤ 2% of controls on the test set).

## Challenges we ran into
- **Our first version failed, and we kept the record.** In run 1 the model learned to predict *any* deviation. That made it point the extra measurement at errors that were **already flagged**, so it did worse than the half-spacing shift. We redefined the target as the risk of a deviation that was *missed*, which is the real question. Run 1 also used noise that was too high relative to the 3% action threshold, causing about 40% false alarms on error-free cases. Both runs are documented.
- Keeping ground truth strictly separate from the AI, and making the comparison fair under an equal measurement budget.
- Defining "detected" in a spatially meaningful way rather than using pixel accuracy.

## Accomplishments that we're proud of
- A complete, reproducible pipeline with one command each for training, experiments, figures and tests, plus a clean-install check.
- An honest evaluation that includes a negative first result, a stress test, an oracle upper bound and non-significant findings.
- An app that never presents AI risk as a finding: only measured flags count, and the model can say "inconclusive."

## What we learned
- Sparse sampling is a real, quantifiable blind spot. In our simulation, one measurement missed about 19% of injected deviations, and about 53% of the smallest ones (σ 1.5–2.5 mm).
- A simple, well-chosen baseline (the half-spacing shift) is hard to beat. AI must be tested against it, not only against doing nothing.
- The *target* of a model matters as much as the model itself.

## What's next for DoseBlind AI
1. Phantom experiments with a real detector array and deliberately introduced errors.
2. Realistic detector geometries and response models, and MLC-type error models in training.
3. Multi-step adaptive measurement and gamma-based analysis.
4. Retrospective evaluation on clinical QA data with institutional approval, before any prospective study.

**Disclaimers:** All data are synthetic. DoseBlind AI is not a medical device and is not clinically validated. Our literature search was limited, and we make no novelty or patent claims. This project was developed with the help of an AI coding assistant (Claude). All results were produced by the included code and can be reproduced.
