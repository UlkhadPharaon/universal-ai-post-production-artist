# Showcase — what this produces in practice

Real output from the studio (validated 2026-12), included here so you can judge
quality directly. Every piece below was built with the engines documented in this
repository (HyperFrames, ffmpeg, PhotoCraft/Blender-class 3D pipelines, the REA
style-reverse-engineering lab, and the motion-doctrine system).

> All assets © their respective clients/studio; shared for capability demonstration.
> Keep this repository private unless the owners clear public display.

## 1 · Before → After (source → directed result)

| | |
|---|---|
| ![Eclipse — raw to graded](composites/eclipse_raw_vs_graded.jpg) | **Eclipse style** — talking head → 9:16 graded, poster-grade frame with typography and accent motifs. |
| ![LightBox — raw to graded](composites/lightbox_raw_vs_graded.jpg) | **LightBox** — raw take → matte-cut head, word-locked type, film-grade finish. Built with the `lightbox` skill. |
| ![REA — reference to produced](composites/rea_reference_vs_pilot.jpg) | **REA reverse-engineering** — a reference video's Style DNA (rhythm, type, palette, motion) measured from the source, then an *original* pilot produced from it. Left: studied reference. Right: our frame from the pilot. |
| ![Poster — portrait to poster](composites/poster_source_vs_final.jpg) | **Poster pipeline** — single portrait → layered, art-directed event poster (type hierarchy, texture, grid). |

## 2 · Reverse engineering — the Style DNA pipeline

Reference studying is not "copying a video" — it is measuring it, then authoring new
work that speaks the same visual language. Artifacts from the REA Video lab:

- **Breakdown report** — shots, cuts, palette, motion, type: `reverse-engineering/rea-breakdown-report.md`
- **Storyboard of the analyzed reference** — `reverse-engineering/rea-breakdown-storyboard.jpg`
- **Style DNA (machine-readable)** — `reverse-engineering/style-dna.json` + `motion-dna-addendum.md`
- **Direction study** — two routes presented for approval: `reverse-engineering/direction-study-comparison.jpg`
- **Approval contact sheet** (per-shot stills for sign-off) — `reverse-engineering/approval-contact-sheet.jpg`
- **The produced pilot** (silent, 9:16, HyperFrames): `reverse-engineering/pilot_produced_from_style_dna.mp4`

## 3 · Posters & key visuals

| File | What it shows |
|---|---|
| `posters/gareth_lafia_poster.png` | Artist poster — custom lettering, textured ground, grid discipline |
| `posters/concert_direction_fork_AB.png` | Two art directions presented as a fork for client pick |
| `posters/la_faille_pilot.png` | Layered illustration build (paper → lettering → portrait → cracks → fibers) |
| `posters/poloxi_social_1080x1350.png` | Product/social key visual, 4:5 crop for feed |

## 4 · Motion graphics & infographics

- `infographics/chart-library-board.png` — the full animated chart system (bar, race, donut, line, gauge, KPI cards)
- `infographics/01-bar-social.mp4` — animated bar chart, social cut
- `infographics/09-gauge-internet.mp4` — animated gauge, data-viz motion
- `carousels/idrissa-carousel-contact-sheet.png` — 5-frame carousel, fully lettered & rendered

## 5 · Capability menu — what we can build next

Named, battle-tested pipelines in this framework (each is a skill, not a vibe):

| Lane | What you get | Style refs already in-house |
|---|---|---|
| Talking-head systems | word-locked type, mattes, matte-cut compositing | **LightBox**, **LightBox full-frame**, **Eclipse** (black/white/red poster cuts) |
| Podcast → social | 9:16 clips, bold type, SFX hits, J/L-cuts | **Papercut** (EP01 delivered), **Skylight** (PODCAST→9:16) |
| Style reproduction | measure any reference → Style DNA → new original work | **REA** pipeline (any genre: faceless, talking-head, kinetic type) |
| Documentary collage | paper/film collage, archival textures, narrated essays | SVO documentary package |
| Data storytelling | animated charts, KPI cards, gauges, map stories | infographics lab (10+ templates) |
| Carousels & social kits | 4:5/1:1 multi-frame kits from one design system | **Idrissa Ouedraogo** carousel, Carousel Kit |
| Posters & key visuals | layered, type-led posters from one portrait | Gareth Lafia series, Poloxi, Faille |
| Motion carousels | 3D/2D animated carousels | motion-carousels (world2d/world3d) |
| Music-driven video | beat-synced edits from a track | **music-to-video** (ACE-Step cloud) |
| Caption-native shorts | burned word-by-word captions, karaoke timing | **embedded-captions**, whisper/faster-whisper route |
| 3D / data-maps | broadcast-grade 3D map films | **carte-3D-broadcast** |
| Word-locked VO motion | type locked to voiceover frames | **word-locked-motion** |
| Huashu-style promo films | premium Chinese-market motion language | **huashu-motion** |

If a direction is not listed, the honest answer is: it can be *built* — the framework
exists so new styles are installed as skills after one pilot, not rewritten from zero.

## 6 · Evidence standards
Every artifact above was gated by the studio QC loop: contact sheets before approval,
ffprobe-spec verification, loudness/peak measurement on audio, and human sign-off.
Validation data for the pipeline itself lives in `../../documentation/validation-report.md`.