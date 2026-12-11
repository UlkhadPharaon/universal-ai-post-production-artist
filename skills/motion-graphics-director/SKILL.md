---
name: motion-graphics-director
description: Use for video and animation. Routes tasks to correct tools.
---

# Motion Graphics Director — Central Routing Skill

## When to Use
Load before ANY new motion graphics production task. Routes the request to the correct specialization and assembles a production plan from available skills.

**Trigger:** User asks to create, animate, design, or present anything visually — product films, explainers, data viz, robotics presentations, brand reveals.

## Standing aesthetic bar (this user)

Every piece is judged against these four, in this order. They are not optional polish — a piece that fails any of them reads as amateur to him and comes back.

1. **Depth.** Never ship a flat single-plane composition. Stack ≥4 parallax layers (far gradient, mid glow, grain, two sprocket/edge strips at different speeds) and move each at a different `yPercent` over the full duration, plus one near layer of small drifting particles. Depth is what separates "motion graphic" from "animated slide".
2. **Leading.** Display type needs `line-height ≥ 1.08`. Tight 0.9 leading on stacked caps makes lines read as one block and is the first thing he flags. Prefer 2 lines per card at a larger size over 3 cramped lines.
3. **Detail density.** Every scene carries a supporting animated element beyond the headline — chips that slide/snap, measure blocks that light in sequence, a VU meter that fills, words that fall away. One idea per scene, animated with a purpose.
4. **Pop.** Punch-in scale on entrances (1.3+), an accent bar, high-contrast outline numerals, deeper vignette. Frame 0 must already carry the title — an empty first frame is a dead thumbnail.

## VO-driven explainers (always-on rules)

When the brief ships a voice-over file, these override the brief's own numbers:

