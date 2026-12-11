#!/usr/bin/env bash
# =============================================================================
# ffmpeg adapter — the invariant engine. Contract:
#   measure  --file F                     → specs+audio JSON on stdout
#   frames   --file F --times T --out D   → extract frames at times (comma-sep seconds) or --fps N
#   sheet    --file F --out IMG [--fps N] → contact sheet (tile grid)
#   audio-loudness --file F               → integrated LUFS + true peak JSON
#   concat   --list LISTFILE --out F      → concat demuxer list file → single mp4
# Exit 0 on success; non-zero + stderr message on failure. Never prints secrets.
# =============================================================================
set -uo pipefail

usage() { echo "usage: ffmpeg-adapter.sh <measure|frames|sheet|audio-loudness|concat> [args]" >&2; exit 64; }
[[ $# -ge 1 ]] || usage
CMD="$1"; shift

FILE=""; TIMES=""; FPS=""; OUT=""; LIST=""
while [[ $# -gt 0 ]]; do case "$1" in
  --file) FILE="$2"; shift 2;;
  --times) TIMES="$2"; shift 2;;
  --fps) FPS="$2"; shift 2;;
  --out) OUT="$2"; shift 2;;
  --list) LIST="$2"; shift 2;;
  *) echo "unknown arg $1" >&2; exit 64;;
esac; done

[[ -f "$FILE" || -f "$LIST" ]] || { echo "missing input file" >&2; exit 66; }
command -v ffprobe >/dev/null 2>&1 || { echo "ffprobe not installed" >&2; exit 127; }

case "$CMD" in
  measure)
    ffprobe -v error -show_format -show_streams -of json "$FILE"
    ;;
  frames)
    [[ -n "$OUT" ]] || { echo "--out required" >&2; exit 64; }
    mkdir -p "$OUT"
    if [[ -n "$TIMES" ]]; then
      IFS=',' read -ra TS <<< "$TIMES"
      i=0
      for t in "${TS[@]}"; do
        ffmpeg -hide_banner -loglevel error -y -ss "$t" -i "$FILE" -frames:v 1 \
          "$OUT/frame_$(printf '%03d' $i)_${t}s.png" || { echo "frame extract failed at $t" >&2; exit 1; }
        i=$((i+1))
      done
    elif [[ -n "$FPS" ]]; then
      ffmpeg -hide_banner -loglevel error -y -i "$FILE" -vf "fps=$FPS" "$OUT/f_%04d.png" || exit 1
    else
      echo "provide --times or --fps" >&2; exit 64
    fi
    echo "frames written to $OUT"
    ;;
  sheet)
    [[ -n "$OUT" ]] || { echo "--out required" >&2; exit 64; }
    F=${FPS:-0.5}
    ffmpeg -hide_banner -loglevel error -y -i "$FILE" \
      -vf "fps=$F,scale=480:-1,tile=4x4" -frames:v 1 "$OUT" || exit 1
    echo "contact sheet: $OUT"
    ;;
  audio-loudness)
    # two-pass style measurement (does NOT modify the file)
    JSON=$(ffmpeg -hide_banner -i "$FILE" -af loudnorm=print_format=json -f null - 2>&1 | \
      sed -n '/{/,/}/p')
    PEAK=$(ffmpeg -hide_banner -i "$FILE" -af astats=metadata=1:reset=0 -f null - 2>&1 | \
      grep -E "Peak level dB" | head -1)
    echo "{\"loudnorm\": $JSON, \"peak\": \"$PEAK\"}"
    ;;
  concat)
    [[ -n "$OUT" ]] || { echo "--out required" >&2; exit 64; }
    ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i "$LIST" \
      -c copy "$OUT" 2>"$OUT.concat.err" || {
        # stream-copy failed → re-encode from best source (never tag-only fixes)
        ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i "$LIST" \
          -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k "$OUT" || exit 1; }
    echo "concatenated: $OUT"
    ;;
  *) usage;;
esac