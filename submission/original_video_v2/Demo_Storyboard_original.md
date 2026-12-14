# Demo Storyboard — DoseBlind AI

Each scene uses an actual file in this repository.

## Scene 1 (00:00–00:08) — Title card (concept graphic)
* **Show:** `media/gallery/01_title.png`
* **Do in app:** nothing (static graphic)
* **Narration / caption:** Hi! This is DoseBlind AI. Our question: after a QA measurement, where should the next detector-array measurement go?

## Scene 2 (00:08–00:21) — Problem infographic (concept graphic)
* **Show:** `media/gallery/02_problem.png`
* **Do in app:** nothing (static graphic)
* **Narration / caption:** Detector arrays only see dose where detectors are. In our simulation, one measurement caught 81% of hidden hot and cold spots; small ones between detectors were often missed.

## Scene 3 (00:21–00:33) — Solution infographic (concept graphic)
* **Show:** `media/gallery/03_solution.png`
* **Do in app:** nothing (static graphic)
* **Narration / caption:** DoseBlind AI estimates where a deviation may still be hidden, then recommends one shift of the whole array for a supplementary measurement.

## Scene 4 (00:33–00:43) — App: Simulation Lab controls
* **Show:** `media/screenshots/03_lab_controls.png`
* **Do in app:** Set field, spacing, detector size, noise, errors, seed
* **Narration / caption:** This is the working app. I choose the field type, detector spacing and size, noise level, and the hidden errors.

## Scene 5 (00:43–00:55) — App: Generate Scenario → Run Initial Measurement
* **Show:** `media/screenshots/04_lab_initial_measurement.png`
* **Do in app:** Click both buttons
* **Narration / caption:** I generate a scenario and run the initial measurement. Each detector reading is compared with the expected value from the plan. One detector is flagged.

## Scene 6 (00:55–01:09) — App: Analyze Blind Spots → Run AI Recommendation
* **Show:** `media/screenshots/06_lab_recommendation.png`
* **Do in app:** Click both buttons
* **Narration / caption:** The trained model builds a risk map using only what a physicist would know: the plan, the geometry and the residuals. It then ranks every possible array shift and recommends one.

## Scene 7 (01:09–01:21) — App: Perform Supplementary Measurement → Compare Results
* **Show:** `media/screenshots/07_lab_comparison.png`
* **Do in app:** Click both buttons
* **Narration / caption:** After the supplementary measurement, we compare strategies. In this illustrative scenario the AI-guided shift found both deviations; the half-spacing shift found one.

## Scene 8 (01:21–01:31) — App: ground-truth toggle
* **Show:** `media/screenshots/08_lab_ground_truth.png`
* **Do in app:** Toggle 'Show simulation ground truth'
* **Narration / caption:** The ground truth is shown only for teaching. It is isolated in the code and never used by the AI — we test this automatically.

## Scene 9 (01:31–01:40) — App: AI Analysis page
* **Show:** `media/screenshots/10_ai_ranking.png`
* **Do in app:** Open 'AI Analysis'
* **Narration / caption:** The AI Analysis page shows the candidate ranking, the input features and an uncertainty status. When evidence is weak, it says so.

## Scene 10 (01:40–01:55) — Result figure from results/figures
* **Show:** `media/gallery/08_results_sensitivity.png`
* **Do in app:** nothing (static graphic)
* **Narration / caption:** We tested on 600 held-out scenarios with equal budgets. Sensitivity rose from 0.81 with one measurement to 0.90 with the standard half-spacing shift and 0.908 with AI guidance.

## Scene 11 (01:55–02:06) — Paired comparison figure
* **Show:** `media/gallery/09_results_paired.png`
* **Do in app:** nothing (static graphic)
* **Narration / caption:** AI clearly beat random shifts, but its advantage over the half-spacing shift was small and not statistically significant.

## Scene 12 (02:06–02:19) — Limitations card
* **Show:** `media/video_frames/card_limitations.png`
* **Do in app:** nothing (static graphic)
* **Narration / caption:** This is a simulation study, not a medical device. On a new error shape, the simple half-shift did slightly better, so real phantom validation is the next step.

## Scene 13 (02:19–02:28) — End card
* **Show:** `media/video_frames/card_end.png`
* **Do in app:** nothing (static graphic)
* **Narration / caption:** DoseBlind AI: detect the unseen, measure with confidence. Thank you!
