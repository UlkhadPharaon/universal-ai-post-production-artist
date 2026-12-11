---
name: capability-orchestrator
description: Central decision loop — turns any production brief into an execution plan using whatever engines the environment actually has.
---

# Capability Orchestrator

The central decision-making mechanism of this framework. For every production request
it decides WHAT to create, WITH WHAT, and HOW to verify — without hardcoding any
particular model, runtime, or application.

## Core principle: capability ≠ software

An "animated typography sequence" is a creative capability. HyperFrames, GSAP, Remotion,
or a Three.js scene are interchangeable technical implementations of it. Never couple a
creative requirement to one application. At execution time, ask: **which engine does
THIS environment actually have, and which best expresses this intent?**

## The decision loop

For every brief, run these 10 steps in order:

1. **Understand the creative brief.** Validate against `schemas/production-brief.schema.json`.
   Extract: content_type, objective, audience, platform, aspect ratio, duration,
   delivery spec, approval gates, constraints.
2. **Determine required capabilities.** List them as creative capabilities, not tools:
   e.g. {voiceover-fr, music-bed, kinetic-type, b-roll, captions, color-grade, sfx}.
3. **Discover available skills.** Enumerate the runtime's skill registry. Map each
   required capability to a Layer-2 specialized skill (see
   `core/creative-intelligence-layer2/SKILL.md` for the mapping table).
4. **Inspect tools and system resources.** Run or read `environment/audit_env.sh`
   results. Know: CPU cores, RAM, disk, GPU/VRAM (or none), browsers, ffmpeg, node,
   python, network egress, which API keys exist (names only).
5. **Select the production workflow.** Pick the category workflow from `workflows/`
   (short-form, explainer, ad, poster, documentary, podcast-clip...). A poster must not
   run the video pipeline.
6. **Resolve dependencies.** For each capability × engine pair, consult
   `tool-adapters/compatibility-matrix.md`. Classify: direct / config / alternative /
   remote / unsupported. Choose the best AVAILABLE path; if none, document the gap.
7. **Delegate when supported.** Independent research, asset sourcing, parallel renders
   → subagents. Keep creative decisions in the main session.
8. **Execute stages.** Follow the workflow stage machine. After every stage write
   production-status state (schemas/production-status.schema.json) — resumability is
   mandatory, not optional.
9. **Evaluate intermediate and final results.** Per `quality-assurance/QA-DOCTRINE.md`.
   Automated checks always; visual review when the runtime has vision; independent
   reviewer agent when available.
10. **Correct or reroute.** On failure: read the actual error, retry once with a fix,
    then switch engine/adapter per the compatibility matrix. Never loop blindly. Never
    fabricate a result.

## Engine selection heuristics (Linux, CPU-first)

| Creative intent | Primary engine | Fallbacks |
|---|---|---|
| Motion graphics / kinetic type / branded video | HyperFrames (HTML+GSAP → headless Chrome → MP4) | Remotion (if node+chrome OK), p5.js/canvas capture, ffmpeg filtergraph for simple cases |
| 3D / procedural | Blender headless (`blender -b`) | Three.js rendered in headless Chrome frame-stepper |
| Edit / assemble / transcode / QC | ffmpeg + ffprobe | — (never optional) |
| Voiceover | ElevenLabs API (primary) | local TTS if runtime provides one; never desktop-only apps |
| Music | ACE-Step Cloud API | stock library (licensed), silent delivery |
| Images / stills | FAL or Cloudflare Workers AI or remote ComfyUI | local SD only if GPU present |
| Subtitles / transcription | faster-whisper (pip, CPU OK) | whisper.cpp; word-level timestamps where supported |
| Poster / thumbnail | HTML→screenshot (headless Chrome) or PIL compositing | GIMP batch (rare) |
| Desktop NLE methodologies (Resolve/Premiere/AE) | — | translate the METHODOLOGY into ffmpeg/HyperFrames; see tool-adapters/desktop-nle-translations.md |

## Resource-aware execution profiles

- **CPU profile (default on VPS):** HyperFrames renders at target resolution with
  conservative concurrency (chromium workers = min(cores/2, 4)); ffmpeg x264 medium
  preset; no GPU filters. Expect ~real-time or slower for 1080p30 motion graphics.
- **GPU profile (optional):** NVENC encodes, CUDA whisper (faster-whisper), local
  diffusion. Only enable after `nvidia-smi` confirms VRAM ≥ what the task needs
  (state the requirement, never guess).
- **Remote profile:** heavy generation (music, image, video models) via APIs with keys
  in `.env`. Document per-call cost/latency assumptions.

## Failure & gap protocol

When a capability has NO available implementation:
1. State it plainly: "X cannot be produced in this environment because Y."
2. Propose the closest real alternative and its quality delta.
3. Record the gap in the project's status file and in
   `documentation/known-limitations.md` if structural.
Never claim equivalence you cannot demonstrate.

## Handoff in / handoff out

- IN: a brief JSON file (or native agent-to-agent message) matching
  `schemas/production-brief.schema.json`.
- OUT: deliverables + `schemas/delivery.schema.json` record with verified specs and QC
  evidence. Portable file-based and CLI interfaces work on every runtime; native
  orchestration (subagents, message passing) is used when available.