#!/usr/bin/env bash
# =============================================================================
# universal-ai-post-production-artist — environment audit
# Classifies the target machine against the framework's dependency model.
# CPU-first Linux target; GPU optional. Safe: read-only, no installs.
# Usage: bash environment/audit_env.sh [--json out.json]
# Exit codes: 0 = all required deps present, 1 = missing required, 2 = audit ran with warnings
# =============================================================================
set -uo pipefail

JSON_OUT=""
if [[ "${1:-}" == "--json" ]]; then JSON_OUT="${2:-}"; fi

HAVE=(); MISS=(); WARN=()

have() { command -v "$1" >/dev/null 2>&1; }
ver()  { "$@" 2>/dev/null | head -n1; }

# ---------- OS / hardware ----------
OS_NAME="unknown"; OS_ARCH="unknown"; CPU_CORES="?"; RAM_GB="?"; DISK_FREE_GB="?"
GPU_NAME="none"; GPU_VRAM_MB=0
if [[ -f /etc/os-release ]]; then . /etc/os-release; OS_NAME="${PRETTY_NAME:-$ID}"; fi
OS_ARCH="$(uname -m)"
CPU_CORES="$(nproc 2>/dev/null || echo '?')"
if command -v free >/dev/null 2>&1; then
  RAM_GB=$(awk '/MemTotal/{printf "%.1f", $2/1048576}' /proc/meminfo 2>/dev/null || echo '?')
fi
DISK_FREE_GB=$(df -BG --output=avail / 2>/dev/null | tail -1 | tr -d ' G' || echo '?')
if have nvidia-smi; then
  GPU_LINE=$(nvidia-smi --query-gpu=name,memory.total --format=csv,noheader 2>/dev/null | head -1)
  if [[ -n "$GPU_LINE" ]]; then GPU_NAME="${GPU_LINE%%,*}"; GPU_VRAM_MB="${GPU_LINE##*, }"; GPU_VRAM_MB="${GPU_VRAM_MB// MiB/}"; fi
fi

# ---------- Required deps ----------
REQ_MISSING=0
check_required() {
  local name="$1" cmd="$2" minver="$3"
  if have "$cmd"; then
    local v; v=$(ver "$cmd" --version 2>/dev/null || ver "$cmd" -version 2>/dev/null)
    HAVE+=("$name|$v")
  else
    MISS+=("$name")
    REQ_MISSING=1
  fi
}
check_required "ffmpeg"  ffmpeg   ">=6.0 recommended (9.x tested)"
check_required "ffprobe" ffprobe  ""
check_required "node"    node     ">=22 required by HyperFrames"
check_required "git"     git      ""

# Chromium/headless browser for HyperFrames-style rendering
CHROME=""
for c in chromium chromium-browser google-chrome google-chrome-stable chrome; do
  if have "$c"; then CHROME="$c"; break; fi
done
if [[ -n "$CHROME" ]]; then HAVE+=("chromium|$CHROME"); else MISS+=("chromium-headless"); REQ_MISSING=1; fi

# ---------- Optional deps ----------
check_optional() {
  local name="$1" cmd="$2"
  if have "$cmd"; then local v; v=$(ver "$cmd" --version 2>/dev/null | head -1); HAVE+=("OPTIONAL:$name|$v");
  else WARN+=("$name"); fi
}
check_optional "python3"      python3
check_optional "pip"          pip3
check_optional "hyperframes"  hyperframes
check_optional "blender"      blender
check_optional "whisper-cli"  whisper
check_optional "ffmpeg-nvenc" ffmpeg   # nvenc support probed below

# ---------- Network / remote services (keys by NAME only) ----------
NET_OK=0
if curl -sf -m 8 https://api.elevenlabs.io >/dev/null 2>&1 || curl -sf -m 8 -o /dev/null https://www.google.com; then NET_OK=1; fi
KEYS_PRESENT=()
for k in ELEVENLABS_API_KEY ACESTEP_API_KEY FAL_KEY OPENAI_API_KEY REPLICATE_API_TOKEN; do
  if [[ -n "${!k:-}" ]]; then KEYS_PRESENT+=("$k"); fi
done

