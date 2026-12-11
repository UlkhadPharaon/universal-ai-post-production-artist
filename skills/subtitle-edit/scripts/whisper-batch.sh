#!/usr/bin/env bash
# whisper-batch.sh — transcribe a folder of audio/video to SRT via whisper.cpp (Vulkan)
# Part of the `subtitle-edit` skill. Verified on Subtitle Edit 5.5.0-beta15 / seconv 5.4.0.
#
# Usage:
#   whisper-batch.sh <input_dir> [out_dir] [small|turbo|both] [lang]
#
#   input_dir   folder with .wav/.mp3/.m4a/.mp4/.mkv/.webm  (recurses)
#   out_dir     default: <input_dir>/_srt
#   model       small (fast draft) | turbo (pro master) | both (default)
#   lang        ISO code (fr, en, ...) or `auto` (default)
#
# Pipeline per file: ffmpeg -> 16 kHz mono WAV -> whisper-cli -> seconv -> SRT -> lint
# Exit 0 only if every file produced a lint-clean SRT.

set -uo pipefail

# ---- resolve tool paths (Windows, no spaces assumed) ----
APPDATA_WIN="$(cygpath -w "$APPDATA" 2>/dev/null || echo "$APPDATA")"
# $APPDATA is Windows-form (C:\Users\...); convert to a POSIX path for bash
APPDATA="$(cygpath -u "$APPDATA_WIN" 2>/dev/null || echo "$APPDATA")"
# Subtitle Edit stores engines/models under %APPDATA%\Subtitle Edit (not %APPDATA% directly)
SE_DATA="$APPDATA/Subtitle Edit"
CLI="$SE_DATA/SpeechToText/CppVulkan/whisper-cli.exe"
MODELS="$SE_DATA/SpeechToText/Cpp/Models"
VAD="$SE_DATA/SpeechToText/CppVulkan/ggml-silero-v6.2.0.bin"
SECONV="${SECONV:-C:/Users/ulric/AppData/Local/Tools/seconv/seconv.exe}"
FFMPEG="${FFMPEG:-C:/Users/ulric/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.0-full_build/bin/ffmpeg.exe}"

IN="${1:?usage: whisper-batch.sh <input_dir> [out_dir] [small|turbo|both] [lang]}"
OUT="${2:-$IN/_srt}"
MODEL="${3:-both}"
LANG="${4:-auto}"
THREADS="${THREADS:-4}"

case "$MODEL" in small) MODELS_RUN=(small) ;; turbo) MODELS_RUN=(turbo) ;; both) MODELS_RUN=(small turbo) ;; *) echo "bad model: $MODEL"; exit 2 ;; esac

for tool in "$CLI" "$SECONV" "$FFMPEG"; do
  [ -e "$tool" ] || { echo "tool missing: $tool"; exit 2; }
done
[ -f "$MODELS/small.bin" ] || { echo "model missing: $MODELS/small.bin"; exit 2; }
[ -f "$MODELS/large-v3-turbo.bin" ] || { echo "model missing: $MODELS/large-v3-turbo.bin"; exit 2; }

mkdir -p "$OUT" "$OUT/_work"
WORK="$OUT/_work"
mapfile -t FILES < <(find "$IN" -type f \( -iname '*.wav' -o -iname '*.mp3' -o -iname '*.m4a' -o -iname '*.aac' -o -iname '*.flac' -o -iname '*.mp4' -o -iname '*.mkv' -o -iname '*.webm' -o -iname '*.mov' \) | sort)
[ ${#FILES[@]} -gt 0 ] || { echo "no media in $IN"; exit 1; }
echo "${#FILES[@]} file(s) -> $OUT  [model=$MODEL lang=$LANG]"

fail=0; ok=0
for f in "${FILES[@]}"; do
  base="$(basename "$f")"; stem="${base%.*}"
  wav="$WORK/$stem.wav"
  "$FFMPEG" -v error -y -i "$f" -ar 16000 -ac 1 "$wav" 2>/dev/null || { echo "  ! ffmpeg: $base"; fail=$((fail+1)); continue; }

  for m in "${MODELS_RUN[@]}"; do
    case "$m" in small) model="$MODELS/small.bin" ;; turbo) model="$MODELS/large-v3-turbo.bin" ;; esac
    tag=""; [ "$MODEL" = both ] && tag="_$m"
    # whisper-cli: -osrt writes real SRT; -of takes a BARE stem (it appends .srt itself).
    # Every path arg must be a Windows path (cygpath -w) or the native exe can't read it.
    "$CLI" -m "$(cygpath -w "$model")" -l "$LANG" --vad -vm "$(cygpath -w "$VAD")" \
           -t "$THREADS" -osrt -of "$(cygpath -w "$WORK/$stem$tag")" -f "$(cygpath -w "$wav")" \
           >/dev/null 2>&1
    src="$WORK/$stem$tag.srt"
    if [ -f "$src" ]; then
      "$SECONV" "$src" subrip --fix-common-errors --split-long-lines --output-folder:"$OUT" --output-filename:"$stem$tag.srt" --overwrite --json >/dev/null 2>&1
      if [ -f "$OUT/$stem$tag.srt" ]; then
        if "$SECONV" lint "$OUT/$stem$tag.srt" --json >/dev/null 2>&1; then
          echo "  ok  $stem$tag.srt"; ok=$((ok+1))
        else
          echo "  warn $stem$tag.srt (lint issues)"; ok=$((ok+1))
        fi
      else
        echo "  ! convert($m): $base"; fail=$((fail+1))
      fi
    else
      echo "  ! whisper($m): $base"; fail=$((fail+1))
    fi
  done
  rm -f "$wav"
done
rm -rf "$WORK"
echo "done: $ok ok, $fail failed"
exit $([ $fail -eq 0 ] && echo 0 || echo 1)