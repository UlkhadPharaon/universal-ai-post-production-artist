---
name: av-production-spec
description: "Use when writing or reviewing a film production spec."
version: 1.0.0
author: Jordan
license: MIT
metadata:
  hermes:
    tags: [film, commercial, storyboard, shot-list, camera, continuity, production-plan, review]
    related_skills: [hyperframes-core, hyperframes-cli, motion-doctrine, directeur-artistique, product-launch-video]
    category: creative
---

# Audiovisual Production Specification

Applies to any film, product commercial, motion piece or showreel that another studio must be able to produce without
asking questions: shot lists, camera continuity, product-fidelity rules, render-budget arithmetic, and the
fresh-context review gate. A document that reads well but cannot survive arithmetic is a pitch, not a spec.

## Non-negotiables

1. **Measure the machine before choosing the renderer.** Per-frame cost on the target hardware decides the
architecture, not taste. `references/blender-headless-benchmark.md`.
2. **Duration in both timecode and frames, and the shot durations must sum to the total.** Show the addition.
3. **A lens change at a shot boundary is a cut.** Declare it, or achieve framing by camera distance. Never write
"one continuous camera" while the focal lengths change — independent reviewers will falsify it on the arithmetic
(`references/camera-continuity-math.md`).
4. **One world constant per hero asset.** A logo that measures 0.29 m, 0.20 m and 0.30 m in three consecutive shots is
the same asset at three scales — derive every distance from one diameter instead.
5. **Fidelity beats spectacle.** For a real product, every on-screen string, number, page and control traces to an
inventory file, quoted exactly. Where the product ships no tagline, the film ships no tagline.
6. **Every gate is a command with an expected value.** "Looks premium", "smooth", "where supported" are not gates;
a broken deliverable passes them.
7. **Blockers go at the top of the document**, not in a risk table at the bottom. If a generator has no credential,
that is line one, not a footnote.
8. **State the honest schedule.** Sum the phases; if the total misses the ceiling, say by how many minutes and which
lever buys them back. This user optimises for a fast first cut — being 13 minutes over and saying so beats silently
degrading the film.

## Procedure

**0 · Settle the carrier facts first.** Duration, fps, raster, aspect, codec/profile, pixel format, audio rate,
loudness and true-peak ceiling, container. If the requester names a frame rate, that is the frame rate — do not plan
60 fps because it sounds better and then conform.

**1 · Audit the toolchain and the generator, with evidence.** Find the binary and version, and probe the credential of
any hosted model with one cheap authenticated call before designing a pipeline around it. A declared tool is not an
available tool. Classify every dependency: verified / available-with-limitations / not available / unknown.

**2 · Inspect the product as the source of truth.** Drive the real build in a browser, capture at 2x device pixel
ratio, and extract the visible copy from the DOM rather than from source or memory. Build a page inventory (purpose,
regions, statuses, exact strings) and a verified user-flow map of clicks that actually produce consequences. A click
whose result you did not observe cannot appear in the film.

**3 · Measure the brand asset, do not eyeball it.** `references/measure-brand-geometry.md`.

**4 · Write the shot list with the camera table.** One row per shot: frames, lens, distance in/out, motion, peak
screen velocity, cap check — plus objective, composition, subject, environment, light, material, animation with frame
numbers, transition, assets. `distance_out[n] = distance_in[n+1]` at every boundary that is not a declared cut.

**5 · Price the film in minutes.** Measure one real render, multiply by frames, add authoring, and compare with the
ceiling *before* promising anything. Segmented renders, pre-scaled layers and font proof belong in this budget.

**6 · Run the review in fresh contexts.** `references/fresh-context-review.md`. Reviewers judge the document, not the
pixels; frame quality is gated by the compositor's own `check`/`snapshot` tooling.

**7 · Verify every finding against the tree before it becomes work.** Children misread documents, and they read a
snapshot that may already be stale. Publish a "what the reviewers got wrong" section with the evidence.

**8 · Re-issue, then stop.** Write the correction as a new revision (V2, or a Revision-2 block at the top that
supersedes the body), not as scattered edits, and present with the recommendation and the open questions. Do not start
production until the owner says go.

