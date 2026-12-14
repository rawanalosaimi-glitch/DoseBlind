# Execution Log (single autonomous session, 2026-12-14)

| Step | Action / command | Outcome |
|---|---|---|
| 1 | Checked environment (Python 3.13, 4 CPU, ffmpeg, LibreOffice, Chromium) | OK |
| 2 | Hackathon page `stem-for-tomorrow.devpost.com` fetch | **Blocked** by the environment's network policy; requirements taken from search-engine snippets (see `Hackathon_Requirements.md`) |
| 3 | Literature search (web search engine) + DOI verification via `doi.org` | 14 DOIs resolved; PubMed returned a CAPTCHA; Google Scholar/Patents not reachable |
| 4 | Implemented `simulation/core.py`, `simulation/metrics.py` | Smoke test OK |
| 5 | Implemented `ai/features.py`, `ai/model.py`, `ai/selection.py`, `experiments/*` | OK |
| 6 | Quick training (60 scenarios) | OK |
| 7 | First full training run while also running an experiment job | CPU oversubscription (OpenMP threads + fork); experiment job hung and was killed. Fixed: `spawn` pool + `OMP_NUM_THREADS=1` |
| 8 | **v1 full run** (label: any out-of-tolerance point; noise 0.5–2 %) | Control false-alarm rate ≈ 0.40 even for one measurement; AI-guided sensitivity 0.885 < half-shift 0.899. Archived in `results/archive_v1/` |
| 9 | Diagnosis | (a) noise sd up to 2 % vs. 3 % threshold is not a meaningful QA regime → noise revised to 0.3–1 %; (b) label made the model point at deviations *already flagged*, which adds nothing → label redefined as "out-of-tolerance region of a deviation **missed** by the initial measurement" (the quantity the project is about); small geometric tie-breaker (β = 0.01) added. These are design corrections, not tuning on test numbers; the v1 run is reported |
| 10 | Quick check (60-scenario model, 200 test scenarios) | AI ≥ baselines; proceeded |
| 11 | `python -m experiments.train_model` (v2) | 229 s; selected `hgb_large` (val AP 0.148 vs 0.116; logistic baseline 0.005) |
| 12 | `python -m experiments.run_experiments` (600 test + 200 stress) | 61 s; results in `results/` |
| 13 | `python -m experiments.make_figures`, `python -m experiments.posthoc` | figures + exploratory subgroup |
| 14 | `pytest` | 1st run: app smoke test failed (test navigated away before pressing Reset) → test fixed; deprecated `use_container_width` replaced. Final: **43 passed** |
| 15 | Clean virtual-env install from `requirements.txt` + full test suite | see `docs/Software_Test_Report.md` |
| 16 | Brand assets (`scripts/build_brand.py`, Chromium rendering), Arabic fonts installed (Noto Naskh Arabic, Cairo) | OK |
| 17 | Real app screenshots (`scripts/capture_app.py`, Playwright driving the live Streamlit server) | 14 screenshots. Playwright video recording failed (ffmpeg build mismatch) → demo video composed from real screenshots with ffmpeg |
| 18 | UI fixes after visual review: two-row button layout (labels were truncated), legend overlap, ground-truth colour range, risk-map title wording | re-captured |
| 19 | Report, deck, video, Devpost texts, Arabic docs, START_HERE.pdf, packaging | see `FINAL_SUBMISSION_READY/` |


## Final correction pass (same day, after user review)
| Step | Action | Outcome |
|---|---|---|
| 20 | DoseBlind AI separated from the ALARAD repository: the unpushed local commit was undone there (ALARAD restored to its remote state), and DoseBlind AI became its own git repository `DoseBlind-AI` | ALARAD unchanged |
| 21 | Independence review | Development-test set judged **not independent**: it was used in v1 and in the quick check (step 10) |
| 22 | Statistics review | Per-deviation McNemar ignores clustering → added the scenario-level sign-flip test, the clustered McNemar test (Durkalski 2003) and Holm adjustment; added the pre-specified `ai_gated` policy and the status analysis |
| 23 | 6 + 3-scenario code smoke test ran by mistake on the first choice of confirmatory seeds (4e6/5e6) | Output discarded without inspection; confirmatory seeds moved to 6e6/7e6 |
| 24 | Protocol `docs/Confirmatory_Protocol.md` committed (git) **before** generating confirmatory data | commit `12ba6e1` |
| 25 | `python -m experiments.run_experiments` (all 4 sets, executed once) | 210 s; development-test sensitivities reproduced exactly; confirmatory: AI 0.906 vs half-shift 0.907 (Δ −0.001, p = 1.0); AI vs random not replicated (p = 0.28) |
| 26 | References re-verified (doi.org; search engine); prior-art search re-run | 15/15 DOIs resolve; 3 [Known] items confirmed; 3 references added |
| 27 | All documents, app, figures, report, deck, gallery, Devpost texts and Arabic documents regenerated; short narrated video added (Piper TTS); Streamlit Cloud deployment prepared | see `FINAL_SUBMISSION_READY/` |

AI-assisted development: all code and documents in this repository were produced in this session by an AI coding
assistant (Claude) acting on the user's instructions, and verified through the automated tests and checks listed here.

## V3 redesign (2026-12-14)
28. Literature, patent and product search (PubMed, doi.org, web search). Patent databases, Google Scholar, AAPM/Wiley and
    Devpost rules were not reachable (blocked by the network policy). PubMed was later rate-limited by a reCAPTCHA, which we
    did not attempt to bypass. Recorded in `docs/V3_Prior_Art_Matrix.md`.
29. Implemented the physical error model (`simulation/physical.py`), the mixed-sign attribution in `metrics.py`, and the
    certificate (`observability/certificate.py`).
30. Feasibility on v3_dev seeds (`results/v3/dev_feasibility`, produced by an earlier version of the runner that included a
    weak "half + x" two-shift pattern and a greedy adaptive policy):
    - one certificate shift ≈ half shift (rejected);
    - certificate calibration excellent (kept).
31. Checked the strongest fixed two-shift patterns on dev: the "thirds" pattern beat greedy certificate shifts, so
    shift-optimisation was rejected and thirds became the baseline. Tested certificate-guided 0/1/2 allocation and the 27
    pitch rules; selected T = 0.80 / 0.92 and the dev-best pitch rule.
32. Final dev run with the frozen runner (`results/v3/dev`). Added 12 V3 tests.
33. Committed `docs/V3_Confirmatory_Protocol.md` and `configs/v3_protocol.json` with SHA-256 hashes, **before** generating
    any confirmatory scenario.
34. Ran the confirmatory protocol once (1000 physical + 300 Gaussian + 300 stripe plans; about 4 min).
    - Primary not met.
    - S1 and S3 met; S2 not met.
    - Stripe robustness significantly worse.
    - No code, threshold or model change after viewing.
35. Post hoc (labelled): the spacing-rule analysis; figures; app, docs and submission materials rebuilt for V3.
