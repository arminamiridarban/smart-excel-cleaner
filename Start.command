#!/bin/bash
set -e
cd "$(dirname "$0")"
if [ -x ../.venv/bin/python ] && ../.venv/bin/python -c 'import flask,pandas,openpyxl' 2>/dev/null; then
  py=../.venv/bin/python
else
  py=.venv/bin/python
  if [ ! -x "$py" ]; then python3 -m venv .venv; fi
  "$py" -c 'import flask,pandas,openpyxl' 2>/dev/null || "$py" -m pip install -r requirements.txt
fi
"$py" launch.py
