# universal-ai-post-production-artist

**A portable post-production intelligence framework.** It turns any capable AI agent —
on any machine, OS, model or hardware — into an autonomous audiovisual production
artist: brief in, finished deliverable out, with professional QC.

Version 0.1.0 — status: **validation in progress** (see `documentation/validation-report.md`).

## See it in action

Real work produced with these pipelines — previews below **play on loop right here**
(GIF; full-quality MP4s linked after each). Full gallery:
[`examples/showcase/`](examples/showcase/README.md).

| Eclipse — raw take → graded 9:16 poster cut | LightBox — raw take → matte-cut, word-locked, graded |
|---|---|
| ![Eclipse before/after loop](examples/showcase/previews/eclipse_raw_vs_graded.gif) | ![LightBox before/after loop](examples/showcase/previews/lightbox_raw_vs_graded.gif) |
| [▶ full video](examples/showcase/before-after/eclipse_raw_vs_graded.mp4) | [▶ full video](examples/showcase/before-after/lightbox_raw_vs_graded.mp4) |

| REA reverse-engineering — studied reference vs original pilot from its Style DNA | Papercut — podcast → 9:16 social clip |
|---|---|
| ![REA reference vs pilot loop](examples/showcase/previews/rea_reference_vs_pilot.gif) | ![Papercut EP01 loop](examples/showcase/previews/papercut_ep01.gif) |
| [▶ full video](examples/showcase/before-after/rea_reference_vs_pilot.mp4) | [▶ full video](examples/showcase/papercut/EP01_intro_papercut_9x16_preview.mp4) |

| Lemo Opuscar — code-directed film (Cellab) | REA pilot — produced from Style DNA |
|---|---|
| ![Lemo Cellab loop](examples/showcase/previews/lemo_cellab_explainer.gif) | ![REA pilot loop](examples/showcase/previews/rea_pilot_produced.gif) |
| [▶ full film](examples/showcase/lemo-opuscar/cellab-explainer-720p.mp4) | [▶ full pilot](examples/showcase/reverse-engineering/pilot_produced_from_style_dna.mp4) |

Also inside: [17 motion-graphics drafts](examples/showcase/motion-drafts/), [infographic style system (6 variants)](examples/showcase/infographics-v2/), [Huashu art-motion stills](examples/showcase/huashu-art-motion/), [posters & key visuals](examples/showcase/posters/) — all QC-gated, all reproducible.

## What it is

Not a bundle of tools. A three-layer creative operating system:

```
Layer 1 — Creative Intelligence      (software-independent judgment)
   audience psychology, visual storytelling, rhythm, composition, color,
   typography, cinematic language, attention, taste, brand consistency

Layer 2 — Specialized Production     (methodology per content category)
   short-form, faceless explainer, motion graphics, ads, documentaries,
   podcast clips, posters, carousels — each with workflow, failure modes,
   quality standards, decision criteria

Layer 3 — Production Execution       (adaptable technical layer)
   orchestrator maps creative intent → whatever engines THIS environment has:
   HyperFrames, ffmpeg, Blender headless, faster-whisper, remote APIs

+ Style Engine    — reference video → Style DNA → reproducible aesthetic spec
+ Onboarding      — business/brand context discovered from documents, persisted
+ Schemas         — machine-readable brief / status / revision / delivery handoffs
+ QA Doctrine     — automated + visual + human evidence classes, no fabricated QC
```

## Target environment

Headless Linux x86_64 VPS, **CPU-first** (GPU optional accelerator). No desktop NLE
required. Desktop-software methodologies (Resolve/Premiere/After Effects) are translated
into headless-compatible systems where possible; where quality cannot be matched, the
limitation is documented, not hidden.

## Quick start

```bash
# 1. Audit the machine
bash environment/audit_env.sh --json environment/audit_result.json

# 2. Install dependencies (idempotent, rerunnable)
bash installers/install.sh --profile cpu        # or --profile gpu / --profile minimal

# 3. Configure credentials (only what you own)
cp environment/.env.template .env && $EDITOR .env

# 4. Smoke test — proves render + QC work end to end
bash tests/smoke_test.sh

# 5. Bootstrap the receiving agent
#    Point your agent runtime at BOOTSTRAP.md. It reads the architecture,
#    loads creative intelligence, audits the environment, runs business
#    onboarding, and only then takes production briefs.
```

## Repository map

| Path | What |
|---|---|
| `BOOTSTRAP.md` | Receiving-agent onboarding sequence |
| `AGENTS.md` / `documentation/AGENT-OPERATING-RULES.md` | Operating rules |
| `core/capability-orchestrator/` | Central decision loop (brief → plan → engines → QC) |
| `core/creative-intelligence-layer1/` | Universal creative judgment |
| `core/creative-intelligence-layer2/` | Category-specific production intelligence |
| `core/layer3-production-studio/` | Execution-layer doctrine |
| `skills/` | Portable production skills (extracted, environment-adapted) |
| `style-engine/` | Reference analysis → Style DNA pipeline |
| `motion-direction/` | Motion doctrine, easing, choreography rules |
| `tool-adapters/` | Engine adapters + compatibility matrix + desktop-NLE translations |
| `production-engines/` | Engine setup guides (HyperFrames, ffmpeg, Blender, whisper) |
| `workflows/` | Universal 17-stage pipeline + category adaptations |
| `business-onboarding/` | Discovery-first onboarding + profile templates |
| `schemas/` | JSON schemas: brief, status, revision, delivery |
| `quality-assurance/` | QA doctrine, check batteries, rubrics |
| `templates/` | Project folder, status file, brief examples |
| `tests/` | Smoke test + validation suite |
| `examples/` | Smoke artifacts + validation suite |
| `examples/showcase/` | Before/after composites, REA reverse-engineering artifacts, posters, infographics, carousels — see its README |
| `documentation/` | Install guide, validation report, limitations, maintenance |
| `environment/` | Audit script + env templates |
| `installers/` | Reproducible installer |

## What is validated vs. designed

`manifest.yaml → runtime.validated` lists ONLY runtimes actually tested. Everything
else is a design target. `documentation/validation-report.md` records every test:
passed / failed / simulated / not-executed. No capability is certified by documentation
alone.

## Secrets & assets

Never bundled. Keys are referenced by NAME (`environment/.env.template`); operators
supply their own. The installer never prints or commits secrets.

`examples/showcase/` contains real client/brand assets produced by the studio
(posters, pilot videos, key visuals). Keep this repository **private** unless those
owners clear public display.

## License

MIT (framework code/docs). Third-party engines keep their own licenses — see LICENSE §third-party.