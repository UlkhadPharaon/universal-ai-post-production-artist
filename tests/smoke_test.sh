#!/usr/bin/env bash
# =============================================================================
# Smoke test — proves the environment can produce and verify a real artifact.
# Builds a minimal 3-second 1080p motion-graphics clip with ffmpeg (no external
# services needed), runs the automated QC battery, and reports PASS/FAIL.
# Usage: bash tests/smoke_test.sh [--out dir]
# =============================================================================
set -uo pipefail
OUT="${1:-$(mktemp -d)}"; OUT="${2:-$OUT}"
[[ "${1:-}" == "--out" ]] && OUT="$2"
mkdir -p "$OUT"
OK_COUNT=0
FAIL_COUNT=0

ok()   { echo "PASS: $1"; OK_COUNT=$((OK_COUNT+1)); }
bad()  { echo "FAIL: $1"; FAIL_COUNT=$((FAIL_COUNT+1)); }

command -v ffmpeg >/dev/null 2>&1 || { echo "ffmpeg missing — run installers/install.sh first"; exit 1; }

# 1. Render a 3s 1080p30 test clip (drawtext when fonts available, plain color fallback)
SRC="$OUT/smoke_src.mp4"
if ffmpeg -hide_banner -loglevel error -y \
  -f lavfi -i "color=c=#101418:s=1920x1080:d=3:r=30" \
  -vf "drawtext=text='SMOKE TEST':fontcolor=white:fontsize=120:x=(w-text_w)/2:y=(h-text_h)/2" \
  -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -movflags +faststart "$SRC" 2>/dev/null \
  || ffmpeg -hide_banner -loglevel error -y -f lavfi -i "color=c=#101418:s=1920x1080:d=3:r=30" \
       -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p "$SRC"; then
  ok "render (3s 1080p30 H.264)"
else
  bad "render"; exit 1
fi

# 2. ffprobe integrity + specs
PROBE=$(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt -of csv=p=0 "$SRC" 2>>"$OUT/probe.err")
[[ "$PROBE" == h264,1920,1080,* ]] && ok "probe specs ($PROBE)" || bad "probe specs ($PROBE)"

# 3. Duration check
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$SRC")
awk "BEGIN{exit !($DUR >= 2.9 && $DUR <= 3.1)}" && ok "duration ${DUR}s" || bad "duration ${DUR}s"

# 4. No black frames
BLACK=$(ffmpeg -i "$SRC" -vf blackdetect=d=0.3:pix_th=0.02 -f null - 2>&1 | grep -c "black_start" || true)
[[ "$BLACK" == "0" ]] && ok "blackdetect clean" || bad "black frames detected"

# 5. sha256 recorded
SHA=$(sha256sum "$SRC" | cut -d' ' -f1)
echo "$SHA" > "$OUT/smoke.sha256" && ok "sha256 recorded ($SHA)"

# 6. Optional: hyperframes presence (informational, not a failure)
if command -v hyperframes >/dev/null 2>&1; then
  ok "hyperframes CLI available ($(hyperframes --version 2>/dev/null | head -1))"
else
  echo "INFO: hyperframes CLI not installed — engine fallbacks apply (see tool-adapters/)"
fi

echo ""
echo "SMOKE TEST: $OK_COUNT passed, $FAIL_COUNT failed. Artifacts in $OUT"
[[ $FAIL_COUNT -eq 0 ]] || exit 1