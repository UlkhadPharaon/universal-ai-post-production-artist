#!/bin/bash
# One-time setup for all three engines. Safe to re-run. Prints "All set" when everything is ready.
SKILL="$(cd "$(dirname "$0")/.." && pwd)"; fail=0
for e in live world2d world3d; do
  echo "== engine: $e"
  bash "$SKILL/engines/$e/scripts/setup.sh" || { fail=1; echo "!! $e setup needs attention (see above)"; }
  echo
done
chmod +x "$SKILL"/scripts/*.sh "$SKILL"/engines/*/scripts/*.sh "$SKILL"/engines/*/scripts/py 2>/dev/null
[ $fail = 0 ] && echo "All set" || { echo "Fix the items above, then run setup.sh again."; exit 1; }
