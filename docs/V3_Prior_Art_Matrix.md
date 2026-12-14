# V3 Literature Review and Prior-Art Comparison Matrix

*Search date: 2026-12-14. **Reachable:** PubMed (web interface; later rate-limited by a reCAPTCHA, which we did not attempt
to bypass), doi.org (DOI resolution) and a general web search engine (results include PMC, USPTO full-text PDF links,
Google Patents pages, Devpost and GitHub).*

*Not reachable from the build environment (blocked by the network policy):*
- Google Patents (direct), WIPO PATENTSCOPE, Espacenet, USPTO search interfaces, the Saudi Authority for Intellectual Property;
- Google Scholar;
- Wiley/AAPM journal pages;
- university tech-transfer portals;
- the official Devpost rules page.

Patent statements below come from search-engine summaries of publicly listed patents: **claims were not read in full.** This is
a reasonable-effort duplicate check for a hackathon. It is not a patentability or freedom-to-operate opinion, and we make
**no** worldwide-originality claim.

## 1. Verified sources (V3-specific; V1/V2 references remain in `Literature_Review.md`)
Tags:
- **[DOI✓]** the DOI resolved via doi.org on 2026-12-14;
- **[PMID✓]** the record was retrieved from PubMed;
- **[Search]** seen only in search-engine results.

| # | Source | What it shows | Tag |
|---|---|---|---|
| V1 | Nelms BE, Zhen H, Tomé WA. Per-beam, planar IMRT QA passing rates do not predict clinically relevant patient dose errors. *Med Phys* 2011;38(2):1037–1044. doi:10.1118/1.3544657 | Passing rates are weakly correlated with clinically relevant errors; false negatives exist | DOI✓ |
| V2 | On the sensitivity of patient-specific IMRT QA to MLC positioning errors. *J Appl Clin Med Phys* 2009;10(1):120–128. doi:10.1120/jacmp.v10i1.2915 (PMID 19223841) | Array QA insensitive to MLC errors up to ~2 mm at 3%/3 mm | DOI✓ PMID✓ |
| V3 | Sensitivity of array detector measurements in determining shifts of MLC leaf positions. *JACMP* 2017;18(5):80–88. doi:10.1002/acm2.12148 (PMID 28799273) | MatriXX detects shifts above ~2 mm; detection depends on leaf position relative to the detectors | DOI✓ PMID✓ |
| V4 | A study on the effect of detector resolution on gamma index passing rate for VMAT and IMRT QA. *JACMP* 2018;19(2):230–248. doi:10.1002/acm2.12285 (PMID 29460465) | Resolution/undersampling affects passing rates; small systematic MLC errors can go undetected (ROC AUC < 0.75 for 0.75 mm) | DOI✓ PMID✓ |
| V5 | Comparisons of VMAT QA systems: sensitivity analysis to machine errors. *Radiat Oncol* 2016;11:146. doi:10.1186/s13014-016-0725-4 (PMID 27821135) | Device-level error-injection sensitivity | DOI✓ PMID✓ |
| V6 | Evaluation of the ability of three commercially available dosimeters to detect systematic delivery errors in step-and-shoot IMRT plans. *Rep Pract Oncol Radiother* 2021;26(5):793–803 (PMID 34760314) | None of the devices reliably detected 1 mm MLC errors at 3%/3 mm | PMID✓ |
| V7 | Assessing the sensitivity and suitability of a range of detectors for SIMT PSQA. *JACMP* 2024;25(5):e14343. doi:10.1002/acm2.14343 (PMID 38569013) | Detector-specific sensitivity for single-isocentre multi-target plans | DOI✓ PMID✓ |
| V8 | Error detection using a multi-channel hybrid network with a low-resolution detector in PSQA. *JACMP* 2024;25(6):e14327. doi:10.1002/acm2.14327 (PMID 38488663) | Deep learning classifies MLC errors from low-resolution array data | DOI✓ PMID✓ |
| V9 | Systematic evaluation of spatial resolution and gamma criteria for QA with detector arrays in SRS (PMC10860444) | Higher resolution does not always increase error detectability | Search |
| V10 | Dependency of planned dose perturbation (PDP) on the spatial resolution of MapCHECK 2 detectors (PMC5711226) | Two measurements with a half-pitch couch shift merged to double density (the conventional "half shift") | Search |
| V11 | Selection of the most sensitive configuration of strip array detectors for x-ray beam monitoring utilising SVD. *Med Biol Eng Comput* 2022. doi:10.1007/s11517-022-02719-5 | Detector-configuration sensitivity analysed as an inverse problem (beam monitors, not PSQA) | DOI✓ |
| V12 | IMRT QA using machine learning: a multi-institutional validation (PMC5874948; PMID 28815994) | Predicts gamma passing rates from plan complexity ("virtual QA") | Search |
| V13 | PTCOG Treatment Efficiency Subcommittee risk assessment report on patient-specific QA (arXiv 2607.04446) | Risk-based view of PSQA (proton therapy) | Search |
| V14 | AAPM TG-100 (risk-based QM using FMEA; PMC4985013) | Allocate QM effort by failure-mode risk | Search |
| V15 | ESTRO 2022 abstract "Improving QA: increasing resolution of detector arrays … using a simple add-on" | Array shifting / add-on to increase resolution | Search |
| V16 | Iterative reconstruction of MLC leaf positions from MatriXX array data (PMC2771712, via search) | Inverse estimation of leaf positions from array response | Search |
| V17 | GitHub shijun18/MLC_CLS (via search) | Open-source deep-learning MLC error classifier for low-resolution arrays | Search |
| V18 | Devpost "DoseNet" (devpost.com/software/dosenet) | Hackathon project: deep-learning dose prediction and plan scorecard (not QA observability) | Search |

