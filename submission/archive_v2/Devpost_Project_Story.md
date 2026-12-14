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
- **scikit-learn** `HistGradientBoostingClassifier` (5-member bootstrap ensemble) with isotonic calibration. It uses 19 features: distance to the nearest detector, plan gradient and curvature, nearby residuals and their noise-normalised size, and local flags.
- **Fair experiments.**
  - Data: 800 training and 200 validation scenarios, split by whole scenario. Model selection and calibration used only validation data.
  - Strategies, all with the **same budget** of one supplementary measurement: random shift, the standard half-spacing shift, two non-AI heuristics, AI-guided, and a conservative "AI-gated" policy.
  - A ground-truth "oracle" is shown as a non-deployable upper bound.
- **A pre-registered confirmatory test.** Our first test set had been used while we fixed a failed first version, so it was no longer independent. We therefore froze the model and code. Before generating any new data, we committed a written protocol to git: primary endpoint, statistical test and decision rules. We then evaluated **once** on 600 fresh scenarios plus 200 stress scenarios with stripe-shaped errors the model never saw.
- **Statistics:**
  - Cluster-bootstrap 95% confidence intervals.
  - **Scenario-level** paired tests: a sign-flip randomisation test and a clustered McNemar test. Several deviations in one scenario share one shift, so the ordinary McNemar independence assumption does not hold.
  - Holm adjustment for secondary comparisons.
- **Streamlit + Plotly** for the dashboard, **pytest** for the tests (including leakage checks and a headless app walkthrough), and Matplotlib for figures.

## Results (synthetic data, pre-registered confirmatory set)
600 independent scenarios with 938 hidden deviations:

| Strategy | Measurements | Sensitivity [95% CI] |
|---|---|---|
| Single measurement | 1 | 0.830 [0.806, 0.854] |
| Random shift | 2 | 0.897 [0.876, 0.916] |
| Half-spacing shift (standard) | 2 | 0.907 [0.888, 0.926] |
| AI-guided shift | 2 | 0.906 [0.888, 0.924] |
| AI-gated policy | 2 | 0.912 [0.893, 0.927] |
| Oracle (not deployable) | 2 | 0.947 [0.931, 0.961] |

- **Any second measurement helped a lot**: sensitivity rose from 0.830 to about 0.90.
- **AI-guided was not better than the standard half-spacing shift.** The difference was −0.001 (95% CI −0.012 to +0.010, scenario-level p = 1.0). No statistically significant difference was demonstrated. Non-significance alone does not prove equivalence. Our pre-specified ±2-percentage-point margin is arbitrary, and the whole interval lies within it. The honest reading is that **the AI added no measurable benefit**.
- **The AI was inconclusive in 586 of 600 scenarios (98%).** It reported either that it saw no evidence of a missed deviation, or that its preferred shift was not clearly better than the standard one. This is transparent, but it means the model rarely has actionable information.
- **An earlier advantage did not replicate.** On our earlier, non-independent test set, AI looked significantly better than a random shift (+0.031). On the fresh data that advantage shrank to +0.010 and was not significant (p = 0.28). This is why we report the confirmatory set as the primary evidence.
- **Unseen stripe-shaped errors:** the half-spacing shift (0.869) was numerically better than AI (0.838, p = 0.10).
- **Few false alarms:** error-free control scenarios rarely produced them (at most 2% of controls).
- **Headroom:** the oracle shows that a perfect risk map could gain about 4 percentage points with the same single shift. Our model captured none of that gap on independent data.

## Challenges we ran into
- **Our first version failed, and we kept the record.** In run 1 the model learned to predict *any* deviation. That made it point the extra measurement at errors that were **already flagged**, so it did worse than the half-spacing shift. We redefined the target as the risk of a deviation that was *missed*, which is the real question. Run 1 also used noise that was too high relative to the 3% action threshold, causing about 40% false alarms on error-free cases. Both runs are documented. Fixing these problems after looking at the test set made that test set non-independent. We dealt with this by pre-registering a fresh confirmatory evaluation, and it turned the apparent advantage into a null result.
- Keeping ground truth strictly separate from the AI, and making the comparison fair under an equal measurement budget.
- Defining "detected" in a spatially meaningful way rather than using pixel accuracy.

## Accomplishments that we're proud of
- A complete, reproducible pipeline with one command each for training, experiments, figures and tests, plus a clean-install check. The development-test results were reproduced exactly on re-run.
- An honest, pre-registered evaluation that reports a **null result** against the standard method, a failed first version, a stress test and an oracle upper bound.
- An app that never presents AI risk as a finding: only measured flags count, and the model can say "inconclusive."

## What we learned
- **Sparse sampling is a real, quantifiable blind spot.** On the confirmatory set, one measurement missed 17% of injected deviations, and 46% of the smallest ones (σ 1.5–2.5 mm).
- **A simple, well-chosen baseline is hard to beat.** The half-spacing shift was as good as our AI. AI must be tested against such baselines, not only against doing nothing.
- **A good point-level model is not a good decision.** Test AUC was 0.93, yet the shift choices did not improve.
- **Re-using a test set while fixing a model inflates results.** Pre-registration and fresh data are cheap in simulation, and they changed our conclusion.

## What's next for DoseBlind AI
1. Find out whether *any* observable signal can beat the half-spacing shift. The oracle gap suggests there is room, but our features did not capture it.
2. Phantom experiments with a real detector array and deliberately introduced errors.
3. Realistic detector geometries and response models, and MLC-type error models in training.
4. Multi-step adaptive measurement and gamma-based analysis.
5. Retrospective evaluation on clinical QA data with institutional approval, before any prospective study.

**Disclaimers:** All data are synthetic. DoseBlind AI is not a medical device and is not clinically validated. Our literature search was limited, and we make no novelty or patent claims. Fixed shifted-array measurements and AI reconstruction from sparse arrays already exist. This project was developed with the help of an AI coding assistant (Claude). All results were produced by the included code and can be reproduced.
