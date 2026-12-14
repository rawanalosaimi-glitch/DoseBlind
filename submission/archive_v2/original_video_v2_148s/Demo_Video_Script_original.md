# Demo Video Script — DoseBlind AI

Total length: 148 s. Simple English narration; read at a calm pace. The MP4 (`submission/DoseBlind_AI_Demo.mp4`) is composed from **real app screenshots** and **real result figures**, with these lines burned in as captions (no voice track). You may record your own voice over it.

| # | Time | Visual (file) | Required app interaction | On-screen text / caption = narration |
|---|---|---|---|---|
| 1 | 00:00–00:08 | Title card (concept graphic) (`media/gallery/01_title.png`) | – | Hi! This is DoseBlind AI. Our question: after a QA measurement, where should the next detector-array measurement go? |
| 2 | 00:08–00:21 | Problem infographic (concept graphic) (`media/gallery/02_problem.png`) | – | Detector arrays only see dose where detectors are. In our simulation, one measurement caught 81% of hidden hot and cold spots; small ones between detectors were often missed. |
| 3 | 00:21–00:33 | Solution infographic (concept graphic) (`media/gallery/03_solution.png`) | – | DoseBlind AI estimates where a deviation may still be hidden, then recommends one shift of the whole array for a supplementary measurement. |
| 4 | 00:33–00:43 | App: Simulation Lab controls (`media/screenshots/03_lab_controls.png`) | Set field, spacing, detector size, noise, errors, seed | This is the working app. I choose the field type, detector spacing and size, noise level, and the hidden errors. |
| 5 | 00:43–00:55 | App: Generate Scenario → Run Initial Measurement (`media/screenshots/04_lab_initial_measurement.png`) | Click both buttons | I generate a scenario and run the initial measurement. Each detector reading is compared with the expected value from the plan. One detector is flagged. |
| 6 | 00:55–01:09 | App: Analyze Blind Spots → Run AI Recommendation (`media/screenshots/06_lab_recommendation.png`) | Click both buttons | The trained model builds a risk map using only what a physicist would know: the plan, the geometry and the residuals. It then ranks every possible array shift and recommends one. |
| 7 | 01:09–01:21 | App: Perform Supplementary Measurement → Compare Results (`media/screenshots/07_lab_comparison.png`) | Click both buttons | After the supplementary measurement, we compare strategies. In this illustrative scenario the AI-guided shift found both deviations; the half-spacing shift found one. |
| 8 | 01:21–01:31 | App: ground-truth toggle (`media/screenshots/08_lab_ground_truth.png`) | Toggle 'Show simulation ground truth' | The ground truth is shown only for teaching. It is isolated in the code and never used by the AI — we test this automatically. |
| 9 | 01:31–01:40 | App: AI Analysis page (`media/screenshots/10_ai_ranking.png`) | Open 'AI Analysis' | The AI Analysis page shows the candidate ranking, the input features and an uncertainty status. When evidence is weak, it says so. |
| 10 | 01:40–01:55 | Result figure from results/figures (`media/gallery/08_results_sensitivity.png`) | – | We tested on 600 held-out scenarios with equal budgets. Sensitivity rose from 0.81 with one measurement to 0.90 with the standard half-spacing shift and 0.908 with AI guidance. |
| 11 | 01:55–02:06 | Paired comparison figure (`media/gallery/09_results_paired.png`) | – | AI clearly beat random shifts, but its advantage over the half-spacing shift was small and not statistically significant. |
| 12 | 02:06–02:19 | Limitations card (`media/video_frames/card_limitations.png`) | – | This is a simulation study, not a medical device. On a new error shape, the simple half-shift did slightly better, so real phantom validation is the next step. |
| 13 | 02:19–02:28 | End card (`media/video_frames/card_end.png`) | – | DoseBlind AI: detect the unseen, measure with confidence. Thank you! |

## Live-demo variant
If presenting live: `streamlit run app/streamlit_app.py`, open Simulation Lab, set field type `multi_region`, spacing 10 mm, seed 3 (other controls default), then press the buttons in order: Generate Scenario → Run Initial Measurement → Analyze Blind Spots → Run AI Recommendation → Perform Supplementary Measurement → Compare Results. Say clearly that this scenario was chosen to illustrate the workflow and is not representative.
