# Deploying DoseBlind on Streamlit Community Cloud

The app is self-contained. The V3 Blind-Spot Certificate is computed live from physics (no model file). The archived V2
model (`models/risk_model.joblib`, 5 MB, used only by the V2 archive pages) and all experiment results (`results/`) are
part of the repository. No secrets, API keys, databases or external services are needed, and
nothing is written to disk at runtime: the export ZIP is built in memory.

## Steps (about 5 minutes; needs your own GitHub and Streamlit accounts)
1. **Create a GitHub repository** named `DoseBlind-AI` under your account. Private is fine.
2. **Push this folder as the repository root.** It is already a git repository with branch `main`:
   ```bash
   cd DoseBlind-AI
   git remote add origin https://github.com/<your-user>/DoseBlind-AI.git
   git push -u origin main
   ```
   Alternatively, run `git clone DoseBlind-AI.bundle DoseBlind-AI` from the delivered bundle file first.
3. Open https://share.streamlit.io and sign in with GitHub. If the repository is private, allow Streamlit to access
   it.
4. Click **Create app**, choose **Deploy a public app from GitHub**, and fill in:
   * Repository: `<your-user>/DoseBlind-AI`
   * Branch: `main`
   * Main file path: `app/streamlit_app.py`
   * App URL: any free subdomain you like
5. Under **Advanced settings**, set **Python version 3.13**. Leave *Secrets* empty.
6. Click **Deploy**. The first build installs `requirements.txt` and takes a few minutes.

**Note on visibility.** On Streamlit Community Cloud, apps are reachable by anyone with the link unless you restrict
viewers in the app settings. Decide whether you want that before deploying.

## What Streamlit Cloud uses from this repository
| File | Purpose |
|---|---|
| `requirements.txt` | Pinned Python dependencies (the same versions used for the reported results) |
| `.streamlit/config.toml` | Dark theme, headless server, viewer toolbar |
| `app/streamlit_app.py` | Entry point; adds the repository root to `sys.path`, so the `simulation/`, `observability/` and `ai/` packages import from any working directory |
| `models/risk_model.joblib` | Archived V2 model (V2 pages only); needs scikit-learn 1.10.0, as pinned |
| `results/` | Validation numbers and figures (V3 in `results/v3/`) shown on the validation pages |
| `media/`, `docs/app_*.md` | Logo, infographics and page text |

## Verified in this build environment (2026-12-14, V3)
The deployment path was simulated as follows:
1. Fresh `git clone` of this repository into an empty directory.
2. New Python 3.13 virtual environment, then `pip install -r requirements.txt`.
3. `streamlit run app/streamlit_app.py` started from the clone root.
4. `scripts/deploy_smoke_test.py` opened all 8 pages in headless Chromium and ran the Blind-Spot Certificate workflow
   (Compute certificate → Deliver, measure and compare).
   It checked that no Streamlit exception box appeared, and the health endpoint returned `ok`.

The result is recorded in `docs/Software_Test_Report.md`. An actual deployment to Streamlit Community Cloud was **not**
performed, because it needs your account and would make the app reachable on the internet.

## Alternatives
* **Docker** (any host, including Hugging Face Spaces with the Docker SDK):
  `docker build -t doseblind . && docker run -p 8501:8501 doseblind`
* **Local:** `./run_app.sh` (macOS/Linux) or `run_app.bat` (Windows).
