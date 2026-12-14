# Demo Video Script — DoseBlind AI (short, narrated)

The MP4 (`submission/DoseBlind_AI_Demo_Short.mp4`) is composed from **real app screenshots** and **real result figures**, with burned-in captions and a **synthetic English narration** (Piper TTS, LibriTTS voice, CC BY 4.0). You may replace the narration with your own voice by reading the 'Narration' column.

| # | Time | Visual (file) | Caption | Narration (spoken) |
|---|---|---|---|---|
| 1 | 00:00–00:08 | `media/gallery/01_title.png` | DoseBlind AI: after a radiotherapy QA measurement, can AI choose where the next detector-array measurement goes? | This is DoseBlind AI. We asked one question. After a radiotherapy QA measurement, can AI choose where the next detector array measurement should go? |
| 2 | 00:08–00:16 | `media/gallery/02_problem.png` | Detectors see dose only where they are. One measurement caught 83% of hidden hot and cold spots. | Detector arrays only see dose where the detectors are. In our simulation, a single measurement caught 83 percent of the hidden hot and cold spots. |
| 3 | 00:16–00:27 | `media/screenshots/06_lab_recommendation.png` | A trained model maps where a missed deviation may hide, using only plan, geometry and residuals, and ranks every array shift. | After the first measurement, a trained model estimates where a missed deviation may still hide. It uses only the plan, the geometry and the residuals, and then ranks every possible shift of the array. |
| 4 | 00:27–00:33 | `media/screenshots/07_lab_comparison.png` | Then one supplementary measurement is taken and strategies are compared with exactly the same budget. | Then one supplementary measurement is taken, and all strategies are compared with exactly the same budget. |
| 5 | 00:33–00:43 | `media/video_frames_short/card_methods.png` | Our first test set was not independent, so we froze the model, pre-registered a protocol and tested once on new data. | Our first test set had been reused while we fixed a failed first version, so it was not independent. We froze the model, committed a written protocol, and tested once on six hundred new scenarios. |
| 6 | 00:43–00:56 | `media/gallery/08_results_sensitivity.png` | Any second measurement helped (0.83 → ~0.91). AI 0.906 vs half-spacing shift 0.907: not better. | Any second measurement helped. Sensitivity rose from zero point eight three to about zero point nine one. But the AI was not better than the standard half spacing shift: zero point nine zero six versus zero point nine zero seven. |
| 7 | 00:56–01:05 | `media/gallery/10_ai_inconclusive.png` | The AI was inconclusive in 586 of 600 scenarios: honest, but rarely actionable. | The AI was inconclusive in 586 of 600 scenarios. It says so honestly, but it rarely has useful evidence. |
| 8 | 01:05–01:12 | `media/gallery/09_results_paired.png` | An earlier advantage over random shifts did not replicate on independent data. | An earlier advantage over random shifts did not replicate on the independent data. We report both results. |
| 9 | 01:12–01:22 | `media/video_frames_short/card_end.png` | Simulation only, not a medical device. The standard shift is hard to beat. Detect the unseen. Measure with confidence. | This is a simulation study, not a medical device. Our honest conclusion: the simple standard shift is hard to beat. DoseBlind AI. Detect the unseen. Measure with confidence. |

Total length: 82 s.
