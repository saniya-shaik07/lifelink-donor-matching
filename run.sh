#!/bin/sh
cd "$(dirname "$0")" || exit 1
[ -x .venv/bin/python ] || python3 -m venv .venv || exit 1
.venv/bin/python -m pip install -r requirements.txt || exit 1
echo "Open http://127.0.0.1:5000 once the server starts."
exec .venv/bin/python app.py