# ---------- Classification ----------
classify() {
  local dep="$1"
  # 1 = directly compatible, 2 = config needed, 3 = alternative needed,
  # 4 = remote service, 5 = unsupported
  case "$dep" in
    ffmpeg|ffprobe|node|git|chromium-headless) [[ " ${MISS[*]:-} " == *" $dep "* ]] && echo 5 || echo 1 ;;
    hyperframes) have hyperframes && echo 1 || echo 2 ;;   # npm i -g hyperframes
    python3|pip) have python3 && echo 1 || echo 2 ;;
    blender) have blender && echo 1 || echo 3 ;;           # optional; headless OK on Linux
    whisper) have whisper && echo 1 || echo 3 ;;           # alternative: faster-whisper via pip
    nvenc) echo 5 ;;
    tts) echo 4 ;;                                          # ElevenLabs / local alternatives
    music-gen) echo 4 ;;                                    # ACE-Step cloud API
    image-gen) echo 4 ;;                                    # FAL / Cloudflare / ComfyUI remote
    nle-desktop) echo 5 ;;                                 # Resolve/Premiere/AE: desktop-only
    *) echo 2 ;;
  esac
}

# ---------- Report ----------
REPORT=""
add() { REPORT+="$1"$'\n'; }
add "=== ENVIRONMENT AUDIT ==="
add "OS: $OS_NAME ($OS_ARCH) | CPU cores: $CPU_CORES | RAM: ${RAM_GB} GB | Disk free: ${DISK_FREE_GB} GB"
add "GPU: $GPU_NAME (${GPU_VRAM_MB} MiB)"
add ""
add "-- REQUIRED --"
for m in "${MISS[@]:-}"; do [[ -n "$m" ]] && add "MISSING (required): $m"; done
[[ $REQ_MISSING -eq 0 ]] && add "All required dependencies present."
add ""
add "-- OPTIONAL / WARNINGS --"
for w in "${WARN[@]:-}"; do [[ -n "$w" ]] && add "not installed (optional): $w"; done
add ""
add "-- NETWORK --"
[[ $NET_OK -eq 1 ]] && add "Outbound HTTPS: OK" || add "Outbound HTTPS: FAILED (remote services unavailable)"
add "-- API KEYS DETECTED (names only) --"
if [[ ${#KEYS_PRESENT[@]} -gt 0 ]]; then for k in "${KEYS_PRESENT[@]}"; do add "$k"; done; else add "none — see INSTALL.md §secrets"; fi
add ""
add "-- DEPENDENCY CLASSIFICATION --"
add "1=direct 2=config-needed 3=alternative-needed 4=remote-service 5=unsupported"
for dep in ffmpeg node chromium-headless hyperframes python3 blender whisper tts music-gen image-gen nle-desktop; do
  add "$dep -> class $(classify "$dep")"
done

echo "$REPORT"
if [[ -n "$JSON_OUT" ]]; then
  python3 - "$JSON_OUT" <<PYEOF 2>/dev/null || printf '{"note":"json writer unavailable"}\n' > "$JSON_OUT"
import json,sys
data={"os":"$OS_NAME","arch":"$OS_ARCH","cpu_cores":"$CPU_CORES","ram_gb":"$RAM_GB",
 "disk_free_gb":"$DISK_FREE_GB","gpu":"$GPU_NAME","gpu_vram_mb":"$GPU_VRAM_MB",
 "missing_required":${MISS[@]+$(python3 -c "import json,sys;print(json.dumps([m for m in sys.argv[1:] if m]))" "${MISS[@]}" 2>/dev/null || echo "[]")},
 "warnings":$(python3 -c "import json,sys;print(json.dumps([w for w in sys.argv[1:] if w]))" "${WARN[@]:-}" 2>/dev/null || echo "[]"),
 "network_ok":$NET_OK,"api_keys_present":$(python3 -c "import json,sys;print(json.dumps(sys.argv[1:]))" "${KEYS_PRESENT[@]:-}" 2>/dev/null || echo "[]")}
json.dump(data,open(sys.argv[1],"w"),indent=1)
PYEOF
  echo "JSON written to $JSON_OUT"
fi

if [[ $REQ_MISSING -eq 1 ]]; then exit 1; elif [[ ${#WARN[@]} -gt 0 ]]; then exit 2; else exit 0; fi