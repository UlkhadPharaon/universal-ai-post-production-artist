#!/usr/bin/env python3
"""Assemble the portable framework's skills/ tree from the source profile.

Copies ONLY the allow-listed, post-audit-approved skills. Everything else stays
behind (documented in documentation/CAPABILITY-INVENTORY.md).
Skips VCS noise, caches, node_modules. Reports sizes and any skip reasons.
"""
import os, shutil, json, sys

SRC = r"C:\Users\ulric\AppData\Local\hermes\profiles\jordan\skills"
DST = r"C:\Users\ulric\universal-ai-post-production-artist"
MAX_MB = 30  # any single skill larger than this is flagged & skipped by default

# (source relative path under SRC, destination under DST, note)
COPIES = [
    ("blender-render", "skills/blender-render", "headless Blender previews; portable"),
    ("blender-animation", "skills/blender-animation", "programmatic headless Blender animation; portable"),
    ("creative/motion-design", "skills/motion-design", "LottieFiles motion doctrine; MIT; portable"),
    ("creative/songwriting-and-ai-music", "skills/songwriting-and-ai-music", "songwriting craft + Suno prompting; portable"),
    ("huashu-video-check", "skills/huashu-video-check", "MrBeast-style title/thumbnail/hook CTA check; zh-language but portable"),
    ("motion-graphics", "skills/motion-graphics", "core HyperFrames motion-graphics skill; portable"),
    ("saas-animation", "skills/saas-animation", "storyboard-first SaaS/ad pipeline; portable"),
    # Orchestration & routing
    ("capability-orchestrator", "skills/capability-orchestrator", "ported as-is (CLI tooling + docs); registry defaults to active profile"),
    ("creative/motion-graphics-router", "skills/motion-graphics-router", "ported; scripts/storyboard.py + styles.py are stdlib+Pillow"),
    ("creative/kanban-video-orchestrator", "skills/kanban-video-orchestrator", "requires Hermes Kanban plugin on target; optional"),
    ("autonomous-ai-agents/dynamic-workflow", "skills/dynamic-workflow", "ported as doctrine"),
    ("agent-stack/skill-smith", "skills/skill-smith", "how to author/repair skills on the target"),
    # Motion doctrine
    ("creative/motion-director", "skills/motion-director", "ported; references ~200 motion templates; node tooling needs node+npx"),
    ("creative/word-locked-motion", "skills/word-locked-motion", "VO-locked motion doctrine"),
    ("motion-graphics-director", "skills/motion-graphics-director", "reference doctrine; optional"),
    ("seam-craft", "skills/seam-craft", "render-correctness at scene seams"),
    ("cut-the-curve", "skills/cut-the-curve", "edit seam technique catalogue"),
    ("fixing-motion-performance", "skills/fixing-motion-performance", "perf debugging for motion renders"),
    ("oversized-cursor", "skills/oversized-cursor", "cursor technique (HTML/JS)"),
    # HyperFrames engine family
    ("hyperframes", "skills/hyperframes", "upstream plugin copy; docs only (no need to reinstall plugin)"),
    ("hyperframes-core", "skills/hyperframes-core", ""),
    ("hyperframes-cli", "skills/hyperframes-cli", ""),
    ("hyperframes-animation", "skills/hyperframes-animation", ""),
    ("hyperframes-audio", "skills/hyperframes-audio", ""),
    ("hyperframes-creative", "skills/hyperframes-creative", ""),
    ("hyperframes-keyframes", "skills/hyperframes-keyframes", ""),
    ("hyperframes-registry", "skills/hyperframes-registry", ""),
    ("creative/hyperframes-production-patterns", "skills/hyperframes-production-patterns", ""),
    ("creative/hyperframes-render-recovery", "skills/hyperframes-render-recovery", "contains Windows-specific commands; adapt flags on Linux (see MANIFEST)"),
    ("general-video", "skills/general-video", "generic video-from-HTML pipeline"),
    ("remotion-to-hyperframes", "skills/remotion-to-hyperframes", "migration path from Remotion codebases"),
    ("creative/canvas", "skills/canvas", "canvas-based motion patterns"),
    ("creative/p5js", "skills/p5js", "p5.js generative sketches"),
    ("creative/webgl-generative-libraries", "skills/webgl-generative-libraries", "three.js/WebGL library guide"),
    # Reverse engineering / style
    ("reverse-engineer-video-style", "skills/reverse-engineer-video-style", "core Style DNA pipeline (python stdlib + Pillow)"),
    ("reverse-any-video", "skills/reverse-any-video", "uses reverse-engineer-video-style; matching structure"),
    ("style-sampling", "skills/style-sampling", "recreate a style as a new episode/asset"),
    ("creative/lemo-opuscar", "skills/lemo-opuscar", "optional; pulls external library from github on first use; docs bundled"),
    ("creative/huashu-motion", "skills/huashu-motion", "commercial motion-film method (docs)"),
    ("creative/huashu-art-motion", "skills/huashu-art-motion", "art-style motion recipes (docs)"),
    # Production pipeline family
    ("faceless-explainer", "skills/faceless-explainer", ""),
    ("creative/skylight", "skills/skylight", "9:16 podcast-clip pipeline"),
    ("papercut", "skills/papercut", "podcast→poster-style shorts; tuned defaults are author-specific but technique is portable"),
    ("lightbox", "skills/lightbox", "talking-head shorts; scripts portable"),
    ("talking-head-recut", "skills/talking-head-recut", ""),
    ("music-to-video", "skills/music-to-video", ""),
    ("product-launch-video", "skills/product-launch-video", ""),
    ("pr-to-video", "skills/pr-to-video", ""),
    ("changelog-video", "skills/changelog-video", ""),
    ("eclipse", "skills/eclipse", "black/white/red poster-short formula"),
    ("shortform/shortform-asset-sourcing", "skills/shortform-asset-sourcing", ""),
    ("shortform/shortform-direction", "skills/shortform-direction", ""),
    ("shortform/shortform-motion-system", "skills/shortform-motion-system", ""),
    ("shortform/shortform-reference-lab", "skills/shortform-reference-lab", ""),
    ("shortform/shortform-render-qc", "skills/shortform-render-qc", ""),
    ("shortform/shortform-storyboard", "skills/shortform-storyboard", ""),
    ("motion-carousels", "skills/motion-carousels", "social carousels"),
    ("carousel-kit", "skills/carousel-kit", "static carousel kit"),
    # Audio / VO / subtitles
    ("media/sound-design-stack", "skills/sound-design-stack", "SFX/mix doctrine; python tools"),
    ("media/stock-media-library", "skills/stock-media-library", "Pixabay/Unsplash/Coverr/Mixkit sourcing scripts (curl)"),
    ("media/subtitle-edit", "skills/subtitle-edit", "transcription workflow; on Linux prefer faster-whisper over Subtitle Edit (see MANIFEST)"),
    ("media/songsee", "skills/songsee", "audio analysis (spectrograms, BPM hints)"),
    ("media/video-overlay-design", "skills/video-overlay-design", "PIL overlays/lower-thirds"),
    ("media-use", "skills/media-use", "asset resolution for HyperFrames projects"),
    ("embedded-captions", "skills/embedded-captions", "caption embedding into existing video"),
    ("captions-overlay", "skills/captions-overlay", "caption styling overlays"),
    ("creative/ace-step-cloud", "skills/ace-step-cloud", "ACE-Step Cloud music generation (preferred music route)"),
    # QC / delivery
    ("creative/delivery-qc", "skills/delivery-qc", "master QC gates (loudness, true peak, black frames) — portable python"),
    ("creative/spot-revision-pipeline", "skills/spot-revision-pipeline", "post-approval revision loop; Resolve-specific steps need translation (see adapter doc)"),
    ("video-review-engine", "skills/video-review-engine", "frame-accurate review page builder (node)"),
    ("creative/av-production-spec", "skills/av-production-spec", "production spec authoring"),
    ("creative/background-removal", "skills/background-removal", "rembg-based cutouts"),
    ("creative/free-font-finder", "skills/free-font-finder", "font sourcing (python, portable)"),
    ("gpt-image", "skills/gpt-image", "image-gen via OpenAI API (needs OPENAI_API_KEY)"),
]

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".hyperframes", ".venv", ".venv-win"}
manifest_lines = []
total_bytes = 0
skipped = []

