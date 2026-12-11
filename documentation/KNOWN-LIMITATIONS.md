# Known Limitations & Non-Transferred Capabilities

> Living document. Every entry states: what, why, and the closest real alternative.
> Nothing here may be "fixed" by claiming equivalence in documentation.

## Structural limitations of the target environment (headless Linux VPS, CPU-first)

1. **Desktop NLEs (DaVinci Resolve, Premiere Pro, After Effects, Fairlight):**
   unsupported (class 5). Their *methodologies* are translated (see
   `tool-adapters/compatibility-matrix.md` §desktop-NLE-translations), but interactive
   grading, multicam editing, and real-time playback cannot be reproduced. Quality
   delta: destructive-free interactive workflows become scripted, deterministic ones —
   arguably more reproducible, less exploratory.
2. **Heavy local generative models (local ACE-Step XL, local video diffusion, SDXL on
   low VRAM):** unsupported without GPU. Alternative: remote APIs (ACE-Step cloud,
   FAL/Cloudflare/Replicate). Quality delta: none if keys exist; hard block if not.
3. **Real-time 3D engines (Unreal, TouchDesigner):** unsupported headless. Blender
   headless covers procedural/rendered 3D; Three.js covers real-time-style visuals
   inside HyperFrames. Delta: no interactive UE sequences (cinematic camera studies
   must be pre-scripted, not piloted live).
4. **Desktop-only apps in the source environment (VoiceStudio TTS, Subtitle Edit,
   ArtCraft suite, PhotoCraft):** not transferable as software. Replaced by:
   ElevenLabs (VO), faster-whisper (transcription), PIL/headless-Chrome compositing
   (image work). Delta documented per replacement in the capability inventory.
5. **Machine-specific integrations (MCP servers bound to local Windows apps,
   localhost services):** environment-specific; the framework ships adapters and
   setup instructions, not the services themselves.

## Framework limitations (honest status at v0.1.0)

6. **Validation depth:** tests executed on the SOURCE machine (Windows, RTX 3050)
   approximate the Linux VPS target but are not identical. Linux-VPS-specific
   behaviors (package names, Chrome sandbox in containers, CPU-only throughput) are
   marked "simulated / not-executed" in the validation report until a real VPS run.
7. **Runtime compatibility:** only the primary runtime (Hermes) has a designed
   integration path; Claude Code / Codex / OpenClaw mappings are design targets until
   someone runs the validation suite there and updates `manifest.yaml`.
8. **Loudnorm/keyframes/LUT automation:** some source-project tooling (e.g. OpenFilm)
   had known gaps; the framework's audio finishing is ffmpeg-based two-pass loudnorm —
   verified, but no graphical waveform UI exists for human spot-checks beyond
   extracted measurements.
9. **Concurrent-render orchestration:** the workflow supports parallel stages via
   subagents when the runtime has delegation; on single-agent runtimes, stages are
   strictly serial (slower, same results).

## Non-transferred intelligence (deliberate exclusions)

10. Client-confidential assets, brand profiles, and project data of the source
    operator are NOT included (privacy/IP). The onboarding module rebuilds equivalent
    context for the receiving organization from its own documents.
11. API keys and credentials: excluded by policy, by construction.
12. Skills unrelated to post-production (finance, security ops, smart home, gaming,
    productivity suites, etc.) were audited and deliberately left out — they add
    weight without production value. The inventory document records this decision.