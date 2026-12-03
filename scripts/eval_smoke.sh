#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python -m barehand eval --variants minimal --tasks triage,patch --seeds 1 --suite smoke | head -20
