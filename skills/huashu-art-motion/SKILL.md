---
name: huashu-art-motion
description: Make paintings move. The skill ships 53 art-style recipe cards, 9 explainer-video grammars, 8 parameterized animation fragments, and a long-scroll skeleton where a character walks through one painting after another. It renders Canvas and SVG scenes into frame-accurate MP4 or MOV, vertical or alpha, and ships a QA plus delivery gate. Invoke it when the user asks for an art-style animation, a painting-in-motion explainer, a long-scroll music-video-style sequence, or a code-drawn art reference.
tags: [animation, art, video, code]
categories: [creative]
---

# Huashu-Art-Motion

## Install
```bash
npx skills add alchaincyf/huashu-art-motion
```
The upstream repo is `https://github.com/alchaincyf/huashu-art-motion`. Requires `uv`, `ffmpeg`, and Playwright Chromium:
```bash
uv run --with playwright playwright install chromium
```

## What this skill is for
It is the Hermes companion for art-style animation made entirely in code. Style cards define parameters, signature transitions, and current limits. Explanation grammars define how to teach. Fragments define reusable motion. The long-scroll skeleton defines how to carry a character through several painted worlds.

Use it when the user asks for:
- an animation in a named art style
- a painting that actually moves inside a single shot
- a person or character walking through art history
- a code-drawn explainer segment for a narration track
- a reference breakdown converted into a renderable spec

## Pipeline, end to end
1. Pick a style card or grammar from `references/风格配方/` and `references/`.
2. Set parameters: style id, tempo, palette, transition, fragment ids.
3. Render frames: `scripts/engine/render.py` rasterizes Canvas or SVG scenes into PNG frames.
4. Compose video: ffmpeg stitches frames into MP4 or MOV, vertical or horizontal, optional alpha.
5. Audit: `scripts/engine/render.py --audit`, `scripts/clip_lint.py`, `scripts/analyze/stress_clip.py`, `regress_clips.py`.
6. QA: `qa.py` checks stability, efficiency, motion, and flow, then a second agent reviews the clip.
7. Deliver: `deliver.py` runs the final gate and copies the render with a generated spec.
8. Optional red-line preview: `unslop` story video shows the before and after changes.

## Full style catalog
All files live under `references/风格配方/`. Research cards are anchored redrawings after named artworks, not the licensed artwork itself.

### Base styles
| id | Style |
|---|---|
| 01_cave | Cave painting |
| 02_egypt | Egyptian murals |
| 03_greek | Greek classical |
| 04_roman | Roman mosaic |
| 05_gothic | Gothic |
| 06_renaissance | Renaissance |
| 08_impressionism | Impressionism |
| 09_postimp | Post-impressionism |
| 10_nouveau | Art nouveau |
| 11_cubism | Cubism |
| 12_bauhaus | Bauhaus |
| 13_pop | Pop art |
| 14_8bit | 8-bit pixel |
| 15_raytrace | Ray-traced |
| 16_2026 | 2026 AI-native |
| 17_ink | Ink wash |
| 18_klimt | Klimt |
| 19_munch | Munch |
| 20_dunhuang | Dunhuang |
| 21_kusama | Kusama |
| 22_constructivism | Constructivism |
| 23_dali | Dalí |
| 24_hopper | Hopper |
| 25_ghibli | Ghibli |
| 26_vaporwave | Vaporwave |
| 27_kirby | Kirby |
| 28_monet | Monet |
| 29_seurat | Seurat |
| 30_matisse | Matisse |
| 31_haring | Haring |
| 32_rembrandt | Rembrandt |
| 33_rubberhose | Rubber-hose animation |
| 34_shadowpuppet | Shadow puppet |
| 35_shinkai | Shinkai |
| 36_picasso_blue | Picasso, blue period |

### Research styles
| id | Style |
|---|---|
| 37_rick_morty | Rick & Morty SVG |
| 38_giotto | Giotto |
| 39_piero | Piero della Francesca |
| 40_raphael | Raphael |
| 41_michelangelo | Michelangelo |
| 42_guardi | Guardi |
| 43_lorenzetti | Lorenzetti |
| 44_cortona | Cortona |
| 45_renoir | Renoir |
| 46_pissarro | Pissarro |
| 47_sisley | Sisley |
| 48_gauguin | Gauguin |
| 49_chagall | Chagall |
| 50_ma_yuan | Ma Yuan |
| 51_persian_miniature | Persian miniature |
| 52_south_park | South Park |
| 53_pixar | Pixar |
| 55_dunhuang | Dunhuang research |

## Nine explainer grammars
- Kurzgesagt: flat, no outline, scale traversal.
- Vox: cut-outs, red lines, highlighter.
- Whiteboard: pen-tip reveals relationships.
- Storytime: reaction close-ups and comedic pauses.
- Kinetic type: the main word slams in.
- 3Blue1Brown: one object morphs into the next.
- Keynote UI: light pools, glass cards, big numbers.
- Finance charts: axis, data, only one claim labeled.
- Presenter explainer: requires your own character assets.

## Additional components
- 8 parameterized animation fragments.
- Long-scroll skeleton with a walking character; 3 sample worlds are included.
- Code-driven music with BPM grid, instrument changes, and end-sequence SFX.
- Breakdown tool mapping reference animation to cuts, beat grid, and motion heat-map.

## Commands worth knowing
```bash
# Render the Post-impressionism scene as still frames
uv run --with playwright python scripts/engine/render.py --solo 09_postimp --stills 0.3 --out render/postimp

# Render a finance chart explainer fragment
uv run --with playwright python scripts/engine/render.py --spec scripts/engine/examples/t3_finance_chart.json --out finance-chart.mp4

# Run clip QA
uv run --with playwright python scripts/engine/qa.py --check finance-chart.mp4

# Run delivery gate
uv run --with playwright python scripts/engine/deliver.py --in finance-chart.mp4 --out release/
```

## Output contract
- Default file: MP4, H.264, silent audio track.
- Optional file: MOV with alpha when the renderer supports it.
- Frame rate: preserve the source spec; do not resample unless asked.
- Resolution: landscape, portrait, or fragment geometry as defined by chosen grammar.
- Report ffprobe duration, fps, resolution, and streams when delivering.
- Do not add audio unless explicitly requested.

## Anti-slop rules inherited from this profile
- All colour palettes must be derived from the selected style card, not default neon.
- No "AI glow", no purple gradient substitutes for a real palette, no emoji in on-screen text.
- Motion must keep elements inside the frame moving; static postcards with captions are a failed style.
- If a style card lists a shortcoming, mention it in the delivery notes rather than hiding it.
- Silent delivery is a standing rule. Only add code-generated music when the user asks for sound.