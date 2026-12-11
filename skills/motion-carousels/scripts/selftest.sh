#!/bin/bash
# Proves every engine end to end (demo builds, contact sheets, MP4s with sound). A few minutes.
SKILL="$(cd "$(dirname "$0")/.." && pwd)"; fail=0; LOG="$HOME/motion-carousels/_selftest.log"; mkdir -p "$HOME/motion-carousels"; : > "$LOG"
for e in live world2d world3d; do
  echo "== engine: $e"
  if bash "$SKILL/engines/$e/scripts/selftest.sh" 2>&1 | tee -a "$LOG" | tail -4 | grep -q "SELFTEST PASSED"; then echo "   $e ok"; else echo "   $e FAILED (full log: $LOG)"; fail=1; fi
done
[ $fail = 0 ] && echo "SELFTEST PASSED — all three engines work" || { echo "SELFTEST FAILED"; exit 1; }
