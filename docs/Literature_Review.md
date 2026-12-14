# Literature Review — DoseBlind AI

**Scope.** Spatial-resolution limits of 2-D detector arrays in radiotherapy QA, shifted/merged array measurements,
machine learning in patient-specific QA, dose super-resolution from sparse arrays, and adaptive / uncertainty-guided
measurement selection.

**Method and its limits (read first).** This review was produced in one automated session on 2026-12-14 with:
(i) a general web search engine, (ii) direct resolution of DOIs through `https://doi.org` (an HTTP 302 redirect to the
publisher confirms that the DOI exists), and (iii) no access to full-text journal databases, Google Scholar or Google
Patents (blocked in the execution environment; PubMed returned a CAPTCHA). Consequently:

* Each reference below is tagged **[DOI✓]** (DOI resolved to the publisher on 2026-12-14),
  **[URL✓]** (title and URL returned by a search engine on 2026-12-14; authors not checked) or **[Known]**
  (a widely cited methods reference whose bibliographic details were not re-checked online).
* Full texts were **not** read. Statements about a paper's content are limited to what its title/abstract snippet
  supports. Readers should verify details before citing them in a formal publication.
* The patent search was minimal (one search-engine query). **No claim of novelty, patentability or freedom to operate is made.**

---

## 1. Detector arrays and spatial sampling

Planar/2-D arrays (diode arrays and ion-chamber arrays) are standard tools for measurement-based patient-specific QA.
Their detectors are placed on a lattice with a centre-to-centre spacing of several millimetres and each detector
averages dose over a finite sensitive area/volume. Early characterisations of a 2-D diode array [6] and of 2-D
ionisation-chamber arrays [5] describe this design and its use for IMRT verification. Because the dose is only known at
the detector positions, features smaller than the spacing can be under-sampled, and finite detector size causes
volume (area) averaging in steep gradients.

Several studies examine the consequence of this sparse sampling:

* Merging a regular measurement with a second measurement in which the array is **translated by half a spacing**
  doubles the sampling density. This has been described for the PTW seven29/OCTAVIUS ion-chamber array (a second
  acquisition shifted by 5 mm, increasing measurement points from 729 to 1458) [12], for the IBA I'mRT MatriXX
  (improving spatial resolution and large-area acquisition) [13], and for MapCHECK 2, where doubling detector
  density changed planned-dose-perturbation results, and doubling was recommended for small targets [11].
* The effect of detector resolution on gamma-index passing rates for VMAT/IMRT [15] and for stereotactic
  radiosurgery [16], and the sensitivity of array measurements to MLC leaf-position shifts [14], have been studied.

## 2. Limits of measurement-based QA metrics

AAPM TG-218 [1] gives recommendations on tolerance and action limits and on methodology for IMRT measurement-based
verification; the gamma index [2] combines dose-difference and distance-to-agreement criteria. Planar/per-beam passing
rates were shown to have limited ability to predict clinically relevant patient dose errors [3], and single-field
planar dosimetry can be insensitive to some IMRT inaccuracies [4]. TG-119 [7] and TG-120 [10] provide commissioning
and dosimetry-tool context. These works motivate caution: a passing QA measurement does not prove the absence of
errors, which is the gap DoseBlind AI explores in a narrow, simulated form.

## 3. Machine learning in patient-specific QA

Machine learning has been applied mainly to **predict QA outcomes** (e.g. gamma passing rates) from plan
characteristics ("virtual QA") [8], including comparisons of deep networks with expert-designed features [9]. These
approaches replace or triage measurements; they do not choose *where* to measure.

## 4. Dose super-resolution / reconstruction from sparse arrays

Recent conference work reconstructs high-resolution dose from sparse array data with neural networks: an ASTRO 2025
abstract on neural super-resolution of QA measurements from sparse dosimeter arrays [17] and an ESTRO 2026 abstract
using an implicit neural representation pretrained on planned doses and fine-tuned on sparse ArcCHECK data [18].
These **reconstruct missing values**; they do not recommend an additional physical measurement. A reconstruction
cannot observe a localised delivery error that is absent from both the plan prior and the sparse readings.

## 5. Adaptive / uncertainty-guided measurement selection (outside radiotherapy QA)

Choosing where to measure next is a classical problem: near-optimal sensor placement under Gaussian-process models
[21], active learning [27], and in radiation detection, variance-based adaptive selection of measurement locations
for radiation-field reconstruction with mobile detectors [24] and Bayesian optimisation for gamma-source localisation
[25]. Uncertainty-guided top-K measurement selection has also been proposed for radio-map reconstruction [26].

