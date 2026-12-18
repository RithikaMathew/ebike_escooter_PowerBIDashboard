#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ -z "${PYTHON:-}" ]; then
  PYTHON=python3
  if [ -x venv/bin/python ]; then
    PYTHON=venv/bin/python
  elif [ -x .venv/bin/python ]; then
    PYTHON=.venv/bin/python
  fi
fi
exec "$PYTHON" -m streamlit run app.py --server.headless=true --server.enableWebsocketCompression=true \
  --server.address=127.0.0.1 --server.port=8501 --browser.gatherUsageStats=false
