---
description: Use to pick the right discipline skill for a creative brief.
name: creative-intelligence-disciplines
version: 1.0.0
author: jordan
license: MIT
metadata:
  hermes:
    tags: [disciplines, skills-index, routing, creative, layer2]
    related_skills: [creative-intelligence-layer1, creative-intelligence-layer2, layer3-production-studio]
---

# Creative Intelligence — Discipline Skills Index

## When to Use
Use when a brief names a deliverable (a Reel, a poster, a documentary, a podcast, an ad) and you
need the discipline-specific skill that turns it into a **direction**. These skills are
software-independent: they produce shot lists, pacing, palette, type scale and a deliverable spec.
They never name a tool.

Canonical source: `F:\AI-POST-PRODUCTION-LAB\04_SKILL_DEVELOPMENT\CREATIVE_INTELLIGENCE_SKILLS\`
(registered copies under `skills/creative/creative-intelligence-disciplines/`).

Do not use: to pick a tool or render a file — that is `layer3-production-studio`.

---

## Routing table

| If the brief asks for… | Load this skill |
|---|---|
| Instagram Reel / TikTok / YouTube Short | `short-form-creative-core` |
| Long-form YouTube video | `long-form-video-and-youtube` |
| Documentary (faceless or narrated) | `faceless-documentary` |
| Cinematic sequence / brand film | `cinematic-storytelling` |
| Talking-head / personal brand | `talking-head-personal-brand` |
| Podcast or interview | `podcast-interview` |
| Tutorial / explainer / educational | `educational-explainer` |
| Entertainment / comedy | `entertainment-comedy` |
| News / commentary | `news-and-commentary` |
| Poster / social graphic / promo | `graphic-design-and-posters` |
| Photography / lighting / shoot | `photography-and-lighting` |
| Retouching / compositing / matte | `photo-retouching-and-compositing` |
| Motion design / VFX direction | `motion-design-and-vfx-direction` |
| Audio / sound / music / voice | `audio-and-sound-storytelling` |
| Ad campaign / direct response | `advertising-and-campaign-strategy`, `direct-response-ads` |
| Brand identity / art direction | `brand-identity-and-art-direction` |
| Product story / launch | `product-storytelling` |
| Concept art / illustrative | `digital-art-and-concept-design` |
| Any brief, unclear scope | `universal-creative-core` |

## The rule of one
A brief gets **ONE dominant discipline** plus supporting disciplines, locked to **one unified
aesthetic system** (palette, typography voice, lighting philosophy, tonal posture). If two skills
disagree, arbitrate with `creative-intelligence-layer2` — do not blend two directions.

## Handoff
Each discipline skill ends in a deliverable spec. Pass that spec to
`layer3-production-studio` as brief JSON (`canvas`, `duration_s`, `silent`, `palette`, `title`,
`subtitle`, `sections`, `out`). Layer 1 (`creative-intelligence-layer1`) judges the finished work.
