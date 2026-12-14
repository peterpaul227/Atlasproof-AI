#!/bin/bash
cd "$(dirname "$0")" || exit 1
if ! command -v python3 >/dev/null; then echo 'Python 3.10+ is required (python.org).'; read -r; exit 1; fi
(sleep 1; open http://127.0.0.1:8765) &
exec python3 app.py
