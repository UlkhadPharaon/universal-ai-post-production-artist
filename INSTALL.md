# Installation & Deployment Guide

## 1. Requirements

| Class | Requirement | Why |
|---|---|---|
| Required | Linux x86_64 (any recent distro) | target environment |
| Required | ffmpeg + ffprobe ≥ 6.0 (9.x tested) | render, edit, QC — never optional |
| Required | Node.js ≥ 22 | HyperFrames engine + npm tooling |
| Required | Chromium/Chrome headless | HyperFrames renders HTML compositions to video |
| Required | git | versioning, rollbacks |
| Recommended | Python 3.10+ | scripts, faster-whisper, QC tooling |
| Optional | GPU + drivers | NVENC encodes, CUDA whisper, local diffusion |
| Optional | Blender | headless 3D (install via distro or tarball) |
| Optional | API keys | ElevenLabs (VO), ACE-Step (music), FAL/Cloudflare (images) |

Minimum sane VPS: 4 vCPU / 8 GB RAM / 20 GB disk, no GPU → CPU profile works for
1080p motion graphics at roughly real-time-or-slower. 8 vCPU / 16 GB → comfortable.

## 2. Install

```bash
git clone <your-repo> universal-ai-post-production-artist
cd universal-ai-post-production-artist
bash environment/audit_env.sh --json environment/audit_result.json   # see what's missing
bash installers/install.sh --profile cpu                              # or gpu / minimal
```

The installer is **idempotent** — rerun it any time; completed steps are skipped or
re-verified. Every step logs to `installers/install.log`; failures are collected and
reported at the end (exit code ≠ 0 on any failure). It never installs into system
paths beyond the package manager's defaults, never touches an existing `.env`.

Profiles:
- `cpu` (default): everything CPU-safe; faster-whisper, hyperframes, Pillow.
- `gpu`: adds CUDA/NVENC guidance checks after confirming `nvidia-smi`.
- `minimal`: system deps + engines only; no python ML extras.

## 3. Credentials

```bash
cp environment/.env.template .env
$EDITOR .env    # fill ONLY the services you own
```

Rules: `.env` is git-ignored; keys are referenced by name everywhere in the framework;
no script ever prints a key value. Validate each service once with a minimal call
(the orchestrator does this at first use and reports auth failures plainly).

## 4. Verify

```bash
bash tests/smoke_test.sh          # renders + QC-passes a real 3s artifact
```

PASS → the environment produces and verifies video. FAIL → read `tests/` output and
`installers/install.log`; the smoke test names the failing check.

## 5. Agent runtime integration

### Hermes Agent (primary validated target — see manifest.yaml for current status)
1. Point the agent profile at this directory; skills live in `skills/` and `core/`.
2. The agent reads `BOOTSTRAP.md` as its onboarding sequence.
3. Runtime tools map directly: terminal → bash scripts, vision → VISUAL QC class,
   delegation → parallel stages, memory → business profile refresh notes.

### Other runtimes (Claude Code, Codex, OpenClaw, …) — design targets, NOT validated
The framework is runtime-agnostic by construction: knowledge is markdown + JSON schemas
+ bash/python scripts. To integrate another runtime:
1. Map its skill/registry mechanism onto `skills/` and `core/` (copy or symlink).
2. Map its tool invocation onto `environment/audit_env.sh` results and the CLI adapters
   in `tool-adapters/`.
3. Give it `BOOTSTRAP.md` as first-read instructions.
4. Run `tests/smoke_test.sh` + the validation suite. Only after that, add the runtime
   to `manifest.yaml → runtime.validated` with the date and test evidence.
**Do not claim compatibility before step 4.**

## 6. Headless rendering notes (CPU VPS)

- HyperFrames drives headless Chrome; on small VPSes limit concurrency
  (`--concurrency 2` or workers = cores/2, max 4) to avoid OOM.
- If Chrome fails to start in a container: `--no-sandbox` flags are usually required;
  the engine adapter documents the exact invocation.
- ffmpeg CPU encode: `libx264 -preset medium -crf 18` for masters, `-crf 21-23` for
  derivatives. `-preset veryfast` only for proxies.
- Watch RAM: 1080p30 HyperFrames ≈ 1–2 GB per worker; 4K ≈ 3–4 GB.

## 7. Upgrading & maintenance

See `documentation/MAINTENANCE.md`. Short version: bump `manifest.yaml` version, append
to `CHANGELOG.md`, re-run audit + smoke test + validation suite after any change, and
never break a validated runtime without re-validating it.