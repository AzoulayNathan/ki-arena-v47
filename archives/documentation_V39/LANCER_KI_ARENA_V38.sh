#!/bin/sh
cd "$(dirname "$0")" || exit 1
PORT=4388 node scripts/local-server-v19.mjs