for src_rel, dst_rel, note in COPIES:
    src = os.path.join(SRC, src_rel)
    dst = os.path.join(DST, dst_rel)
    if not os.path.isdir(src):
        skipped.append((src_rel, "NOT FOUND in source profile"))
        continue
    size = 0
    for rootdir, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            try: size += os.path.getsize(os.path.join(rootdir, f))
            except OSError: pass
    if size > MAX_MB * 1024 * 1024:
        skipped.append((src_rel, f"too large ({size/1e6:.0f} MB) — copied only SKILL.md + scripts/"))
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns(*SKIP_DIRS, "reference*", "assets", "*.mp4", "*.png", "*.jpg"), dirs_exist_ok=True)
        size = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(dst) for f in fs)
    else:
        if os.path.exists(dst): shutil.rmtree(dst)
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns(*SKIP_DIRS))
    total_bytes += size
    manifest_lines.append(f"| `{dst_rel}` | `{src_rel}` | {size//1024} KB | {note or '—'} |")

# Discipline library (22 skills) — copy whole folder
disc_src = os.path.join(SRC, "creative", "creative-intelligence-disciplines")
disc_dst = os.path.join(DST, "skills", "disciplines")
if os.path.isdir(disc_dst): shutil.rmtree(disc_dst)
shutil.copytree(disc_src, disc_dst, ignore=shutil.ignore_patterns(*SKIP_DIRS))
dsize = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(disc_dst) for f in fs)
total_bytes += dsize
manifest_lines.append(f"| `skills/disciplines/` | `creative/creative-intelligence-disciplines` (22 skills) | {dsize//1024} KB | Layer-2 discipline library, verbatim |")

