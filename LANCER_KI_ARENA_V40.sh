#!/usr/bin/env sh
cd "$(dirname "$0")" || exit 1
export PORT=4400
if command -v node >/dev/null 2>&1; then
  node scripts/local-server-v19.mjs
elif command -v python3 >/dev/null 2>&1; then
  python3 -m http.server 4400 --bind 127.0.0.1
else
  echo "Node.js 18+ ou Python 3 est nécessaire. Consulte README_V40.md."
  exit 1
fi
