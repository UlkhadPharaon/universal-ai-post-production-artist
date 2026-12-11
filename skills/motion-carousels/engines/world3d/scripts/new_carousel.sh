#!/bin/bash
# Start a carousel project from the closest example (it renders as-is; then you rewrite it for the brand).
#   bash new_carousel.sh <encore|offshore|dental> <project_dir>
set -e
ENGINE="$(cd "$(dirname "$0")/.." && pwd)"; MC="${MC_HOME:-$HOME/.motion-carousels}"
EX="${1:?usage: new_carousel.sh <encore|offshore|dental> <project_dir>}"; P="${2:?usage: new_carousel.sh <example> <project_dir>}"
[ -d "$ENGINE/examples/$EX" ] || { echo "no example '$EX' (have: $(ls "$ENGINE/examples" | tr '\n' ' '))" >&2; exit 1; }
[ -e "$P" ] && { echo "already exists: $P" >&2; exit 1; }
mkdir -p "$P"; cp -R "$ENGINE/examples/$EX/." "$P/"
cp -R "$ENGINE/kit/tools" "$P/"; cp "$ENGINE/kit/package.json" "$ENGINE/kit/package-lock.json" "$P/"
mkdir -p "$P/assets/raw" "$P/assets/cut" "$P/assets/3d" "$P/audio/out" "$P/qa" "$P/renders"
cd "$P"
if [ -d "$MC/world3d-deps/node_modules" ]; then
  npm ci --offline --no-audit --no-fund --loglevel=error >/dev/null 2>&1 || npm ci --no-audit --no-fund --loglevel=error >/dev/null
else
  npm ci --no-audit --no-fund --loglevel=error >/dev/null
fi
node build.mjs >/dev/null
echo "$(pwd)"
