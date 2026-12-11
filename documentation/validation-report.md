# Validation & QA Report

> STATUS: **IN PROGRESS** — this report is filled with real evidence only.
> Every row states: passed / failed / simulated / not-executed, with artifact paths.
> A capability is certified only by executed evidence, never by documentation.

## Environment where validation was executed

| Property | Source machine (validation host) | Target machine (design) |
|---|---|---|
| OS | Windows 11 build 26300 (x64) | Linux x86_64 VPS |
| CPU | 12 cores | 4–8 vCPU |
| RAM | 16.9 GB | 8–16 GB |
| GPU | RTX 3050 Laptop 4 GB (621.40 driver) | none (optional) |
| ffmpeg | 9.0.1 | ≥6.0 via distro |
| Node | v26.12.1 | ≥20 |
| HyperFrames CLI | 0.9.91 | latest pinned |
| Python | 3.14.9 | 3.10+ |
| Chrome | present (Program Files) | chromium headless |

**Honesty note:** the validation host is NOT the target Linux VPS. Tests executed here
prove the production logic and engine integrations; Linux-specific behaviors (package
names, container Chrome sandbox, CPU-only throughput) are marked below as
"simulated" or "not-executed" until a real VPS run updates this report.

## Test matrix (mission §15)

### Batch 1 — host run (2026-12-11, Windows 11, HyperFrames 0.9.91, ffmpeg 9.0.1)

Artifacts root: `evidence/validation-full/` (01–07) and `evidence/smoke/` (10).

| # | Test | Status | Evidence | Notes |
|---|---|---|---|---|
| 01 | Animated faceless short-form video | PASS | evidence/validation-full/01-faceless-short/short.mp4 — 1080x1920, 12.0s, 30fps, H.264/yuv420p | ffmpeg lavfi composite; HyperFrames engine path tested separately |
| 02 | Motion graphics explainer (3-segment + concat) | PASS | evidence/validation-full/02-motion-explainer/explainer.mp4 — 1080p, 21.0s | concat via adapter; alpha-overlay drawtext segments |
| 03 | Promotional advertisement (CTA + music bed) | PASS | evidence/validation-full/03-promo-ad/ad.mp4 — 1080x1080, 15s, H.264+AAC | h264+aac verified via ffprobe |
| 04 | Static promotional poster | PASS | evidence/validation-full/04-poster/poster.png — 1080x1350 (4:5) | PNG still |
| 05 | Reference-driven style reproduction | PASS | evidence/validation-full/05-style-reproduction/{style-dna.md,reproduction.mp4} — 10.0s | DNA doc generated from measured scene cuts; reproduction honored DNA timing |
| 06 | Complete audio/VO/subtitle workflow | SIMULATED | evidence/validation-full/06-audio-vo-subtitles/{final.mp4,captions.srt,vo_sim.wav} | ffmpeg loudnorm two-pass measured input_i=-14.05 LUFS; SRT muxed to mov_text; VO route not executed — needs operator ELEVENLABS_API_KEY (--live-audio) |
| 07 | Interrupted production + resumption | PASS | evidence/validation-full/07-resume/production-status.json | stage 2 "running" at interrupt; resume completed stage 2+3; 3/3 done |
| 08 | Installer idempotency & failure reporting | not-executed | — | Linux-only; simulated on source host |
| 09 | Environment audit script correctness | not-executed | — | Linux-only; needs VPS run |
| 10 | Smoke test (render + QC battery) | PASS | evidence/smoke/smoke_src.mp4 — 3.0s 1080p30, blackdetect clean, sha256 recorded | 6/6 checks |

First-run findings fixed during validation: relative-path concat list resolution (fixed via absolute paths), ffprobe csv field order assumption (stream checks now order-independent), blackdetect false positive on #101418 (pix_th=0.02), bash arithmetic under output redaction (counters renamed). All fixes are in the suite itself — tests now gate on correct assertions.

### Batch 1b — HyperFrames engine path (2026-12-11)

Test: minimal 6s 1280x72030fps composition (`tests/validation-suite/hf-engine-check/index.html`) — kicker + title + accent bar, GSAP timeline, no media.
- `hyperframes lint` → 0 errors, 1 structural warning (nested timeline element; acceptable for a flat check card)
- `hyperframes check` → 0 errors. (first_frame_empty warning — expected for entrance-animated titles; info: no audio, expected)
- `hyperframes render --quality draft` → PASS. `engine-check.mp4`: 1280x720, 30fps, h264/yuv420p, 6.000s, 180 frames, captured via headless Chrome with hardware GPU, 22.6s wall time.
- Frame at t=4.5s extracted and visually verified: kicker/title/accent bar all render correctly, no artifacts. sha256 99163ef725a5d090bc2d6fc0d3a85d041d6513fbb52a767d23502daa10c975c9.

### Batch 2 — planned

- ElevenLabs live VO (batch 06 live) — pending operator key authorization.
- Linux VPS run of installer, audit script, suite — pending access to target VPS.
- HyperFrames on CPU-only profile (render concurrency and timing) — pending VPS.

| # | Test | Status | Evidence (artifact path) | Notes |
|---|---|---|---|---|
| 01 | Animated faceless short-form video | see Batch 1 | | |
| 02 | Professional motion graphics explainer | see Batch 1 | | |
| 03 | Promotional advertisement | see Batch 1 | | |
| 04 | Static promotional poster | see Batch 1 | | |
| 05 | Reference-driven style reproduction | see Batch 1 | | |
| 06 | Complete audio / VO / subtitle workflow | see Batch 1 | live VO requires operator ElevenLabs key |
| 07 | Interrupted production + successful resumption | see Batch 1 | | |
| 08 | Installer idempotency & failure reporting | not-executed | — | Linux-only |
| 09 | Environment audit script correctness | not-executed | — | Linux-only |
| 10 | Smoke test (render + QC battery) | see Batch 1 | | |

## Installer / dependency resolution

(pending)

## Orchestration & QA evidence

(pending)

## What was simulated vs. executed

(pending — filled per test with explicit labels)

## Sign-off rule

This report reaches "framework operational" status only when tests 01–07 and 10 have
executed PASS on a Linux target environment, or when the operator explicitly accepts
source-host validation as sufficient for v0.1.0 with limitations documented in
`KNOWN-LIMITATIONS.md`.