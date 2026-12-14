@echo off
REM DoseBlind AI one-click launcher (Windows). Requires Python 3.10+ from python.org (tested 3.13).
cd /d "%~dp0"
if not exist .venv (
  py -3 -m venv .venv || python -m venv .venv
  call .venv\Scripts\activate.bat
  python -m pip install --upgrade pip
  pip install -r requirements.txt
) else (
  call .venv\Scripts\activate.bat
)
streamlit run app\streamlit_app.py --server.headless false
pause
