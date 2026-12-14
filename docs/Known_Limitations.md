# Known Limitations

## Scientific
1. **Synthetic data only.** No real detector measurements, phantoms, treatment plans or patient data.
2. **2-D planar model.** No depth dose, phantom geometry, arc/rotational delivery or 3-D dose reconstruction.
3. **Simplified physics.** Analytic fields with error-function penumbra; idealised detector response (no energy,
   angular, dose-rate or temperature dependence; no cross-talk; square sensitive areas; exact positioning).
4. **Error model.** Training used additive Gaussian hot/cold spots. Real delivery errors (MLC leaf offsets, output
   drift, collimator rotation, set-up errors) differ. The stripe stress test shows the learned risk transfers
   imperfectly; the fixed half-spacing shift was numerically better there.
5. **Flag rule.** A pure dose-difference threshold (3 % of D_ref,max, 10 % low-dose cut) instead of gamma analysis.
6. **Main result is not statistically significant** against the fixed half-spacing shift on the held-out test set.
7. **Calibration** reflects the synthetic distribution; ensemble spread underestimates total uncertainty.
8. **Detection matching** uses a footprint at τ/2 and an attribution radius of a/2 + 1 mm — a reasonable but
   arbitrary choice; other definitions would change absolute numbers.
9. **One supplementary measurement** only; multi-step adaptive sequences were not studied.
10. **Literature search** was limited (no full-text databases, minimal patent search). No novelty claim.

## Software
1. The trained model file requires the pinned scikit-learn version (1.10.0) to load.
2. Streamlit app is single-user and stateless across sessions; no authentication (none needed: no real data).
3. Demo video is composed from real app screenshots (screen recording was not possible in the build environment) and has no voice narration.
4. Not deployed publicly (requires the user's own account).

## Regulatory / clinical
Not a medical device, not clinically validated, no regulatory submission, no ethics approval required or obtained
(no human data). Any clinical use would require phantom validation, retrospective and prospective studies, a quality
management system and regulatory assessment.
