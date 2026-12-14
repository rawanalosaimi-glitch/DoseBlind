# Novelty and Prior-Art Matrix

Reference numbers point to `docs/Literature_Review.md`. Verification tags and search limitations are explained there.
"Similarity" is our qualitative judgement from titles/abstract snippets, not from full-text reading.

| # | Existing solution | Year | Methodology | Main contribution | Limitations (relevant to this problem) | Similarity to DoseBlind AI | Potential differentiation | Reference |
|---|---|---|---|---|---|---|---|---|
| 1 | Fixed half-spacing shifted & merged ion-chamber array (seven29 / OCTAVIUS) | see ref. | Second acquisition with the array moved 5 mm; merge | Doubles sampling density (729 → 1458 points) | Same shift for every plan; second measurement always required | **High** (same physical action: translate whole array once) | Shift chosen **per measurement** from observed residuals and plan | [12] https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5714639/ |
| 2 | MapCHECK 2 doubled detector density | 2014 | Regular + shifted measurement merged; effect on PDP (3DVH) | Doubling recommended for small targets | Fixed shift; evaluates a reconstruction method, not shift choice | High | Adaptive choice; explicit missed-deviation endpoint | [11] doi:10.1120/jacmp.v15i1.4457 |
| 3 | I'mRT MatriXX spatial-resolution improvement | see ref. | Multiple acquisitions to improve resolution / area | Higher effective resolution | Fixed acquisition pattern | High | Adaptive, risk-weighted pattern | [13] PMC2807681 |
| 4 | Detector-resolution studies (gamma, SRS) | see refs. | Compare passing rates vs. detector resolution | Quantifies resolution dependence | Characterisation, no adaptive remedy | Medium | Proposes and tests an adaptive remedy | [15] PMC5849818; [16] PMC10860444 |
| 5 | TG-218 tolerance / methodology | 2018 | Consensus recommendations | Action/tolerance limits, methodology | Not focused on sampling density | Low (context) | Uses a TG-218-style dose-difference threshold as the flag rule | [1] doi:10.1002/mp.12810 |
| 6 | Planar passing rates vs. clinical errors | 2010–2011 | Error-injection studies | Planar QA can miss clinically relevant errors | Identifies problem; no sampling remedy | Medium (motivation) | Targets one mechanism (under-sampling) | [3] doi:10.1118/1.3544657; [4] doi:10.1118/1.3425781 |
| 7 | Virtual QA with machine learning | 2016–2018 | Predict gamma passing rate from plan features | Triage/predict QA outcome | Does not decide where to measure | Medium (ML in PSQA) | ML output is a **measurement location**, not a pass/fail | [8] doi:10.1118/1.4953835; [9] doi:10.1002/mp.12890 |
| 8 | Neural super-resolution from sparse arrays | 2025–2026 (abstracts) | Neural networks / INR reconstruct fine dose from sparse data | Higher apparent resolution without extra measurement | Infers unmeasured values; cannot observe errors absent from data/prior | Medium–High (same problem) | Recommends an **additional physical measurement** | [17] ASTRO 2025; [18] ESTRO 2026 |
| 9 | Adaptive radiation-field measurement (mobile detectors) | 2025 | Variance-based selection of next measurement location | Fewer measurements for field reconstruction | Different domain (radiation mapping) | Medium (same principle) | Rigid lattice translation; QA flag endpoint | [24] arXiv:2505.07088 |
| 10 | Bayesian optimisation for γ-localisation | 2025 | GP + acquisition function | Up to large reduction in measurements (reported) | Source localisation, not dose QA | Low–Medium | QA-specific risk model | [25] EPJ Web Conf ANIMMA 2025 |
| 11 | Sensor placement in GPs / active learning | 2008–2009 | Mutual-information / uncertainty sampling | Theory of informative placements | Generic | Medium (theory) | Applied to a constrained, rigid detector lattice | [21], [27] |
| 12 | Deep-learning error detection with a low-resolution detector array | 2024 | Multi-channel hybrid network on dose-difference/gamma maps from a low-resolution 2-D array | Detects MLC errors despite low resolution | Classifies plans with errors; does not choose where to measure | Medium (same low-resolution problem) | Output is a physical measurement position | [29] PMC11163496 |
| 13 | Neural super-resolution framework (university licensing listing) | 2025 | Prior-informed neural reconstruction from sparse measurements | Technology offered for licensing; IP protection likely pursued | Scope not analysed | Medium–High (same problem, different remedy) | Physical supplementary measurement rather than inference; **no freedom-to-operate assessment made** | [30] Stanford docket S25-538 |
| 14 | Patents (dose perturbation; portal dosimetry; personalised dosimetry detector placement) | various | — | Surfaced by one search-engine query; not analysed | **Patent search was minimal** | Unknown | **No freedom-to-operate or patentability claim** | USPTO 7945022, 9987504, 12377289 (titles only) |

## Explicit novelty investigation

*Question:* has an AI-guided supplementary detector-array position for discovering potentially missed local dose
deviations already been proposed?

*Answer from the available search (re-run in the final correction pass):* we found close prior art for (a) fixed shifted/merged measurements and (b)
AI reconstruction of dose from sparse arrays, but no publication proposing a **learned, per-measurement choice of a
whole-array translation**. Because full-text databases and patent databases were not accessible, **this does not
establish novelty**. We therefore present DoseBlind AI as a reproducible research prototype investigating whether
adaptive translation selection could add value over the established fixed half-spacing shift — and we report
honestly where it does and does not.

**What the evidence supports.** The search supports one narrow statement: *within the searched sources we did not
find* a learned, per-measurement choice of a whole-array translation. It does **not** support "first", "novel" or
"unique" claims. Three things limit it:
* the search was a single session with no full-text, Scopus/Web of Science or patent-database access;
* close prior art exists for fixed shift-and-merge measurements and for neural reconstruction, including a university
  licensing listing [30];
* our own results show that the adaptive choice did not significantly outperform the fixed half-spacing shift
  (see `Validation_Report.md`).

The defensible contribution is therefore the **open, reproducible evaluation framework and its honest negative or
neutral result**, not a new device or a proven method.
