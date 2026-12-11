#!/usr/bin/env bash
# =============================================================================
# universal-ai-post-production-artist — installer
# Idempotent, safely rerunnable. Installs required + selected optional deps.
# Usage: bash installers/install.sh [--profile cpu|gpu|minimal] [--dry-run]
# Exit: 0 success, non-zero = failure (each step reports its own failure)
# =============================================================================
set -uo pipefail
PROFILE="cpu"; DRY=0
while [[ $# -gt 0 ]]; do case "$1" in
  --profile) PROFILE="$2"; shift 2;;
  --dry-run) DRY=1; shift;;
  *) echo "unknown arg $1"; exit 64;; esac; done

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOG="$ROOT/installers/install.log"
: > "$LOG"
FAILURES=()

log()  { echo "$@" | tee -a "$LOG"; }
run()  { log "+ $*"; if [[ $DRY -eq 1 ]]; then return 0; fi; if ! eval "$@" >>"$LOG" 2>&1; then
           log "FAILED: $*"; FAILURES+=("$*"); return 1; fi; }

detect_pm() {
  if command -v apt-get >/dev/null 2>&1; then echo apt
  elif command -v dnf >/dev/null 2>&1; then echo dnf
  elif command -v pacman >/dev/null 2>&1; then echo pacman
  else echo ""; fi
}
PM=$(detect_pm)
log "Package manager: ${PM:-none} | Profile: $PROFILE"

# ---------- system deps ----------
if [[ -z "$PM" ]]; then
  log "No supported package manager found. Install ffmpeg, node>=22, chromium manually, then rerun with --dry-run to verify."
  FAILURES+=("no-package-manager")
else
  case "$PM" in
    apt)    run "sudo apt-get update -y || apt-get update -y"
            run "$PM install -y ffmpeg nodejs npm git chromium python3 python3-pip" ;;
    dnf)    run "sudo $PM install -y ffmpeg nodejs npm git chromium python3 python3-pip" ;;
    pacman) run "sudo pacman -S --noconfirm ffmpeg nodejs npm git chromium python python-pip" ;;
  esac
fi

# ---------- node globals (optional but primary engine) ----------
if command -v npm >/dev/null 2>&1; then
  run "npm install -g hyperframes" || log "hyperframes install failed — see log; fallback engines documented in tool-adapters/"
fi

# ---------- python deps ----------
if command -v python3 >/dev/null 2>&1; then
  run "python3 -m pip install --user --upgrade pip" || true
  if [[ "$PROFILE" != "minimal" ]]; then
    run "python3 -m pip install --user faster-whisper" || log "faster-whisper install failed (subtitles fallback: whisper.cpp)"
    run "python3 -m pip install --user Pillow jsonschema pyyaml" || true
  fi
fi

# ---------- GPU profile extras ----------
if [[ "$PROFILE" == "gpu" ]]; then
  if command -v nvidia-smi >/dev/null 2>&1; then
    log "GPU detected: $(nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | head -1)"
    log "For CUDA faster-whisper and NVENC, verify ffmpeg build: ffmpeg -hide_banner -encoders | grep -E 'nvenc|_cu' "
  else
    log "WARNING: --profile gpu requested but nvidia-smi not found. Falling back to CPU profile."
  fi
fi

# ---------- optional blender ----------
if [[ "$PROFILE" != "minimal" ]]; then
  if ! command -v blender >/dev/null 2>&1; then
    log "blender not installed (optional 3D engine). Install via distro package or blender.org tarball when 3D is needed."
  fi
fi

# ---------- env file ----------
if [[ ! -f "$ROOT/.env" ]]; then
  if [[ -f "$ROOT/environment/.env.template" ]]; then
    run "cp '$ROOT/environment/.env.template' '$ROOT/.env'"
    log ".env created from template — FILL IN THE KEYS YOU OWN. Never commit .env."
  fi
else
  log ".env already exists — leaving untouched (idempotent)."
fi

# ---------- verify ----------
log ""
log "=== Verification ==="
bash "$ROOT/environment/audit_env.sh" | tee -a "$LOG" || true

log ""
if [[ ${#FAILURES[@]} -gt 0 ]]; then
  log "INSTALL COMPLETED WITH ${#FAILURES[@]} FAILURE(S):"
  for f in "${FAILURES[@]}"; do log "  - $f"; done
  log "Rerunning the installer is safe (idempotent). Log: $LOG"
  exit 1
fi
log "INSTALL OK. Next: read BOOTSTRAP.md and run tests/smoke_test.sh"
exit 0