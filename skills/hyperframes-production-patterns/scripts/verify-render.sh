#!/usr/bin/env bash
# Verify HyperFrames render output meets specs
# Usage: ./verify-render.sh <output.mp4>

set -euo pipefail

OUTPUT="${1:-renders/studio_voix_dor_promo.mp4}"

echo "🔍 Verifying: $OUTPUT"

# Check file exists
if [[ ! -f "$OUTPUT" ]]; then
  echo "❌ File not found: $OUTPUT"
  exit 1
fi

# Run ffprobe
ffprobe -v error -show_entries format=duration,size,bit_rate -show_entries stream=width,height,r_frame_rate,codec_name -of csv=p=0 "$OUTPUT" | while IFS= read -r line; do
  echo "  $line"
done

echo ""
echo "📋 Expected specs:"
echo "  Video: h264, 1080×1920, 30 fps"
echo "  Audio: aac (or mp3)"
echo "  Duration: ~25.0s"
echo ""
echo "✅ Run 'ffplay $OUTPUT' to visually verify"