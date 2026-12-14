## Inspiration
Patient-specific radiotherapy QA often uses a 2-D detector array: small detectors 5–10 mm apart, each averaging dose over its area. Multileaf-collimator (MLC) leaves are about 5 mm wide. So a 1 mm error on one leaf can fall between detector rows and still pass. Published error-injection studies report how sensitive a *device* is, on average over many plans. A physicist checking *this* plan today does not get an answer to a simpler question: **which plausible delivery errors could this measurement not have seen?**

(Our first two versions asked whether AI could choose where to place an extra measurement. In a pre-registered test it was not better than the standard half-spacing shift. That result is archived in the repository and shaped this redesign.)

## What it does
DoseBlind is a simulation-based research prototype, not a medical device. Before delivery, using only the plan and a description of the detector array, it produces a **Blind-Spot Certificate**:

1. **Error library.** Every leaf row × bank and both jaws, displaced by ±0.5, 1, 2 and 3 mm, modelled as first-order edge shifts of the planned dose.
2. **Forward detector model.** Each error's dose change is area-averaged over each detector, and a noise model and the pass/fail tolerance turn it into a probability that the measurement flags it.
3. **Certificate.** For every location it reports the probability of detection and the **minimum detectable error (MDE95)**. A blind spot is a location where a 1 mm error would not be detected with 95% probability.
4. **Allocation.** It recommends **0, 1 or 2** supplementary shifted measurements: the smallest number whose predicted detection over the library reaches a threshold (standard T = 0.80, high assurance T = 0.92).

In the Streamlit app you compute the certificate and see the blind spots on the dose map. You then compare policies, inject a real physical error into the weakest leaf row, and check whether each policy catches it.

It uses **no machine learning**: the certificate is a deterministic physics calculation, which is why it is fast (median 175 ms) and explainable. We tested AI in V2 and it did not add value here, so we did not force it in.

## How we built it
- **Python, NumPy, SciPy** for the plan generator, physical MLC/jaw error model, exact detector area averaging, noise model and certificate.
- **Fair, pre-registered evaluation.**
  - Thresholds were chosen on 300 development plans and then frozen.
  - The protocol, endpoints and SHA-256 hashes of the code were **committed to git before the confirmatory data were generated** (see the git history).
  - Confirmatory set: **1000 fresh synthetic plans** with 843 relevant errors and 152 error-free controls, tested once.
  - Strong baselines: the conventional half-spacing shift, always two shifts, a pitch-based rule, a geometric heuristic, the V2 ML model, and an oracle upper bound.
  - Robustness: two extra sets of 300 plans with error shapes the certificate does **not** model (Gaussian blobs, stripes).
- **Statistics:** exact McNemar (one error per plan), scenario sign-flip tests, bootstrap 95% CIs, and calibration (ECE, AUC, Brier).
- **Streamlit + Plotly** app, **pytest** (58 automated tests, including a headless app walkthrough and checks that ground truth never reaches the certificate), Matplotlib figures.

## Results (synthetic data, pre-registered confirmatory set)
| Policy | Extra measurements / plan | Sensitivity [95% CI] | Missed |
|---|---|---|---|
| Single measurement | 0.00 | 0.900 [0.880, 0.921] | 84 |
| + half-spacing shift (conventional) | 1.00 | 0.970 [0.958, 0.981] | 25 |
| + certificate-chosen single shift | 1.00 | 0.976 [0.966, 0.986] | 20 |
| + V2 ML-guided shift (archived) | 1.00 | 0.975 [0.964, 0.985] | 21 |
| + two one-third shifts (always) | 2.00 | 0.981 [0.972, 0.989] | 16 |
| Pitch rule (dev-tuned) | 1.05 | 0.975 [0.964, 0.986] | 21 |
| **Certificate allocation T=0.80** | 0.98 | 0.976 [0.966, 0.986] | 20 |
| **Certificate allocation T=0.92** | 1.45 | 0.982 [0.973, 0.991] | 15 |
| Oracle (not deployable) | 1.00 | 0.993 [0.987, 0.998] | 6 |

- **Met:** the certificate's predictions, made before measuring, were calibrated. ECE was 0.0056 and AUC 0.998; Brier was 0.0113, versus 0.0153 for a naive noise-free geometry check.
- **Met:** high-assurance allocation (T = 0.92) matched "always two extra measurements" (+0.001) using **27% fewer** extra measurements (1.45 vs 2.00 per plan).
- **Not met (primary endpoint):** standard allocation (T = 0.80) vs the conventional half shift was +0.006 [-0.002, +0.014], p = 0.27. It was **not better**.
- **Not met:** no significant gain over a simple pitch rule (+0.001, p = 1.00). A post-hoc pitch rule achieved most of the saving.
- **Negative robustness result:** for stripe errors outside the library, allocation lost sensitivity against the half shift (-0.039 [-0.072, -0.004]). The certificate optimises for the hypotheses it models.

## How it differs from the closest work
Based on a reasonable public search (PubMed, DOIs, search-engine results for patents, GitHub and Devpost). This was **not** an exhaustive or legal search, and we make no originality claim.
- *Error-injection sensitivity studies* report detectability per device and on average. DoseBlind reports it **per plan, per leaf row and bank, before delivery**.
- *Merged half-pitch measurements* always add one shift. DoseBlind decides whether 0, 1 or 2 are needed and says what remains blind.
- *ML "virtual QA"* predicts whether a plan will pass. DoseBlind predicts what the measurement **cannot see**.

The individual components are established. Our contribution is the plan-specific certificate output, the allocation rule built on it, and their independent pre-registered evaluation, including where they fail.

## Challenges we ran into
- Our V2 AI idea failed its pre-registered test. We kept that result and redesigned around the question it exposed.
- Our first certificate-chosen single shift was no better than the half shift on development data. We rejected it at the feasibility gate instead of tuning it.
- We had to make the error model physical (leaf and jaw edge shifts) rather than generic hot and cold spots.

## Accomplishments that we're proud of
- A useful output (an explicit, plan-specific blind-spot map) that was validated for calibration on fresh data.
- A fully reproducible, pre-registered workflow where the negative results are reported as prominently as the positive ones.

## What we learned
- A simple conventional method (the half shift) is hard to beat, and good baselines matter more than clever models.
- Knowing *what you cannot see* is useful information even when it does not raise sensitivity.
- Methods tuned to a hypothesis library can do worse outside it.

## What's next for DoseBlind
- Error libraries from real machine log files and failure statistics (FMEA).
- Real plan geometries and measured array data, then a phantom study.
- Arcs and 3-D arrays.
- A safety floor: never fewer measurements than the department's standard.

## Disclosure
Synthetic data only; no patient data. This is not a clinically validated or approved medical device and it does not control equipment. A blind-spot-free certificate does not mean the delivery is error-free. The project was developed with AI assistance (Claude); third-party licences are in `THIRD_PARTY_LICENSES.md`.