print(f"copied {len(manifest_lines)} skill bundles; {total_bytes/1e6:.1f} MB total")
for s in skipped:
    print("SKIPPED:", s)

manifest = "# Skills Manifest — what was ported and why\n\n"
manifest += "Source: Jordan profile skills (Studio Voix d'Or production library). Ported at build time by `scripts/build_framework.py`; do not edit copies by hand without noting it here.\n\n"
manifest += "Adaptation rules applied: (1) Windows-only paths/commands flagged, not silently rewritten — fix at install time or see per-row note; (2) node_modules/__pycache__/VCS excluded; (3) >30 MB bundles copied as docs+scripts only. License: MIT for framework code; upstream skill content © its authors, all bundled with attribution.\n\n"
manifest += "| Destination | Source | Size | Notes |\n|---|---|---|---|\n"
manifest += "\n".join(manifest_lines) + "\n"
manifest += """
## NOT ported (and why)
- `creative/photocraft` — Windows-only app suite (CLI/MCP), experimental; use PIL/headless-Chrome instead (see tool-adapters).
- `qwen3-tts`, `qwen3-tts-comfyui` — local GPU TTS; framework uses ElevenLabs cloud VO route by default; revisit for GPU VPS.
- `ace-step` (local ComfyUI) — too heavy for CPU VPS; `creative/ace-step-cloud` ported instead.
- `ace-music-mcp` — OAuth MCP route; add when operator authorizes ACE account.
- `creative/vo-*`/`svo-*` — Studio Voix d'Or client-specific; brand context never ships in the framework.
- Desktop NLE automation (davinci-resolve-*, creative/davinci-resolve-mcp, resolve-scripted-edit-pipeline) — methodology translated in `tool-adapters/compatibility-matrix.md`; code not included.
- `film-engine` — scripts not bundled upstream; environment-specific.
- Finance/security/productivity/smart-home/OS-specific skills — out of scope for a post-production framework.
- `.archive/*` — obsolete by definition; its one surviving runbook (davinci-resolve) was translated, not copied.
"""
open(os.path.join(DST, "skills", "MANIFEST.md"), "w", encoding="utf-8").write(manifest)
print("MANIFEST.md written")
