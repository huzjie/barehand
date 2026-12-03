#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo "== barehand doctor =="
python -m barehand doctor
echo
echo "== byte-compile =="
python -m compileall -q barehand
echo "ok"
