#!/usr/bin/env bash
set -euo pipefail

mkdir -p /work/.barehand
if [ ! -w /work ]; then
  echo "workspace /work is not writable" >&2
  exit 1
fi
exec "$@"
