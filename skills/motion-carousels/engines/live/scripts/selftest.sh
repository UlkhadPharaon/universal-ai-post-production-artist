#!/usr/bin/env bash
# Proves the live engine end to end on this machine (~3–4 min): the motion demo (4 slides) and a photo-mode demo
# (the 3 sample slides in samples/photo), each rendered with sound, then checks every MP4 has audio, frame 0 of the
# photo slides matches the originals, and the sound is soft and loops (shared/audio/metrics.py).
#   bash selftest.sh [work_dir=~/motion-carousels/_selftest-live]
set -euo pipefail
ENGINE="$(cd "$(dirname "$0")/.." && pwd)"; PY="$ENGINE/scripts/py"; METRICS="$ENGINE/../../shared/audio/metrics.py"
W="${1:-$HOME/motion-carousels/_selftest-live}"; rm -rf "$W"; mkdir -p "$W"
fail() { echo "SELFTEST FAILED: $1"; exit 1; }

echo "» motion demo"
"$PY" "$ENGINE/scripts/new_carousel.py" "$W/motion" --theme cobalt --title "Motion Design 101" >/dev/null
"$PY" "$ENGINE/scripts/render_all.py" "$W/motion" > "$W/motion.log" 2>&1 || { tail -30 "$W/motion.log"; fail "motion render"; }
grep -E "slide-.*mp4" "$W/motion.log" | sed 's/^ */  /'

echo "» photo demo (samples/photo)"
"$PY" "$ENGINE/scripts/new_carousel.py" "$W/photo" --mode photo --title "Golden hour" \
  --images "$ENGINE/samples/photo/01.jpg" "$ENGINE/samples/photo/02.jpg" "$ENGINE/samples/photo/03.jpg" >/dev/null
(cd "$W/photo" && "$PY" prep_photo.py > "$W/prep.log" 2>&1) || { tail -20 "$W/prep.log"; fail "photo prep"; }
"$PY" "$ENGINE/scripts/render_all.py" "$W/photo" > "$W/photo.log" 2>&1 || { tail -30 "$W/photo.log"; fail "photo render"; }
grep -E "slide-.*mp4|whole" "$W/photo.log" | sed 's/^ */  /'
grep -q "CHECK THIS SLIDE" "$W/photo/renders/frame0-check.txt" && fail "frame 0 differs from an original (see $W/photo/renders/frame0-check.txt)"

echo "» files"
n=0
for f in "$W"/motion/renders/slide-*.mp4 "$W"/photo/renders/slide-*.mp4; do
  ffprobe -v error -show_entries stream=codec_type -of csv=p=0 "$f" | grep -q audio || fail "no audio in $f"
  n=$((n + 1))
done
[ "$n" -eq 7 ] || fail "expected 7 MP4s, found $n"
[ -s "$W/motion/renders/contact-sheet.jpg" ] && [ -s "$W/photo/renders/contact-sheet.jpg" ] || fail "missing contact sheets"
echo "  7 MP4s, all with sound"

echo "» sound (soft = >4k under ~1 %, no HF spikes, seamless loop)"
"$PY" "$METRICS" "$W"/motion/audio/out/*.wav "$W"/photo/audio/out/*.wav | sed 's/^/  /' || fail "sound check (see above)"

echo
echo "SELFTEST PASSED — look at $W/motion/renders/contact-sheet.jpg and $W/photo/renders/contact-sheet.jpg"
