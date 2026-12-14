# Demo Storyboard — DoseBlind V3 (narrated)

Each scene uses an actual file in this repository.

## Scene 1 (00:00–00:08)
* **Show:** `media/gallery/01_title.png`
* **Caption:** DoseBlind: which delivery errors can your QA measurement not see?
* **Narration:** This is DoseBlind. Before a radiotherapy plan is checked, it answers one question: which delivery errors can this QA measurement not see?

## Scene 2 (00:08–00:22)
* **Show:** `media/gallery/02_problem.png`
* **Caption:** Detectors sit 5 to 10 mm apart; leaves are 5 mm wide. One measurement caught 90% of simulated errors, 81% of single-leaf errors.
* **Narration:** Detector arrays sample dose every five to ten millimetres, but a leaf is only five millimetres wide. In our simulation, one measurement caught 90 percent of physical errors, and only 81 percent of single leaf errors. A pass does not say what was missed.

## Scene 3 (00:22–00:34)
* **Show:** `media/gallery/03_solution.png`
* **Caption:** From the plan and detector geometry alone, it simulates every plausible leaf and jaw error and its detection probability.
* **Narration:** DoseBlind uses only the plan and the detector description. It simulates every plausible leaf and jaw error, applies detector averaging and noise, and computes the probability that each error would be flagged.

## Scene 4 (00:34–00:42)
* **Show:** `media/gallery/04_app_blind_spots_single_measurement.png`
* **Caption:** The result is a Blind-Spot Certificate: the smallest detectable error at each leaf row. Red rows are blind spots.
* **Narration:** The result is a blind spot certificate. For each leaf row it gives the smallest error the measurement can reliably detect. Red rows are blind spots.

## Scene 5 (00:42–00:47)
* **Show:** `media/gallery/05_app_recommended_policy.png`
* **Caption:** It then recommends zero, one or two shifted extra measurements, only where they are needed.
* **Narration:** It then recommends zero, one or two shifted extra measurements, only where they are needed.

## Scene 6 (00:47–00:56)
* **Show:** `media/gallery/06_app_injected_error_test.png`
* **Caption:** Test it: a 1 mm leaf error in the weakest row is missed by the standard shift and caught by two shifts.
* **Narration:** You can test it. Here a one millimetre leaf error in the weakest row is missed by the standard shift, and caught by the two shift pattern, as the certificate predicted.

## Scene 7 (00:56–01:03)
* **Show:** `media/video_frames_short/card_methods.png`
* **Caption:** Thresholds frozen on development data; protocol committed before 1000 fresh plans were generated and tested once.
* **Narration:** We froze all thresholds on development data, committed the protocol before the test data existed, and tested once on one thousand fresh plans.

## Scene 8 (01:03–01:07)
* **Show:** `media/gallery/09_results_calibration.png`
* **Caption:** Predictions made before measuring were calibrated: ECE 0.006, AUC 0.998.
* **Narration:** The predictions, made before any measurement, matched what really happened.

## Scene 9 (01:07–01:17)
* **Show:** `media/gallery/08_results_tradeoff.png`
* **Caption:** Same sensitivity as always taking two extra measurements, with 27% fewer. Not better than the standard half shift.
* **Narration:** Used to allocate measurements, it matched always taking two extra measurements, with 27 percent fewer. But it was not better than the standard half shift, so our primary endpoint was not met.

## Scene 10 (01:17–01:22)
* **Show:** `media/gallery/10_results_robustness_negative.png`
* **Caption:** Negative result: on error shapes outside its library, certificate-based choices lost sensitivity.
* **Narration:** And on error shapes outside its library, it did worse. We report that too.

## Scene 11 (01:22–01:29)
* **Show:** `media/video_frames_short/card_end.png`
* **Caption:** Synthetic simulation only. Not a medical device. Detect the unseen. Measure with confidence.
* **Narration:** This is a simulation study, not a medical device. DoseBlind. Detect the unseen. Measure with confidence.
