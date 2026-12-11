---
name: creative-intelligence-layer2
description: Pick and arbitrate the creative disciplines for a brief. The software-independent 'what it looks like' layer.
version: 1.0.0
license: MIT
---

# Creative Intelligence — Layer 2 (What it looks like)

Use AFTER Layer 1 has produced a direction and BEFORE any brief reaches execution.
Layer 2 decides what the work looks and feels like inside a discipline, and which
discipline leads when a brief spans several.

Do not use: to decide objective, message or brand spine (Layer 1). To pick a tool or
render a file (Layer 3 / orchestrator).

## The 4-Step Arbitration Protocol (the core of Layer 2)

Real briefs rarely stay in one silo. When several fields are active:

1. **Identify all active disciplines.** Map which own *strategy*, *image creation/capture*,
   *layout/type*, *temporal flow/editing*, *motion*, and *sound*.
2. **Assign ONE dominant lead discipline.** One discipline sets the primary **container
   and success criteria** — for a poster, Graphic Design leads composition and
   legibility; for a product launch film, Advertising + Video Production lead narrative
   persuasion.
3. **Lock ONE shared aesthetic spine** (the cross-medium guardrail). Every contributor
   obeys **one** palette, typography voice, lighting philosophy and tonal posture.
   Never let photography look gritty-documentary while motion overlays look glossy-neon.
4. **Resolve conflicts explicitly.** When two disciplines pull in opposite directions,
   prioritise the **primary viewing context and the business objective** — not the
   loudest discipline.

## Discipline routing table

| Brief asks for… | Load discipline |
|---|---|
| Instagram Reel / TikTok / Short | `short-form-creative-core` |
| Long-form YouTube | `long-form-video-and-youtube` |
| Documentary (faceless/narrated) | `faceless-documentary` |
| Cinematic sequence / brand film | `cinematic-storytelling` |
| Talking-head / personal brand | `talking-head-personal-brand` |
| Podcast or interview | `podcast-interview` |
| Tutorial / explainer / education | `educational-explainer` |
| Entertainment / comedy | `entertainment-comedy` |
| News / commentary | `news-and-commentary` |
| Poster / social graphic / promo | `graphic-design-and-posters` |
| Photography / lighting / shoot | `photography-and-lighting` |
| Retouching / compositing | `photo-retouching-and-compositing` |
| Motion design / VFX direction | `motion-design-and-vfx-direction` |
| Audio / sound / music / voice | `audio-and-sound-storytelling` |
| Ad campaign / direct response | `advertising-and-campaign-strategy`, `direct-response-ads` |
| Brand identity / art direction | `brand-identity-and-art-direction` |
| Product story / launch | `product-storytelling` |
| Concept art / illustration | `digital-art-and-concept-design` |
| Any brief, unclear scope | `universal-creative-core` |
| Software UI / web / dashboards | (out of scope for this framework — use `universal-creative-core`) |

Discipline skills live in `skills/disciplines/<name>/SKILL.md` — software-independent,
each ends in a deliverable spec.

## Proven integration blueprints

| Assignment | Lead discipline | Supporting | Shared guardrail |
|---|---|---|---|
| Commercial product ad (video) | Advertising + Video | Photo, Design, Motion, Audio | Grade matches packaging; motion amplifies product hero, never competes |
| Cinematic YouTube documentary (20 min) | Video long-form | Audio, Design (maps/cards), Motion, Photo (archival) | Narrative clock governs cut speed; archival typography unified |
| Promotional poster | Graphic Design | Advertising, Photo/Art, Retouch | Photography leaves deliberate negative space for Tier-1 type |
| Editorial portrait retouching | Photo Editing | Photography, Layer 1 perception/colour | Preserve natural pores/bone geometry; micro-D&B without identity drift |
| Multi-channel brand campaign | Art Direction + Strategy | Design, Photo, Video, Audio | 3–4 distinctive brand assets identical across every touchpoint |

## The 5-level mastery progression

1. **Copy** — reproduce an existing work closely.
2. **Understand** — explain why every choice works.
3. **Adapt** — apply the principles to a new brief.
4. **Create** — originate work from an empty page.
5. **Arbitrate** — govern several disciplines and resolve their conflicts.

A brief executes at level 4 minimum; multi-discipline briefs require level 5.

## Boundary rule

Layer 2 produces a **creative plan** (structure, palette, type scale, shot list,
deliverable spec). It stays **software-independent**. The moment a decision becomes
"which button", it belongs to Layer 3. If Layer 2 output names a tool, convert it to a
requirement instead.

## Downstream
The plan goes to Layer 3 (`core/layer3-production-studio`), which consumes it as a brief
JSON: `{canvas, duration_s, silent, palette, title, subtitle, sections, out}` — see
`schemas/production-brief.schema.json` for the fuller form. If a creative field is
missing, Layer 3 stops and asks — it never invents palette or duration.