- **The VO is the clock; the brief's runtime is a pre-recording guess.** Transcribe the file, cut every beat to the real word timings, and state the new runtime and why it moved. Never time-stretch a read or rush a cut to hit a number written before anyone spoke.
- **Never fake the one thing the brief calls real.** If the brief says "show real hands, do not render a synthetic 3D hand" and the supplied capture has no usable hands, say so and offer the honest substitute (the product's own skeleton overlay, which is what v1 actually draws) — do not ship a rendered hand and hope. Flag the substitution for approval rather than deciding silently.
- **Audit supplied footage before building around it.** A "real demo capture" is often a full desktop recording with a third-party watermark, unrelated tabs and a call overlay. Extract frames and look before you plan a hero shot on it; the hands may be 120 px tall inside a webcam thumbnail.
- Full procedure (transcribe, beat-index maths, long-form guards, font mapping, SRT) lives in the `motion-director` skill as its `references/vo-driven-film.md`.

## Pitfalls

- **Skill creation via `skill_manage` requires description ≤ 57 characters.** Any longer triggers an explicit error (`Description is X chars`) that rolls back the entire batch. If the YAML `description:` field exceeds 57 characters, write the full SKILL.md to disk via `write_file` instead (`{skills_dir}/{skill-name}/SKILL.md`). This is a hard system limit.
- **`write_file` refuses to overwrite a file it has only seen through a paginated read.** After any `read_file` with `offset`/`limit`, a full-file rewrite fails `stale_write_blocked` and retrying unchanged loops. Either read the whole file in one call, patch surgically, or `rm` the file and write it fresh — do not retry the same write.
- **Never leave a backup `.html` inside the project directory.** A second root-level file carrying `data-composition-id` fails `check` with `multiple_root_compositions` (duplicate audio, ambiguous entry point). Move backups to `references/` or a sibling folder outside the rendered tree.
- **A deliberately overlapping decorative element needs `data-layout-ignore`, not a nudge.** Misregistration plates, falling chips crossing a footer, a burst behind a panel: the overlap is the design. `data-layout-allow-overflow` does *not* suppress `content_overlap` — only `data-layout-ignore` on that one element does. Scope it to the smallest node, because it also disables the text-clipping and cramped-container checks for that subtree.
- **Verify special glyphs at zoom, not on the contact sheet.** An `@` rendered through a fallback font came out as a lowercase `a` and was invisible at 340 px sheet scale. Crop the line at 2× (`crop=W:H:X:Y,scale=1520:-1`) and read it before shipping any handle, URL or accented string.

## Available Specializations

| Task Type | Primary Tool | Alternative |
|-----------|-------------|-------------|
| 2D Code Animation | HyperFrames + GSAP | Remotion |
| 3D Procedural | Three.js (inline) | Blender MCP |
| Complex 3D | Blender MCP (Eevee only) | — |
| Pixel VFX | Pixelfx library | ComfyUI generation |
| Audio Sync | Librosa analysis → GSAP timing | Manual beat counting |
| Character Animation | p5.js principles | Manim CE |
| Film Style | Lemo Opuscar styles | — |
| Product Films | Video ShotCraft recipes | hyperframes-production-patterns |
| QA/Review | Contact sheet + ffprobe | Browser review |

## Production Methodology (8 Stages)

### Stage 1: Discovery
Clarify objective, audience, platform, duration. Collect references via browser. Inspect actual apps running on localhost.

### Stage 2: Creative Direction
Define visual treatment: color palette (HEX), typography, animation language (easing curves), camera movement vocabulary.

### Stage 3: Script & Storyboard
Scene-by-scene breakdown: exact copy, timing, animation specs, transitions, audio cues, asset manifest.

### Stage 4: Asset Production
Capture screenshots via browser. Generate backgrounds via ComfyUI. Model via Blender MCP if needed. Prepare brand assets.

### Stage 5: Composition
Build in HyperFrames. Preview at proxy resolution (1280×720). Iterate. Final render (1920×1080, 30fps).

### Stage 6: Sound Design
Add voiceover (qwen3-tts). Layer SFX synced to beats (Librosa). Mix: -14 LUFS integrated, -1 dBFS peak.

### Stage 7: Quality Assurance
Generate contact sheet. Verify every frame. ffprobe check. Spot-check text readability at phone screen size.

### Stage 8: Delivery
Final MP4 + editable sources + asset manifest + production report. Vertical/square variants when platform requires.

## Hardware Strategy (RTX 3050 / 4GB VRAM)

- **2D/HyperFrames:** No VRAM concern — render via headless Chrome
- **Three.js scenes:** Keep < 100K triangles for smooth playback
- **Blender:** Eevee engine exclusively; Cycles only for single final shots
- **Rendering:** Proxy first (1280×720), final only after approval
- **Encoding:** NVENC H.264 always; never x264 software encode

## File Structure Convention

```
F:/JORDAN_MOTION_GRAPHICS_LAB/05_PROJECT_PRODUCTION_DOSSIERS/{PROJECT}/
├── 00_PROJECT_AUDIT.md through 11_REFERENCES_AND_LICENSES.md
├── references/  │  assets/  │  compositions/  │  renders/  │  qa/
```

## Vertical / social deliverables (9:16)

Full spec, safe-area numbers and the layer recipe → `references/vertical-reel-spec.md`.

- Assume 1080×1920, 30 fps, ~35–45 s for a 5-point list reel; H.264 + AAC, −18 LUFS integrated, true peak ≤ −1.2 dBFS.
- Keep reading text inside x∈[132, 948] and above y≈1440 — the bottom 25% is caption/UI on Reels, TikTok and Shorts.
- Music bed from ACE-Step cloud (never local on the 4 GB laptop): tag the prompt `<prompt>…</prompt><lyrics>[inst]</lyrics>` so the requested duration is authoritative.
- Ship a 3–6 s pilot of the hero moment and get approval before the full render — this user chooses the direction and validates a pilot, always.

## Skill Dependencies

- `hyperframes-core` — Composition contract
- `hyperframes-animation` — GSAP timelines, motion
- `hyperframes-cli` — lint, preview, render commands  
- `comfyui` — Generative backgrounds/assets
- `qwen3-tts` — Voiceover generation
- `davinci-resolve-mcp` — Multi-track editing (optional)
- `faceless-explainer` — Faceless explainer pattern
- `product-launch-video` — Product launch structure

## Render pitfalls lint does NOT catch (verified on HyperFrames 0.9.91)

Static `lint` catches transform conflicts, layout-property tweens, missing `data-start` and unresolved fonts. These eight were **silent** — the render succeeded and the output was wrong. Check them by extracting a frame and looking at it.

1. **Percentage heights in a flex parent.** `.fill{height:45%}` against `height:auto` resolves to **0** — bars vanish with no error. Give the parent an explicit `height:100%`.
2. **three.js light intensity is candela, not a 0–1 dial.** `SpotLight(…, 34, …)` with `decay 1.8` at ~5 units is near-black. Key ~90 + rim ~70 + ambient 0.55. Always render one test frame before committing.
3. **Metal needs an environment map.** `metalness:1` with no `scene.environment` renders as matte plastic. Use `PMREMGenerator` + `RoomEnvironment`. A flat horizontal face also needs a light above it or it stays a dead grey disc.
4. **Anything non-compositable disables fast capture.** The producer logs the reason: `fast capture falls back to screenshot capture: <reason>`. Seen on 0.9.91 for **`mix-blend-mode`** (a grain/overlay layer is the usual culprit) and on 0.7.x for **WebGL**. Both drop static-frame dedup and cost 2–4× render time. Budget for it, or move the grain into the encoder (FFmpeg `noise` filter) instead of a CSS blend layer.
5. **SVG label collisions are geometry, not typography.** Centre-anchored labels of width W at spacing S collide when W > S. Recompute label x from the *animated* (exploded) positions, use two-line labels, shorten to one word where needed.
6. **Annotation scale.** A 21 px label is fine fullscreen and illegible in a contact sheet. Verify the annotation layer at the size it will actually be read.
7. **End cards defined in CSS but never animated.** A `.end{opacity:0}` block with no timeline tween silently never appears. Grep every `opacity:0` and confirm a tween targets it.
8. **Foreground command cap.** Three sequential 1080p renders exceed a 600 s foreground limit — the third is cut mid-file. Batch with `background=true`, or one render per call, and `ffprobe` every output before trusting it.

Machine reality on the RTX 3050 laptop: 15.7 GB RAM but ~1.4 GB free, so **`--workers 1` is mandatory**; 1080p runs at ~40 s (2D) to ~90 s (3D) per 9 s of video.

## Severity model (what "done" means)

| Level | Meaning | Ship rule |
|---|---|---|
| **P0** | Broken — unreadable, clipped, black frames, wrong aspect, factually wrong claim | never ship |
| **P1** | Amateur — collision, dead frame, unbalanced composition, wrong easing | never ship |
| **P2** | Refinement — weak contact shadow, flat material, thin stroke | fix or document why |
| **P3** | Taste | optional |

Five gates, in order: **technical** (lint 0 errors, ffprobe matches spec) → **visual** (composition, type ≤2 families, accent used twice, one signature detail) → **animation** (every move motivated, easing chosen per move, accent beat deliberate, final frame composed) → **art direction** (one-sentence concept, survives the swap test, no anti-slop tell) → **reproducibility** (frame-identical re-render, assets local or pinned, licences recorded).

## The evidence loop

Render → extract 6–8 frames across the piece into a contact sheet → read it as a stranger → classify defects P0–P3 → fix only P0/P1 (no scope creep) → re-render → compare against the previous sheet, not memory. **Six of the eleven defects in this system's build were invisible to lint and were found only by looking at a frame.** A successful render is not a successful piece.

### When vision is unavailable, measure pixels — do not skip the check

If the vision tool is rate-limited or out of quota, the check is not optional and "I could not look" is not a delivery. Measure the frame with ffmpeg + a raw gray dump and assert the property numerically:

- **Nothing clipped at the frame edge** — count pixels darker than ~120 in the outer 5 px ring; it must be 0 (a sheet border that legitimately runs to the edge is the one exception, and it is a straight line, not text).
- **A label is whole, not truncated** — crop the band, scale 2×, take the ink column extent, and compare its width against the expected string width; a clipped word loses 30–50 % of its width. Confirm the right margin is non-zero.
- **A highlight follows the active item** — threshold the accent colour and print its x centroid per frame; the centroid must move monotonically across the sequence. A static baked highlight repeats the same centroid and is the tell.
- **Text sits inside its card** — ink bounding box per card region must not cross the card border.

State plainly in the handover that the check was numeric, not visual, and ask the user to eyeball the sheet — a measured pass is evidence, not a substitute for his taste.

## Local library (read the doc, not the memory)

Durable reference set at `C:\Users\ulric\motion-design-system\library\`. These are files, not auto-loaded skills — open the one you need:

| Need | Doc |
|---|---|
| Which tool for what, and what it can't do | `01-repository-audit.md` |
| Why one renderer, the composition contract | `02-architecture.md` |
| What is installed on this machine right now | `03-toolchain.md` |
| Skill definitions with quality bars | `04-skills.md` |
| Brief → production plan (signal table) | `05-skill-routing.md` |
| P0–P3 gates and the anti-slop list | `06-quality-control.md` |
| 14 real defects with cause and fix | `07-integration-issues.md` |
| Five worked demos with critique rounds | `08-demos.md` |

Working sources live in `projects/<name>/`; verified outputs in `renders/`; frame evidence in `qa/`.

## Quality Checklist

Before delivery:
- [ ] Text legible at smallest expected display size
- [ ] Easing consistent throughout (same curve family)
- [ ] Transitions serve narrative purpose
- [ ] Brand colors match exactly (HEX verified)
- [ ] No flickering/jitter on contact sheet
- [ ] Audio: VO above music, no clipping
- [ ] No element positioned by guesswork — every coordinate traceable to a grid
- [ ] Lint 0 errors; ffprobe confirms res, fps, codec, duration
- [ ] Frame-identical on a second render
- [ ] Every `opacity:0` in CSS has a matching tween
- [ ] Accent colour used at most twice per piece
