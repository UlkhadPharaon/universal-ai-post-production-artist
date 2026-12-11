# Changelog

All notable changes to this framework are documented here.
Format based on Keep a Changelog; versions follow SemVer.

## [0.1.0] — 2026-12-11

### Added
- Full framework tree: `core/` (orchestrator, L1/L2 creative intelligence, L3 execution),
  `motion-direction/`, `skills/` (68 ported bundles + 22-discipline library, see
  `skills/MANIFEST.md`), `style-engine/`, `tool-adapters/` (compatibility matrix + ffmpeg adapter),
  `production-engines/`, `workflows/`, `business-onboarding/`, `schemas/`, `quality-assurance/`,
  `templates/`, `examples/`, `tests/`.
- Bootstrap chain: `BOOTSTRAP.md` → environment audit → installer → smoke test → business
  onboarding → first brief.
- Validation suite: 7 tests (`tests/validation-suite/run_validation.sh`) + HyperFrames
  engine smoke render (`tests/validation-suite/hf-engine-check/`).
- Dependency/compatibility report, capability inventory (417 skills scanned; 98 ported,
  319 excluded with reasons), maintenance guide, known-limitations register.
- Triple-audit pass (orchestration L1–3, engines/style-engine, audio/QC): Node floor corrected
  to ≥22, ACE-Step REST→MCP/OAuth correction, `motion-direction/` path fix in `cut-the-curve`,
  motion-director port note; findings folded into DEPENDENCY-REPORT.md §7.

### Validation status (honest)
- PASS: test 01–05, 07, smoke test (6/6), HyperFrames end-to-end render + ffprobe + frame inspection.
- SIMULATED: test 06 (VO route wired; live ElevenLabs call pending operator key).
- NOT EXECUTED: Linux VPS run of installer/audit, live VO, long-form (>10 min) timelines.
- Authoring host: Windows 11 / RTX 3050 — NOT the target Linux VPS; treat Linux behavior as design + static review until a VPS run lands (see validation-report.md).

### Known gaps
- WS: no automated visual diff in CI; QC is ffprobe-metrics + frame extraction + human review.
- ElevenLabs voice selection is operator-configured, not pre-seeded.
- `skills/capability-orchestrator` ships upstream Python registry tooling; the documented
  decision loop in `core/capability-orchestrator` does not depend on it.

## [Unreleased]
- Showcase upgrade (2026-12-11): before/after now real side-by-side VIDEOS (Eclipse, LightBox, REA) replacing still composites; poster-pipeline composite removed per owner request; added motion-drafts library (17 studies), infographics-v2 style renders, Papercut EP01 preview, Huashu art-motion stills, Lemo Opuscar (Cellab) film package; root README reworked around video proof.
- README playability (2026-12-11): looping GIF previews embedded in root + showcase READMEs (GitHub strips <video> tags; GIFs autoplay inline); infographics-v2 MP4s downscaled 4K→1080p so GitHub's file preview renders them (owner hit "can't show files that are this big" on the 4K set).
- Target: Linux VPS validation run; promote 0.1.x → 0.2.0 after installer + audit script executed on target.