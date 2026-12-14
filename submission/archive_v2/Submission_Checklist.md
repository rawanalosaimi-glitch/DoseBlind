# Submission Checklist: DoseBlind AI (STEM for Tomorrow 2026, Devpost)

## Prepared and verified in this package
- [x] DoseBlind-AI is an independent git repository (branch `main`), separate from ALARAD; it ships as a git bundle and as a cloned working copy
- [x] Working app (`streamlit run app/streamlit_app.py`), tested headless (AppTest), in Chromium (real screenshots) and through a Streamlit-Cloud-style deployment simulation (fresh clone, Python 3.13 venv, `requirements.txt`, all pages and buttons)
- [x] Trained model `models/risk_model.joblib` plus reproducible training code `experiments/train_model.py`
- [x] Pre-registered confirmatory evaluation: `docs/Confirmatory_Protocol.md` was committed before the confirmatory data were generated (see `GIT_HISTORY.txt`)
- [x] Cluster-aware statistics: scenario-level sign-flip test, clustered McNemar test and Holm adjustment; the naive McNemar test is kept for reference only
- [x] All results preserved, including negative ones: archive_v1 (failed first experiment), archive_v2_devtest_original and the confirmatory results
- [x] 45 automated tests passed; clean virtual-environment install verified
- [x] Technical report PDF (14 pages): `submission/DoseBlind_AI_Technical_Report.pdf`
- [x] Pitch deck, editable PPTX and PDF (10 slides)
- [x] Short demo video MP4 (1920×1080, about 82 s, synthetic English narration with burned-in captions), plus SRT subtitles, script and storyboard
- [x] Original 148 s video retained, unchanged, in `submission/original_video_v2/` (superseded)
- [x] Logo (SVG/PNG, transparent background), 3:2 thumbnail at 1500×1000, and 12 gallery images, each under 5 MB
- [x] Devpost texts: elevator pitch, project story and built-with list
- [x] Arabic explanation and 27 bilingual judges' Q&A
- [x] Streamlit Community Cloud deployment guide: `DEPLOYMENT.md`
- [x] Devpost submission ZIP (under 35 MB) and complete project ZIP

## Actions only you can do
- [ ] Listen to the whole synthetic narration of `DoseBlind_AI_Demo_Short.mp4`; it has not been reviewed by a human
- [ ] Re-read the live rules: https://stem-for-tomorrow.devpost.com/rules (the page could not be opened from the build environment)
- [ ] Confirm eligibility and the deadline (December 18, 2026, 11:59 PM PST, according to a search snippet)
- [ ] Upload the short video to YouTube or Vimeo (Public or Unlisted) and paste the link
- [ ] Create an independent GitHub repository named `DoseBlind-AI` and push `main` to it (commands in START_HERE.pdf, section 5)
- [ ] (Optional) Deploy on Streamlit Community Cloud using `DEPLOYMENT.md` and paste the app URL
- [ ] Fill in the Devpost fields as described in START_HERE.pdf, add team members, and submit
- [ ] Practise the demo and the judges' Q&A