## 2. Relevant patents seen (titles from public listings; claims NOT read in full)
| Patent | Title (as listed) | Relation to DoseBlind V3 |
|---|---|---|
| US 7,945,022 | Radiation therapy plan dose perturbation system and method | Uses measured array differences to perturb the plan dose (post-measurement). DoseBlind computes pre-measurement detectability of hypothesised errors |
| US 8,218,725 | Method and device for online IMRT verification | Compares measured vs predicted detector responses over time; error monitoring, not a detectability certificate |
| US 12,303,716 | Methods for radiation delivery quality assurance | Simulated detector images for comparison with delivered data |
| US 6,891,178 | Method for checking positional accuracy of the leaves of a multileaf collimator | Machine QA of leaf positions |
| US 8,927,921 | Systems and methods for composite dose quality assurance with three dimensional arrays | 3-D array composite QA |

No listed patent seen in our searches describes computing a plan-specific minimum-detectable-error map for a planned array
measurement or allocating supplementary shifted measurements from it. **The search was limited and this is not legal advice.**

## 3. Comparison with the closest existing solutions
| Closest work | What it does | Same as DoseBlind V3? | What is different in our implementation |
|---|---|---|---|
| Error-injection sensitivity studies (V2–V7, V9) | Inject MLC/jaw errors into many plans, measure or simulate, report detectability (often ROC) **per device / criterion, averaged over plans** | Same physics question (can the device see error X?) | We compute it **per plan, per leaf row and bank, before delivery**, from the plan alone, as a certificate with MDE95 values. We validate the prediction against simulated outcomes |
| Merged half-pitch measurements (V10, V15) | Always add a half-pitch shift to double density | That is our conventional baseline | We decide **whether** (0/1/2) extra shifts are needed for each plan, and report what remains blind |
| Virtual QA / ML passing-rate prediction (V12, V8, V17) | Predict pass/fail or error class from plan features or measured data | No | We predict **what the measurement cannot see** (observability), not whether the plan will pass. No ML |
| Risk-based QM (V13, V14) | Allocate QA effort by FMEA-style risk across processes | Shares the allocation idea | Our allocation is at the level of one measurement's geometry, driven by computed detectability rather than expert scoring |
| Leaf-position reconstruction from arrays (V16) | Infer leaf positions from measured response | No | We do not reconstruct. We bound what can be detected |
| PDP / 3DVH-type patents (US 7,945,022) | Post-measurement dose perturbation | No | Pre-measurement, hypothesis-based detectability |

**What we can defensibly say:** "In the sources we could access, we did not find the same mechanism: a plan-specific,
pre-delivery minimum-detectable-error certificate for an array measurement, validated for calibration, and used to allocate
supplementary shifted measurements." The components are established and not new on their own: error injection, area-averaged
detector models, Gaussian noise models, half-pitch shifting and risk-based allocation. **Combining known components does not
automatically create novelty.** Our distinguishing contribution is the plan-specific certificate output, the allocation rule
built on it, and their independent pre-registered evaluation, including where it fails.

## 4. Trademark note
A web search for "DoseBlind" and "DoseBlind AI" (2026-12-14) found no product or trademark with that name. Similar "Dose…"
marks exist (e.g. DOSEID, DOSEDOCTOR). The USPTO trademark search and SAIP were not reachable. Check before any commercial use.
