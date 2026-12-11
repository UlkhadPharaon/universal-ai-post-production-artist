# Dependency & Compatibility Report

Prepared 2026-12-11. Sources: (a) live environment probe on the authoring host
(Windows 11, ffmpeg 9.0.1, Node 26.12.1, HyperFrames 0.9.91, Python 3.14.9, Chrome),
(b) `environment/audit_env.sh` (Linux target, **statically reviewed, not yet executed on
a Linux VPS** — see Gaps), (c) static analysis of the ported skill set, (d) hands-on
validation runs recorded in `validation-report.md`.

## 1. Required dependencies (headless Linux VPS target)

| Dependency | Class | Status on target | Notes |
|---|---|---|---|
| ffmpeg + ffprobe ≥ 6.0 | direct | install via distro pkg | validated 9.0.1 on host; ≥6 features used: loudnorm, blackdetect, ebur128 |
| Node.js ≥ 22 | direct | install via distro/nvm | HyperFrames requires it; validated on 26.x |
| Chromium/Chrome headless | direct | install via distro pkg | HyperFrames render path; container may need `--no-sandbox` |
| git | direct | universal | — |
| HyperFrames CLI | direct (npm) | `npm i -g hyperframes` | validated 0.9.91; render path tested (Batch 1b) |
| Python 3.10+ | direct | usually preinstalled | QC + QC-adjacent tooling, faster-whisper |

## 2. Optional dependencies

| Dependency | Class | Status | Notes |
|---|---|---|---|
| faster-whisper (pip) | alternative-needed → direct with pip | CPU int8 OK | model download on first use (pre-warm in installer) |
| Blender (headless) | direct | optional | only for 3D work; validated 5.2 headless elsewhere, not in suite |
| GSAP / Three.js / p5.js | remote/CDN or vendored | works | vendor copies into composition folders for offline renders |
| NVIDIA GPU + NVENC | accelerator | optional | halves render times; not required; CPU profile is the reference profile |

## 3. Remote services (keys in .env, never in repo)

| Service | Purpose | Class | Failure mode if absent |
|---|---|---|---|
| ElevenLabs API | voiceover | remote/optional-but-default-VO | fall back: operator records VO, or stock/TTS alternative; report gap |
| ACE-Step Cloud | music generation | remote | proceed silent / licensed stock music / operator-supplied |
| FAL / Cloudflare / Replicate | image generation | remote | skip generated imagery; use stock + typography |
| OpenAI / OpenRouter | LLM/vision QC (runtime-provided) | remote | automated QC limited to ffprobe-class checks |
| HyperFrames registry/CDN | component fetch on demand | remote | vendor components into project |

## 4. Known incompatibilities / non-portables (documented, not hidden)

| Item | Why | Disposition |
|---|---|---|
| DaVinci Resolve / Premiere / AE automation | desktop GUI apps | methodology translated → `tool-adapters/compatibility-matrix.md`; code not ported |
| VoiceStudio (desktop TTS) | GUI app, Windows | replaced by ElevenLabs route + whisper subtitles |
| Subtitle Edit (Windows) | GUI app | replaced by faster-whisper + ffmpeg/ffplay |
| Adobe/CI-like asset tooling (ArtCraft suite) | Windows-only commercial apps | excluded; PIL/headless-Chrome covers posters |
| ArtCraft `Cutout`-style ML | Windows-only | `rembg` (isnet-general-use) for background removal |
| Creator-machine paths in skills | `C:\...` hardcodes | flagged per-skill in `skills/MANIFEST.md`; none block Linux execution (scripts are path-agnostic or note the override) |
| HyperFrames `chrome-headless-shell` | auto-installed by CLI on first render | handled by installer step + docs |

## 5. Audit/audit_phase1.json highlights (authoring host)

- RTX 3050 4 GB — enough to validate GPU paths, **not** enough for local video-diffusion; all generative video remains remote.
- 16 GB RAM, 12 cores — comfortable for 1080p HyperFrames with 2–4 workers.
- 139 GB free on C: — comfortable for renders; VPS target assumes ≥ 20 GB.

## 6. Gap list (what is NOT verified as of this report)

1. `environment/audit_env.sh` has not been executed on a real Linux VPS (script is
   bash-5 + coreutils only; `bash -n` clean; semantics reviewed).
2. `installers/install.sh` has not been executed end-to-end on Linux (idempotent design,
   but untested on a clean container — expect package-name fixes).
3. HyperFrames CPU-only render path (no GPU) timing/quality not characterized.
4. ElevenLabs live call not executed (no operator key in validation context).
5. faster-whisper not executed in-suite (model download pending first run).
6. Long-form (>10 min) timeline assembly not stress-tested; suite covers ≤ 30 s pieces.

These gaps are work items, not claims of failure — track in `documentation/validation-report.md`.

## 7. Audit-driven corrections (2026-12-11)

Three deep audits (orchestration/creative skills, production engines/style engine, audio/QC) over 75 ported skill bundles surfaced and fixed:
- Node floor is **22** (HyperFrames requirement), not 20 — INSTALL/README/manifest updated.
- ACE-Step REST endpoint retired (HTTP 410) — framework documents the ACE Music MCP (OAuth) route; legacy env var kept with deprecation note.
- `cut-the-curve` referenced source-tree path `motion-doctrine` — re-pointed to framework `motion-direction/`.
- `motion-director` port note added (references/ intentionally excluded; lib.mjs win32 shims are Linux no-ops).
- Doctrine confirmed portable: motion-doctrine vector law, delivery-qc gates, shortform render QC (≤8 s cues, ≥24 ms gaps), LAVaSR recipe, seam gate (pure Node+CDP).
- Confirmed not portable as shipped, handled by omission: ArtCraft suite, VoiceStudio, Resolve automation, local ACE-Step/Qwen3-TTS (GPU), SFX backend trio behind `sound-design-stack`.
