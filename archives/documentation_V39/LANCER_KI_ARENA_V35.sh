#!/bin/sh
cd "$(dirname "$0")" || exit 1
export PORT=4355
printf 'Ouvrir http://127.0.0.1:4355/expedition/index.html\n'
exec node scripts/local-server-v19.mjs
