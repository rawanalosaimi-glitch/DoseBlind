#!/usr/bin/env bash
# DoseBlind AI one-click launcher (macOS/Linux). Requires Python 3.10+ (tested 3.13).
set -e
cd "$(dirname "$0")"
if [ ! -d .venv ]; then
  python3 -m venv .venv
  . .venv/bin/activate
  pip install --upgrade pip
  pip install -r requirements.txt
else
  . .venv/bin/activate
fi
streamlit run app/streamlit_app.py --server.headless false
