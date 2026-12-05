#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
npm test
node scripts/ui-report-v43.mjs
printf "
Rapport : data/REPORTS_V43/UI_REPORT_V43.md
"
PORT=4400 node scripts/local-server-v19.mjs
