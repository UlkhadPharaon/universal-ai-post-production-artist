# Showcase — what this produces in practice

> 🌐 **Presentation site:** [`site/index.html`](../../site/index.html) — a self-contained
> presentation of this gallery (looping previews, hover-to-play videos, capability menu).
> Serve the repo root over HTTP and open `/site/` to view it.

Real output from the studio (validated 2026-12), so you can judge quality directly.
Every piece was built with the engines documented in this repository (HyperFrames,
ffmpeg, the REA style-reverse-engineering lab, and the motion-doctrine system).

> All assets © their respective clients/studio; shared for capability demonstration.
> Keep this repository private unless the owners clear public display.

## 1 · Before → After (looping previews below; full-quality videos linked)

Side-by-side — raw source on the left, finished result on the right. GIFs loop
inline on GitHub; MP4 links carry full quality + audio.

| Eclipse style | LightBox |
|---|---|
| ![Eclipse before/after](previews/eclipse_raw_vs_graded.gif) | ![LightBox before/after](previews/lightbox_raw_vs_graded.gif) |
| [`before-after/eclipse_raw_vs_graded.mp4`](before-after/eclipse_raw_vs_graded.mp4) — raw upright take → 9:16 graded poster cut with typography and accent motifs | [`before-after/lightbox_raw_vs_graded.mp4`](before-after/lightbox_raw_vs_graded.mp4) — raw take → matte-cut head, word-locked type, film-grade finish (the `lightbox` skill) |

| REA reverse-engineering | Lemo Opuscar film | REA pilot |
|---|---|---|
| ![REA reference vs pilot](previews/rea_reference_vs_pilot.gif) | ![Cellab explainer](previews/lemo_cellab_explainer.gif) | ![REA produced pilot](previews/rea_pilot_produced.gif) |
| [`before-after/rea_reference_vs_pilot.mp4`](before-after/rea_reference_vs_pilot.mp4) — studied reference (left) vs the *original* pilot produced from its measured Style DNA (right) | [`lemo-opuscar/cellab-explainer-720p.mp4`](lemo-opuscar/cellab-explainer-720p.mp4) — film directed entirely in code, word-locked to VO | [`reverse-engineering/pilot_produced_from_style_dna.mp4`](reverse-engineering/pilot_produced_from_style_dna.mp4) — silent 9:16 pilot, HyperFrames |

## 2 · Reverse engineering — the Style DNA pipeline

Reference studying is measuring, then authoring new work that speaks the same visual
language. Artifacts from the REA Video lab:

- **Breakdown report** — shots, cuts, palette, motion, type: `reverse-engineering/rea-breakdown-report.md`
- **Storyboard of the analyzed reference** — `reverse-engineering/rea-breakdown-storyboard.jpg`
- **Style DNA (machine-readable)** — `reverse-engineering/style-dna.json` + `motion-dna-addendum.md`
- **Direction study** — two routes presented for approval: `reverse-engineering/direction-study-comparison.jpg`
- **Approval contact sheet** (per-shot stills for sign-off) — `reverse-engineering/approval-contact-sheet.jpg`
- **The produced pilot** (silent, 9:16, HyperFrames): `reverse-engineering/pilot_produced_from_style_dna.mp4`

## 3 · Motion graphics drafts — the chart & data-viz library

17 motion studies from the premium-infographics system (HyperFrames compositions,
each a reusable template): counters, bars, lines, timers, maps, gauges, icons,
race charts, donuts, pies, ratios, stairs, app mockups, cadres, blocs, type.

Folder: [`motion-drafts/`](motion-drafts/) — `p1-counter` … `l3-type`.
Rendered full-quality system board: `infographics/chart-library-board.png`.

## 4 · Infographics — rendered style system (v2)

Six style variants of the same data story (bar + gauge), each a distinct editorial
voice, rendered at 10s: [`infographics-v2/`](infographics-v2/) — editorial,
monumental, signature × bar/gauge. Plus delivered v1 cuts:
`infographics/01-bar-social.mp4`, `infographics/09-gauge-internet.mp4`.

## 5 · Papercut — podcast → social clip

Full pipeline on a real podcast episode: transcription → word-locked cut → SFX band
→ 9:16 + 16:9 masters. Preview of the delivered EP01 intro:
[`papercut/EP01_intro_papercut_9x16_preview.mp4`](papercut/EP01_intro_papercut_9x16_preview.mp4)
(editor review page: `papercut/review_editor.html`).

## 6 · Huashu art-motion — paintings brought to life

Art-style motion recipes (53 styles in the skill; samples here): cave, greek,
gothic, renaissance, cubism, pop — stills from the style-lab renders plus the QC
contact sheet. Folder: [`huashu-art-motion/`](huashu-art-motion/).

## 7 · Lemo Opuscar — code-directed short film

The Cellab explainer: a film directed entirely in code (ipad-sketch style,
word-locked to VO), with treatment, storyboard and 720p master:
[`lemo-opuscar/`](lemo-opuscar/) — `cellab-explainer-720p.mp4`, `storyboard.jpg`,
`TREATMENT.md`.

## 8 · Posters & key visuals

| File | What it shows |
|---|---|
| `posters/gareth_lafia_poster.png` | Artist poster — custom lettering, textured ground, grid discipline |
| `posters/concert_direction_fork_AB.png` | Two art directions presented as a fork for client pick |
| `posters/la_faille_pilot.png` | Layered illustration build (paper → lettering → portrait → cracks → fibers) |
| `posters/poloxi_social_1080x1350.png` | Product/social key visual, 4:5 crop for feed |

## 9 · Carousels

`carousels/idrissa-carousel-contact-sheet.png` — 5-frame carousel, fully lettered & rendered.

## 10 · Capability menu — what we can build next

Named, battle-tested pipelines in this framework (each is a skill, not a vibe):

| Lane | What you get | Style refs already in-house |
|---|---|---|
| Talking-head systems | word-locked type, mattes, matte-cut compositing | **LightBox**, **Eclipse** (black/white/red poster cuts) |
| Podcast → social | 9:16 clips, bold type, SFX hits, J/L-cuts | **Papercut** (EP01 delivered), **Skylight** |
| Style reproduction | measure any reference → Style DNA → new original work | **REA** pipeline (any genre: faceless, talking-head, kinetic type) |
| Documentary collage | paper/film collage, archival textures, narrated essays | SVO documentary package |
| Data storytelling | animated charts, KPI cards, gauges, map stories | infographics lab (17 templates + v2 style system) |
| Carousels & social kits | multi-frame kits from one design system | Idrissa Ouedraogo carousel, Carousel Kit |
| Posters & key visuals | layered, type-led posters from one portrait | Gareth Lafia series, Poloxi, La Faille |
| Code-directed films | whole films authored in code, word-locked | **Lemo Opuscar** (Cellab delivered) |
| Art-motion | paintings animated in 53 art styles | **Huashu art-motion** |
| Music-driven video | beat-synced edits from a track | **music-to-video** (ACE-Step) |
| Caption-native shorts | burned word-by-word captions, karaoke timing | **embedded-captions**, faster-whisper route |
| 3D / data-maps | broadcast-grade 3D map films | **carte-3D-broadcast** |
| Word-locked VO motion | type locked to voiceover frames | **word-locked-motion** |

If a direction is not listed, the honest answer is: it can be *built* — the framework
installs new styles as skills after one pilot, not rewritten from zero.

## 11 · Evidence standards

Every artifact above passed the studio QC loop: contact sheets before approval,
ffprobe-spec verification, loudness/peak measurement on audio, human sign-off.
Pipeline validation data: `../../documentation/validation-report.md`.