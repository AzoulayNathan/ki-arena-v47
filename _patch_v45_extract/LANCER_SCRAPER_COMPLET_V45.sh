#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv .venv-art
.venv-art/bin/python -m pip install --disable-pip-version-check pillow requests
.venv-art/bin/python scripts/sources-art-v45.py --discover --search-fallback --stage "$@"