## Camera and continuity law

Short form; the maths is in `references/camera-continuity-math.md`.

- Frame width at a distance: `W = 36·d/f` for a 36 mm-equivalent sensor; frame height `H = W·1080/1920`.
- Screen speed: `px/frame = (ΔW / W) · 1920 / frames`. Keep lateral travel under ~12 px/frame at 1080p or it strobes
at 30 fps.
- Angular speed: `°/frame = atan(travel/d) · 180/π / frames`. State the cap once and hold it in every document — a film
whose two governing documents disagree on the cap has no cap.
- Press → visible consequence must be **at least 4 frames**, or the interaction is invisible at 30 fps.
- Holds longer than ~12 frames with no informational change are dead time; put them at a seam or fill them with a beat.
- A 180° surface flip in fewer than ~40 frames strobes. Replace rotations with translations when the frame budget is
tight.

## Product-fidelity law

- Palette comes from the product's own tokens (`:root`, design system, logo files) — never invented, never a
dark-sci-fi restyle of a light clinical app.
- Numbers must cohere across shots; if a value appears twice it is identical, and it is the value the product shows.
- Do not imply a capability the product lacks: a scripted offline answer is not a live model, an advisory is not a
clearance, a prototype is not a medical device.
- Brand marks are vector/3D assets measured from the original, never re-typeset, never AI-generated.
- **Settle which artifact is canonical when a design hand-off and the live product disagree.** A
  supplied "editable SVG" is a redraw: canvas aspect, card widths and header extents routinely differ
  from the deployed build. Measure the live DOM, compare, and get the owner to name the authority
  before modelling — otherwise the film inherits the redraw's proportions while claiming to show the
  product.
- **A 3D reconstruction means geometry and real type; captures are the reference, not the texture.**
  When the film shows the product's own interface as a 3D object, rebuild the panels, cards and
  typography, and keep the screenshots as the authority for layout and copy. Texture-mapping a
  capture onto a quad is a compositor move — acceptable for a 2.5D piece, rejected as a reconstruction.
- **Flat vector motion graphics are not a substitute for liquid glass.** A CSS/SVG 2.5D build of a
  "physically convincing glass" brief reads as acrylic and is rejected on sight. Glass needs real
  transmission, thickness, and something behind the pane to refract.
- **Tier the glass by what is written on it.** Full transmission under body text drops labels to
  ~2:1 contrast and makes a live interface look disabled. Keep data surfaces near-opaque with a
  clear coat; reserve real glass for ambient panels and hero beats.

## Pitfalls

- **Do not gate the work on a sibling agent's knowledge transfer.** If the skill or plugin is on disk, read it and
proceed; a hand-off that stalls costs the session.
- **Do not write a spec for a renderer you have not timed.** "It should be fine" is how a 47 s/frame engine gets
scheduled for 900 frames.
- **A conform method is a decision, not an option list.** Pick one (usually frame duplication for slow camera moves),
write the cadence, and ban interpolation on any frame containing type or a cursor — it warps bevels and doubles
cursors.
- **Do not let an AI generator own the interface or the logo.** Generate environment, glass and camera; composite the
real UI from captures and the real mark from the 3D/vector asset.
- **Do not place a generation seam inside a continuous transformation.** Put seams on shot boundaries and inside slow
camera motion.
- **Hand-edited workflow JSON**: filter to nodes before submitting (`comfyui` pitfall 12).
- **Probe the one UNKNOWN dependency in phase zero**, not at 80 % completion with a budget-fatal fallback.

## References

| File | Read it for |
| --- | --- |
| `references/camera-continuity-math.md` | formulas, velocity caps, deriving distances from one world constant, the publishable camera table |
| `references/measure-brand-geometry.md` | rasterising an SVG to measure real proportions and colours; traced-vector caveats; authority order |
| `references/blender-headless-benchmark.md` | timing Cycles vs EEVEE on the target GPU; engine-id renames; PNG sequence instead of glTF/WebGL |
| `references/fresh-context-review.md` | the EGM-style loop on Hermes: one persona per subagent, custom standards, stale reads, consolidation |
