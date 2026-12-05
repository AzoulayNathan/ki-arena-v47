#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 -m pip install --disable-pip-version-check -q pillow requests
python3 scripts/sources-art-v43.py --plan
python3 scripts/sources-art-v43.py --discover --search-fallback
printf "
Ouvre ensuite data/REPORTS_V43/REVIEW_IMAGES.html pour valider les images.
"
