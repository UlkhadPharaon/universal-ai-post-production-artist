# Skills Manifest — what was ported and why

Source: Jordan profile skills (Studio Voix d'Or production library). Ported at build time by `scripts/build_framework.py`; do not edit copies by hand without noting it here.

Adaptation rules applied: (1) Windows-only paths/commands flagged, not silently rewritten — fix at install time or see per-row note; (2) node_modules/__pycache__/VCS excluded; (3) >30 MB bundles copied as docs+scripts only. License: MIT for framework code; upstream skill content © its authors, all bundled with attribution.

| Destination | Source | Size | Notes |
|---|---|---|---|
| `skills/blender-render` | `blender-render` | 36 KB | headless Blender previews; portable |
| `skills/blender-animation` | `blender-animation` | 5 KB | programmatic headless Blender animation; portable |
| `skills/motion-design` | `creative/motion-design` | 62 KB | LottieFiles motion doctrine; MIT; portable |
| `skills/songwriting-and-ai-music` | `creative/songwriting-and-ai-music` | 10 KB | songwriting craft + Suno prompting; portable |
| `skills/huashu-video-check` | `huashu-video-check` | 11 KB | MrBeast-style title/thumbnail/hook CTA check; zh-language but portable |
| `skills/motion-graphics` | `motion-graphics` | 113 KB | core HyperFrames motion-graphics skill; portable |
| `skills/saas-animation` | `saas-animation` | 118 KB | storyboard-first SaaS/ad pipeline; portable |
| `skills/capability-orchestrator` | `capability-orchestrator` | 89 KB | ported as-is (CLI tooling + docs); registry defaults to active profile | NOTE: upstream CLI imports Hermes internals — use core/capability-orchestrator on non-Hermes runtimes |

| `skills/motion-graphics-router` | `creative/motion-graphics-router` | 48 KB | ported; scripts/storyboard.py + styles.py are stdlib+Pillow |
| `skills/kanban-video-orchestrator` | `creative/kanban-video-orchestrator` | 107 KB | requires Hermes Kanban plugin on target; optional |
| `skills/dynamic-workflow` | `autonomous-ai-agents/dynamic-workflow` | 10 KB | ported as doctrine |
| `skills/skill-smith` | `agent-stack/skill-smith` | 2 KB | how to author/repair skills on the target |
| `skills/motion-director` | `creative/motion-director` | 6233 KB | ported; references ~200 motion templates; node tooling needs node+npx |
| `skills/word-locked-motion` | `creative/word-locked-motion` | 4 KB | VO-locked motion doctrine |
| `skills/motion-graphics-director` | `motion-graphics-director` | 17 KB | reference doctrine; optional |
| `skills/seam-craft` | `seam-craft` | 4 KB | render-correctness at scene seams |
| `skills/cut-the-curve` | `cut-the-curve` | 28 KB | edit seam technique catalogue |
| `skills/fixing-motion-performance` | `fixing-motion-performance` | 4 KB | perf debugging for motion renders |
| `skills/oversized-cursor` | `oversized-cursor` | 6 KB | cursor technique (HTML/JS) |
| `skills/hyperframes` | `hyperframes` | 1152 KB | upstream plugin copy; docs only (no need to reinstall plugin) |
| `skills/hyperframes-core` | `hyperframes-core` | 100 KB | — |
| `skills/hyperframes-cli` | `hyperframes-cli` | 134 KB | — |
| `skills/hyperframes-animation` | `hyperframes-animation` | 1214 KB | — |
| `skills/hyperframes-audio` | `hyperframes-audio` | 100 KB | — |
| `skills/hyperframes-creative` | `hyperframes-creative` | 1179 KB | — |
| `skills/hyperframes-keyframes` | `hyperframes-keyframes` | 22 KB | — |
| `skills/hyperframes-registry` | `hyperframes-registry` | 83 KB | — |
| `skills/hyperframes-production-patterns` | `creative/hyperframes-production-patterns` | 188 KB | — |
| `skills/hyperframes-render-recovery` | `creative/hyperframes-render-recovery` | 7 KB | Windows temp-path commands; Linux equivalents: pgrep chrome-headless-shell, /tmp, free -m; slice+concat recovery doctrine portable |
| `skills/general-video` | `general-video` | 35 KB | generic video-from-HTML pipeline |
| `skills/remotion-to-hyperframes` | `remotion-to-hyperframes` | 164 KB | migration path from Remotion codebases |
| `skills/canvas` | `creative/canvas` | 14512 KB | canvas-based motion patterns |
| `skills/p5js` | `creative/p5js` | 166 KB | p5.js generative sketches |
| `skills/webgl-generative-libraries` | `creative/webgl-generative-libraries` | 11 KB | three.js/WebGL library guide |
| `skills/reverse-engineer-video-style` | `reverse-engineer-video-style` | 112 KB | core Style DNA pipeline (python stdlib + Pillow) |
| `skills/reverse-any-video` | `reverse-any-video` | 23 KB | uses reverse-engineer-video-style; matching structure |
| `skills/style-sampling` | `style-sampling` | 16 KB | recreate a style as a new episode/asset |
| `skills/lemo-opuscar` | `creative/lemo-opuscar` | 49 KB | optional; pulls external library from github on first use; docs bundled |
| `skills/huashu-motion` | `creative/huashu-motion` | 5 KB | commercial motion-film method (docs) |
| `skills/huashu-art-motion` | `creative/huashu-art-motion` | 6 KB | art-style motion recipes (docs) |
| `skills/faceless-explainer` | `faceless-explainer` | 285 KB | — |
| `skills/skylight` | `creative/skylight` | 2067 KB | 9:16 podcast-clip pipeline |
| `skills/papercut` | `papercut` | 3239 KB | podcast→poster-style shorts; tuned defaults are author-specific but technique is portable |
| `skills/lightbox` | `lightbox` | 3231 KB | talking-head shorts; scripts portable |
| `skills/talking-head-recut` | `talking-head-recut` | 508 KB | — |
| `skills/music-to-video` | `music-to-video` | 6080 KB | — |
| `skills/product-launch-video` | `product-launch-video` | 339 KB | — |
| `skills/pr-to-video` | `pr-to-video` | 357 KB | — |
| `skills/changelog-video` | `changelog-video` | 519 KB | — |
| `skills/eclipse` | `eclipse` | 5604 KB | black/white/red poster-short formula |
| `skills/shortform-asset-sourcing` | `shortform/shortform-asset-sourcing` | 4 KB | — |
| `skills/shortform-direction` | `shortform/shortform-direction` | 5 KB | — |
| `skills/shortform-motion-system` | `shortform/shortform-motion-system` | 14 KB | — |
| `skills/shortform-reference-lab` | `shortform/shortform-reference-lab` | 11 KB | — |
| `skills/shortform-render-qc` | `shortform/shortform-render-qc` | 6 KB | — |
| `skills/shortform-storyboard` | `shortform/shortform-storyboard` | 5 KB | — |
| `skills/motion-carousels` | `motion-carousels` | 16116 KB | social carousels |
| `skills/carousel-kit` | `carousel-kit` | 13 KB | static carousel kit |
| `skills/sound-design-stack` | `media/sound-design-stack` | 16 KB | SFX/mix doctrine portable; backend trio (sons-openverse/real-sfx/earshot) NOT bundled; LavaSR recipe portable |
| `skills/stock-media-library` | `media/stock-media-library` | 32 KB | Pixabay/Unsplash/Coverr/Mixkit sourcing scripts (curl) |
| `skills/subtitle-edit` | `media/subtitle-edit` | 16 KB | transcription workflow; on Linux prefer faster-whisper over Subtitle Edit (see MANIFEST) |
| `skills/songsee` | `media/songsee` | 2 KB | audio analysis (spectrograms, BPM hints) |
| `skills/video-overlay-design` | `media/video-overlay-design` | 25 KB | PIL overlays/lower-thirds |
| `skills/media-use` | `media-use` | 2036 KB | asset resolution for HyperFrames projects |
| `skills/embedded-captions` | `embedded-captions` | 3419 KB | caption embedding into existing video |
| `skills/captions-overlay` | `captions-overlay` | 5 KB | caption styling overlays |
| `skills/ace-step-cloud` | `creative/ace-step-cloud` | 26 KB | ACE-Step Cloud music generation (docs for ACE Music MCP OAuth route; REST retired 410; scripts/acemusic.py is dead upstream) |
| `skills/delivery-qc` | `creative/delivery-qc` | 31 KB | master QC gates (loudness, true peak, black frames) — portable python |
| `skills/spot-revision-pipeline` | `creative/spot-revision-pipeline` | 5 KB | post-approval revision loop; Resolve-specific steps need translation (see adapter doc) |
| `skills/video-review-engine` | `video-review-engine` | 4 KB | frame-accurate review page builder (node) |
| `skills/av-production-spec` | `creative/av-production-spec` | 25 KB | production spec authoring |
| `skills/background-removal` | `creative/background-removal` | 17 KB | rembg-based cutouts |
| `skills/free-font-finder` | `creative/free-font-finder` | 22 KB | font sourcing (python, portable) |
| `skills/gpt-image` | `gpt-image` | 278 KB | image-gen via OpenAI API (needs OPENAI_API_KEY) |
| `skills/disciplines/` | `creative/creative-intelligence-disciplines` (22 skills) | 86 KB | Layer-2 discipline library, verbatim |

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