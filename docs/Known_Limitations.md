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
6. **No benefit over the standard method.** On the pre-registered confirmatory set, AI-guided selection was not
   better than the fixed half-spacing shift (Δ −0.001, 95 % CI −0.012 to +0.010). Non-significance does not by itself
   establish equivalence. Within an arbitrary, pre-specified ±2-point margin the AI added no measurable benefit.
6a. **Mostly inconclusive.** The AI reported `low_evidence` or `not_distinguishable` in 586/600 confirmatory and
   581/600 development-test scenarios. In practice it rarely carries actionable information. The `ok` subgroup
   (14 scenarios) is too small to support claims, and its direction reversed on the stress set.
6b. **Development-test set not independent.** The v2 design was revised after viewing v1 results and a quick check
   on the same seeds. Its numbers are optimistically biased: the AI's advantage over random shifts did not replicate
   on confirmatory data. Only the confirmatory sets are independent, and they come from the same simulator.
6c. **Clustered outcomes.** Deviations in a scenario share one shift. Inference therefore uses scenario-level tests.
   The per-deviation McNemar p-values are shown for reference only.
7. **Calibration** reflects the synthetic distribution; ensemble spread underestimates total uncertainty.
8. **Detection matching** uses a footprint at τ/2 and an attribution radius of a/2 + 1 mm — a reasonable but
   arbitrary choice; other definitions would change absolute numbers.
9. **One supplementary measurement** only; multi-step adaptive sequences were not studied.
10. **Literature search** was limited (no full-text databases, minimal patent search). No novelty claim.

## Software
1. The trained model file requires the pinned scikit-learn version (1.10.0) to load.
2. Streamlit app is single-user and stateless across sessions; no authentication (none needed: no real data).
3. Demo videos are composed from real app screenshots, because screen recording was not possible in the build
   environment. The short (<2 min) video has synthetic English narration (Piper TTS, LibriTTS voice, CC BY 4.0). The
   original longer video has no narration, and its numbers come from the non-independent development-test set.
4. Not deployed publicly (requires the user's own account).

## Regulatory / clinical
Not a medical device, not clinically validated, no regulatory submission, no ethics approval required or obtained
(no human data). Any clinical use would require phantom validation, retrospective and prospective studies, a quality
management system and regulatory assessment.

## V3 (Blind-Spot Certificate): additional limitations
1. **Library dependence.** The certificate certifies only the hypothesised error family: single leaves, banks and jaws as
   edge shifts on a 5 mm leaf grid along x. On error shapes outside it (V2 Gaussian blobs and stripes), certificate-based
   shift choices and allocation lost sensitivity compared with fixed geometric policies (`docs/V3_Validation_Report.md` §3).
2. **Primary endpoint not met.** At about one supplementary measurement per plan, certificate allocation was not better
   than the conventional half-spacing shift.
3. **Simple rules are competitive.** A post hoc pitch-only rule achieved most of the S1 measurement saving.
4. **Idealised physics.** 2-D planar synthetic fields; no transmission, tongue-and-groove, leaf-tip modelling, arcs or 3-D
   dose. Independent Gaussian detector noise. Perfect array positioning for shifts.
5. **Thresholds.** T = 0.80 / 0.92, the 1 mm blind-spot threshold and the −0.01 non-inferiority margin are design choices
   made on development data or before testing. They are not clinical standards.
6. **The prediction validation is in silico.** The certificate was validated against the same simulator family that defines
   the errors. Validation against real measurements would be required.
