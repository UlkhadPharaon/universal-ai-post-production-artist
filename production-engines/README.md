# Production Engines — Setup & Usage Guides

One page per engine: what it does, how to install it headless on Linux, the exact
invocation patterns this framework uses, and its failure modes.

## ffmpeg / ffprobe — the invariant backbone

- Install: distro package (`apt install ffmpeg`) or static build from johnvansickle.com
  for a guaranteed-full-featured binary (libx264, libvmaf, fontconfig, harfbuzz).
- Framework uses: transcode, concat, loudness measure (`loudnorm=print_format=json`),
  peak measure (`astats`), blackdetect, contact sheets (`tile` filter), drawtext,
  segment extraction, sha256 manifests.
- Failure modes: missing fonts for drawtext (install `fontconfig` + fonts);
  SD-range tags leaking into HD files (check `pix_fmt`, `color_range`, `color_space`
  — re-tagging without conversion is forbidden); concat of mismatched timebases.

## HyperFrames — primary video-as-code engine

- Install: `npm install -g hyperframes` (Node ≥ 22). Renders HTML+CSS+GSAP compositions
  through headless Chrome into deterministic MP4/WebM frame sequences.
- Why primary: deterministic (same code → same frames), CPU-only friendly, scales from
  kinetic type to full motion-graphics pieces, no desktop software needed.
- Headless requirements on Linux: Chromium installed; in containers add no-sandbox
  flags; limit worker concurrency on small VPS (cores/2, max 4); ~1–2 GB RAM per
  1080p worker.
- Framework pattern: composition per shot or per scene → render segments → ffmpeg concat
  → finishing. Word-locked motion: drive GSAP timeline from the VO transcript's
  word timestamps.
- Version discipline: pin the version in `production-status.json` per project; upgrade
  only via the documented upgrade path (test one project before fleet-wide).
- Failure modes: Chrome OOM on small VPS (reduce concurrency/resolution), font
  loading races (wait for document.fonts.ready before capture), lazy-loaded text
  (must be visible in DOM before frame capture).

## Blender (headless) — optional 3D engine

- Install: distro package or official tarball; run with `blender -b -P script.py`.
- Framework uses: procedural 3D scenes, geometry-node data viz, alpha-channel renders
  (OpenEXR/ProRes 4444), camera-move studies.
- Failure modes: headless GPU context (fall back to CPU cycles), font paths,
  add-on dependencies not loaded in -b mode (load explicitly in the script).

## faster-whisper — transcription & subtitles (CPU OK)

- Install: `pip install faster-whisper`. Models: tiny/base/small (CPU-friendly);
  `small` recommended for French/English clarity on a 8-core VPS.
- Framework uses: word-level timestamps (`word_timestamps=True`), SRT/VTT export,
  speaker-free caption segmentation for burned-in or sidecar subtitles.
- Failure modes: long files without VAD (enable VAD), hallucinated text on silence
  (condition_on_previous_text=False), model download on first run (pre-warm in installer).

## Three.js / GSAP / p5.js — in-composition libraries

- Loaded inside HyperFrames compositions (CDN or vendored copies in the composition
  folder — vendor them for reproducible offline renders).
- GSAP: timeline-driven motion; the framework's motion doctrine (see
  `motion-direction/`) governs easing and choreography, not the library.

## Remote services (no local compute)

| Service | Route | Key name | Notes |
|---|---|---|---|
| Voiceover | ElevenLabs REST API | ELEVENLABS_API_KEY | primary; segmented generation per script line; normalize after |
| Music | ACE Music MCP (`mcp.acemusic.ai`, OAuth) — the legacy ACE-Step REST endpoint is retired (HTTP 410) | MCP auth (or legacy ACESTEP_API_KEY) | preferred over any local model; ~seconds per 30s of audio |
| Images | FAL / Cloudflare Workers AI / Replicate | FAL_KEY etc. | any one; record prompt + model per asset |
| Vision QC | your runtime's vision capability | — | VISUAL evidence class only |

All remote calls: timeout, retry once, then report the gap. Never print keys.