## 6. Synthesis — where DoseBlind AI sits

| Theme | Established | Gap addressed (in simulation only) |
|---|---|---|
| Shifted/merged array measurements | Yes — fixed half-spacing shifts [11–13] | Choosing the shift **adaptively per measurement** |
| ML for PSQA | Yes — predicts pass/fail or gamma [8,9] | Predicts **where an undetected deviation may remain** |
| Sparse-array super-resolution | Emerging (abstracts) [17,18] | Recommends a **physical** measurement instead of inferring values |
| Adaptive sensing | Yes, in other domains [21,24–27] | Transfer to **rigid whole-array translation** in planar QA |

Our search did **not** find a publication proposing a trained model that selects an adaptive whole-array translation
for a supplementary planar QA measurement. Given the search limitations above, this absence is weak evidence and
must not be read as a novelty claim. The contribution is therefore framed as a *transparent, reproducible simulation
study of an adaptive supplementary-measurement strategy*, benchmarked against the established fixed half-spacing shift.

---

## References

1. Miften M, et al. Tolerance limits and methodologies for IMRT measurement-based verification QA: Recommendations of AAPM Task Group No. 218. *Med Phys.* 2018;45(4):e53–e83. https://doi.org/10.1002/mp.12810 [DOI✓]
2. Low DA, Harms WB, Mutic S, Purdy JA. A technique for the quantitative evaluation of dose distributions. *Med Phys.* 1998;25(5):656–661. https://doi.org/10.1118/1.598248 [DOI✓]
3. Nelms BE, Zhen H, Tomé WA. Per-beam, planar IMRT QA passing rates do not predict clinically relevant patient dose errors. *Med Phys.* 2011;38(2):1037–1044. https://doi.org/10.1118/1.3544657 [DOI✓]
4. Kruse JJ. On the insensitivity of single field planar dosimetry to IMRT inaccuracies. *Med Phys.* 2010;37(6):2516–2524. https://doi.org/10.1118/1.3425781 [DOI✓]
5. Poppe B, et al. Two-dimensional ionization chamber arrays for IMRT plan verification. *Med Phys.* 2006;33(4):1005–1015. https://doi.org/10.1118/1.2179167 [DOI✓]
6. Jursinic PA, Nelms BE. A 2-D diode array and analysis software for verification of intensity modulated radiation therapy delivery. *Med Phys.* 2003;30(5):870–879. https://doi.org/10.1118/1.1567951 [DOI✓]
7. Ezzell GA, et al. IMRT commissioning: multiple institution planning and dosimetry comparisons, a report from AAPM Task Group 119. *Med Phys.* 2009;36(11):5359–5373. https://doi.org/10.1118/1.3238104 [DOI✓]
8. Valdes G, et al. A mathematical framework for virtual IMRT QA using machine learning. *Med Phys.* 2016;43(7):4323–4334. https://doi.org/10.1118/1.4953835 [DOI✓]
9. Interian Y, et al. Deep nets vs expert designed features in medical physics: an IMRT QA case study. *Med Phys.* 2018;45(6):2672–2680. https://doi.org/10.1002/mp.12890 [DOI✓]
10. Low DA, Moran JM, Dempsey JF, Dong L, Oldham M. Dosimetry tools and techniques for IMRT. *Med Phys.* 2011;38(3):1313–1338. https://doi.org/10.1118/1.3514120 [DOI✓]
11. Keeling VP, Ahmad S, Algan O, Jin H. Dependency of planned dose perturbation (PDP) on the spatial resolution of MapCHECK 2 detectors. *J Appl Clin Med Phys.* 2014;15(1):4457. https://doi.org/10.1120/jacmp.v15i1.4457 [DOI✓]
12. A critical evaluation of the PTW 2D-ARRAY seven29 and OCTAVIUS II phantom for IMRT and VMAT verification. *J Appl Clin Med Phys* (PMC5714639). https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5714639/ [URL✓]
13. Improvement of I'mRT MatriXX in terms of spatial resolution and large area acquisition for patient-specific intensity-modulated radiotherapy verification. (PMC2807681). https://www.ncbi.nlm.nih.gov/pmc/articles/PMC2807681/ [URL✓]
14. Sensitivity of array detector measurements in determining shifts of MLC leaf positions. (PMC5874934). https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5874934/ [URL✓]
15. A study on the effect of detector resolution on gamma index passing rate for VMAT and IMRT QA. (PMC5849818). https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5849818/ [URL✓]
16. Systematic evaluation of spatial resolution and gamma criteria for quality assurance with detector arrays in stereotactic radiosurgery. (PMC10860444). https://pmc.ncbi.nlm.nih.gov/articles/PMC10860444/ [URL✓]
17. Neural reconstruction for super-resolution radiotherapy QA from sparse dosimeter arrays. ASTRO 2025 Annual Meeting abstract. https://am25.astro.org/sessions/qp-28-21633/neural-reconstruction-for-super-resolution-radiotherapy-qa-from-sparse-dosimeter-arrays-107008 [URL✓]
18. ESTRO 2026 Abstract Book, Part II (implicit neural representation fine-tuned on sparse ArcCHECK data). https://online.flippingbook.com/view/700996046/867/ [URL✓]
19. Friedman JH. Greedy function approximation: a gradient boosting machine. *Ann Stat.* 2001;29(5):1189–1232. https://doi.org/10.1214/aos/1013203451 [DOI✓]
20. Pedregosa F, et al. Scikit-learn: machine learning in Python. *J Mach Learn Res.* 2011;12(85):2825–2830. https://jmlr.org/papers/v12/pedregosa11a.html [URL✓]
21. Krause A, Singh A, Guestrin C. Near-optimal sensor placements in Gaussian processes: theory, efficient algorithms and empirical studies. *J Mach Learn Res.* 2008;9:235–284. https://www.jmlr.org/papers/v9/krause08a.html [URL✓]
22. Zadrozny B, Elkan C. Transforming classifier scores into accurate multiclass probability estimates. *Proc. KDD* 2002. https://doi.org/10.1145/775047.775151 [DOI✓]
23. Breiman L. Random forests. *Mach Learn.* 2001;45:5–32. https://doi.org/10.1023/A:1010933404324 [DOI✓]
24. Variance-based adaptive selection of measurement locations for radiation-field reconstruction (arXiv:2505.07088). https://arxiv.org/pdf/2505.07088v1 [URL✓]
25. Bayesian optimisation for real-time γ-localisation measurements with robotic platforms. *EPJ Web Conf.* (ANIMMA 2025). https://www.epj-conferences.org/articles/epjconf/pdf/2025/23/epjconf_animma2025_07002.pdf [URL✓]
26. Sparse gain radio map reconstruction with geometry priors and uncertainty-guided measurement selection (arXiv:2604.05788). https://arxiv.org/pdf/2604.05788 [URL✓]
27. Settles B. Active learning literature survey. Computer Sciences Technical Report 1648, University of Wisconsin–Madison; 2009. https://research.cs.wisc.edu/techreports/2009/TR1648.pdf [URL✓]
28. Durkalski VL, Palesch YY, Lipsitz SR, Rust PF. Analysis of clustered matched-pair data. *Stat Med.* 2003;22(15):2417–2428. https://doi.org/10.1002/sim.1438 [DOI✓] (used for the clustered McNemar test)
29. Error detection using a multi-channel hybrid network with a low-resolution detector in patient-specific quality assurance. (PMC11163496). https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11163496/ [URL✓]
30. Prior-informed neural framework for super-resolution reconstruction from sparse measurements. Stanford University technology-licensing listing, docket S25-538. https://techfinder.stanford.edu/technology/prior-informed-neural-framework-super-resolution-reconstruction-sparse-measurements [URL✓] (indicates that IP protection is being pursued for neural reconstruction from sparse QA arrays; its scope was not analysed)

## Re-verification log (final correction pass, 2026-12-14)

* All 15 DOIs listed above were resolved again through `https://doi.org`. Each returned HTTP 302 to the publisher
  (Wiley/AAPM, Project Euclid, ACM, Springer). DOI resolution shows that the DOI exists. The titles, authors, years and
  pages were checked against search-engine records. The full texts were **not** read, and Crossref metadata could not
  be retrieved from this environment.
* References 20, 21 and 27, previously tagged [Known], were confirmed by search-engine results that point to the
  publishers' own pages (JMLR; UW–Madison). They are now tagged [URL✓].
* References 12–18, 24–26, 29 and 30 are tagged [URL✓]: the title and URL were returned by a search engine. PMC and
  arXiv pages could not be opened directly from this environment, so the author lists of these items were not
  checked.
* New references 28–30 were added in this pass. Reference 28 supports the statistical method. References 29 and 30
  were found in the re-run of the novelty search and were added to the prior-art matrix.
