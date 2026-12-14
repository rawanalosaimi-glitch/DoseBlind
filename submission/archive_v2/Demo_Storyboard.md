# Demo Storyboard — DoseBlind AI (short, narrated)

Each scene uses an actual file in this repository.

## Scene 1 (00:00–00:08)
* **Show:** `media/gallery/01_title.png`
* **Caption:** DoseBlind AI: after a radiotherapy QA measurement, can AI choose where the next detector-array measurement goes?
* **Narration:** This is DoseBlind AI. We asked one question. After a radiotherapy QA measurement, can AI choose where the next detector array measurement should go?

## Scene 2 (00:08–00:16)
* **Show:** `media/gallery/02_problem.png`
* **Caption:** Detectors see dose only where they are. One measurement caught 83% of hidden hot and cold spots.
* **Narration:** Detector arrays only see dose where the detectors are. In our simulation, a single measurement caught 83 percent of the hidden hot and cold spots.

## Scene 3 (00:16–00:27)
* **Show:** `media/screenshots/06_lab_recommendation.png`
* **Caption:** A trained model maps where a missed deviation may hide, using only plan, geometry and residuals, and ranks every array shift.
* **Narration:** After the first measurement, a trained model estimates where a missed deviation may still hide. It uses only the plan, the geometry and the residuals, and then ranks every possible shift of the array.

## Scene 4 (00:27–00:33)
* **Show:** `media/screenshots/07_lab_comparison.png`
* **Caption:** Then one supplementary measurement is taken and strategies are compared with exactly the same budget.
* **Narration:** Then one supplementary measurement is taken, and all strategies are compared with exactly the same budget.

## Scene 5 (00:33–00:43)
* **Show:** `media/video_frames_short/card_methods.png`
* **Caption:** Our first test set was not independent, so we froze the model, pre-registered a protocol and tested once on new data.
* **Narration:** Our first test set had been reused while we fixed a failed first version, so it was not independent. We froze the model, committed a written protocol, and tested once on six hundred new scenarios.

## Scene 6 (00:43–00:56)
* **Show:** `media/gallery/08_results_sensitivity.png`
* **Caption:** Any second measurement helped (0.83 → ~0.91). AI 0.906 vs half-spacing shift 0.907: not better.
* **Narration:** Any second measurement helped. Sensitivity rose from zero point eight three to about zero point nine one. But the AI was not better than the standard half spacing shift: zero point nine zero six versus zero point nine zero seven.

## Scene 7 (00:56–01:05)
* **Show:** `media/gallery/10_ai_inconclusive.png`
* **Caption:** The AI was inconclusive in 586 of 600 scenarios: honest, but rarely actionable.
* **Narration:** The AI was inconclusive in 586 of 600 scenarios. It says so honestly, but it rarely has useful evidence.

## Scene 8 (01:05–01:12)
* **Show:** `media/gallery/09_results_paired.png`
* **Caption:** An earlier advantage over random shifts did not replicate on independent data.
* **Narration:** An earlier advantage over random shifts did not replicate on the independent data. We report both results.

## Scene 9 (01:12–01:22)
* **Show:** `media/video_frames_short/card_end.png`
* **Caption:** Simulation only, not a medical device. The standard shift is hard to beat. Detect the unseen. Measure with confidence.
* **Narration:** This is a simulation study, not a medical device. Our honest conclusion: the simple standard shift is hard to beat. DoseBlind AI. Detect the unseen. Measure with confidence.
