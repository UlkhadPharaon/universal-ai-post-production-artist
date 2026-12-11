---
name: huashu-motion
description: Generate commercial-grade launch films from a single sentence. The skill composes music, animates product stories, and supports point-to-screen editing. It ships 20 motion languages, 12 starter templates, 23 sound effects, 11 core music directions, and a score-first editing workflow. The agent can produce a 30-second MP4 or MOV, vertical or horizontal, with optional voice-over. Invoke by name when a brief asks for a launch film, product promo, explainer reel, or any "make my product move" request.
tags: [video, motion, music, explainer, launch]
categories: [creative]
---

# Huashu-Motion

## Install
```bash
npx skills add alchaincyf/huashu-motion
```
The upstream repo is `https://github.com/alchaincyf/huashu-motion`. Code and docs are MIT; bundled fonts and GSAP keep their own licenses.

## What this skill is for
It is the Hermes companion for making a launch film from one sentence. The agent reads the product, proposes three directions, writes the film, writes a score, renders it, then keeps the render editable frame by frame.

Use it when the user asks for:
- a product launch film or promo
- a 30-second reel from a product URL or brief
- a commercial-grade explainer where music and cuts must align
- a "point at the frame and change it" editing workflow

## Pipeline, end to end
1. Brief parsing: extract product, main action, language, desired length, references.
2. Direction generation: offer three visual and audio directions before rendering.
3. Score-first: write an ABC text score; every marker becomes a scene change.
4. Shot list: choose one of the 20 motion languages and one of the 12 templates.
5. Composition: build deterministic video-as-code markup with explicit clip timing.
6. Render: call the bundled renderer or ffmpeg; output MP4 by default.
7. Edit: comment on a frame; only that segment is rewritten; every version stays recoverable.
8. Deliver: silent by default, unless the user explicitly requests audio or a bed.

## Catalog
### 20 motion languages
| id | Says | Best for |
|---|---|---|
| cursor-demo | It works; here is how | Features, workflows, SaaS, AI apps |
| continuous-morph | One crafted system | Consumer apps, UI features, stings, loops |
| card-montage | Step by step, finished and real | Small-team product promos, consumer apps |
| kinetic-type | A claim with conviction | Slogans, lists, hooks, endings |
| modular-grid | Precise, engineered | Dev tools, infra, fintech, specs |
| data-story | Here is the evidence | Metrics, reports, milestones |
| mechanism | Why it works | AI/ML, algorithms, science |
| system-diagram | How parts connect | Infra, agents, pipelines |
| flat-world | Wonder, scale | Science, health, education |
| editorial-collage | It is real; look at this line | News, commentary, case studies |
| hand-drawn | Human, thinking aloud | Teaching, friendly brands, annotations |
| character | Emotion, personality | Stories, consumer, agents as actors |
| 3d-object | Tangible, premium | Hardware, logos, devices, maps to cities |
| generative-field | Intelligence, mood | Model launches, music, loops |
| liquid-glass | Premium consumer | iOS apps, photo/media |
| photo-led | The real world | Travel, food, fashion, ads |
| showreel | Range and mastery | Capability showcases, made-with films |
| retro-digital | Culture, edge | Dev culture, games, CLI tools |
| art-styles | Culture, delight | Showcases, unexpected directions |
| talking-head | A real person behind it | Founders, creators |

### 12 starter templates
| template | Use it when |
|---|---|
| blank | Empty page, product-demo continuity |
| finance-chart | Financial or metric claim |
| keynote-ui | Product keynote, stage presentation |
| kinetic-type | Typography-led launch |
| kurzgesagt | Flat explainer world |
| math-3b1b | Algorithm or mechanism reveal |
| object-3d | Three.js product object |
| storytime | Character-led comedy or story |
| talking-head | Founder or creator narration |
| ui-space | Interface shown in 3D space |
| vox-collage | Commentary, collage, editorial cut |
| whiteboard | Teaching, annotation, relationships |

### Music directions
warm-luminance, forward-motion, forward-drive, calm-tech, bright-step, grand-reveal, gentle-story, city-groove, focus-minimal, playful-spark, wide-horizon.

### Fixed assets in repo
- 23 sound effects
- 3 demo ABC scores
- demo films under `examples/`
- fonts and music templates

## Output contract
- Default file: `out.mp4`, H.264, silent audio track.
- Optional file: `out.mov` with alpha where the template supports it.
- Frame rate: 30 fps unless the brief asks otherwise.
- Resolution: 1080p maximum on this machine unless the user requests a proxy.
- Voice-over: optional Qwen3-TTS; do not add audio unless explicitly requested.
- Report the exact ffprobe block when delivering.

## Anti-slop rules inherited from this profile
- Silent delivery is a standing rule. Do not compose a bed unless the user asks for sound.
- Use the dark premium palette only when the brand asks for it. Otherwise derive colour from the product.
- No emoji in UI copy, no purple gradient on white, no "New" badges, no glow as decoration.
- Every cut must be motivated by the score or the message; no random transitions.