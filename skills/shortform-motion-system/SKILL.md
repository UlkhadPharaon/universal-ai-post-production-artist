---
name: shortform-motion-system
description: "Choreograph short-form motion, type and layered scenes."
version: 0.1.0
author: "Ulkhad Pharaon, Hermes Agent"
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [short-form, motion, typography, hyperframes, choreography]
    related_skills: [hyperframes-core, hyperframes-animation, motion-doctrine, hyperframes-cli]
---

# Short-Form Motion System Skill

Defines how an approved shot plan becomes a HyperFrames motion system: choreography, hierarchy, type scale, palette, depth, transitions, safe areas and evidence capture.

This skill does not reauthor the HyperFrames contract. Load `hyperframes-core` and `hyperframes-animation` before writing composition HTML.

## When to Use

- A storyboard is approved or structurally passed and motion must be designed.
- A shot needs a repeatable motion recipe rather than improvised effects.
- A composition must be checked for safe area, contrast, determinism and real render feasibility.

## Prerequisites

- `hyperframes-core` and `hyperframes-animation` loaded first.
- `shortform-storyboard` plan and stills available.
- Native Node/HyperFrames/Chrome/ffmpeg available on the machine.

## Procedure

1. **Read the shot contract.** For a visual-only revision, preserve the approved chronology, script, VO and music cues; branch or snapshot the editable project and preview before changing the visual system. A narrative chapter can hold several evolving compositions, not just one card.
2. **Extract a motion mechanism from the reference.** Scrub the actual video and inspect consecutive frames via `shortform-reference-lab`. Record what leads the eye, what occludes what, how objects move relative to the camera, and what inherits focus. Choose two to four supporting rules from `hyperframes-animation`; do not import an entire look to solve one motion beat.
3. **Build cinematic editorial shots asset-first.** Identify the independent elements needed for the action at each narration cue. Reuse, retrieve, draw or generate only those elements; do not batch-generate finished frames. Assemble substrate, paper, photographic cutouts, props, graphic shapes, native type, shadows and foreground occluders in the editor. Assign meaningful depth and animate objects independently so the viewer can see what changes beyond the camera move. Ground cultural identity in sourceable materials, architecture and objects; label reconstructed imagery at the point of use and do not invent documentary evidence.
4. **Choreograph a change in the composition.** For cinematic editorial work, route camera position, point of interest and roll as one continuous move; do not restart an ease at each beat. Let objects anticipate or follow the framing with different timing according to their material, and let typography become readable as the camera arrives. Before building adjoining spaces, specify the shared object, edge, or aperture and how the incoming space inherits its screen position, direction, and speed. Start the incoming movement before the outgoing one ends. If using an occluder, tie its material and path to the story and verify that it covers the scene switch without reading as a blank pause or repeated wipe. Do not use a generic dissolve. Alternate rich compositions with quiet holds. Give expressive text a hidden start, motivated entrance, fully readable hold, and animated exit that finishes hidden before the layer ends. Check the held and exit frames separately; do not mistake a planned mask in motion for missing or damaged text.
5. **Prove the smallest viable scene.** Render an internal excerpt covering a readable pose, action and handoff. For spatial work, show an actual near/far displacement difference and an independent object reveal; isolate depth groups at the same camera/time and inspect the encoded result. See [Multiplane editorial scenes](references/multiplane-editorial-scenes.md). Reject a moving poster, generic still-life, or a title overlay that must explain an unrelated image. For a requested chapter proof, deliver the actual animation, editable project and separate assets, exploded views, cue breakdown, and a candid comparison to the reference mechanisms before expanding.
6. **Check determinism and deliver evidence.** Seek from the host clock; use one paused timeline where applicable, no wall-clock or per-frame network, and preload assets and fonts. Review the rendered pilot at delivery speed and check transitions at half speed or frame by frame; when playback cannot be observed directly, report exactly what was inspected. Check motion before adding blur; a soft image is not evidence that a seam works. For an advanced camera revision, verify velocity through path knots and re-seek selected frames in a different order. Deliver an actual pilot when requested; retain explicit approval of one still per shot before any full render.

## Quality Gates

- Reading text remains inside the safe area.
- Motion serves the message, not decoration.
- Transitions preserve continuity and do not hide the next claim.
- A pause or contrast failure is a failure even if the render succeeds.

## Pitfalls

- **Never promise GPU power that does not exist.** RTX 3050 4 GB needs lighter compositions and pilot renders.
- **Do not tween a `.clip` with `display`/`visibility`.** The framework owns clip lifecycle.
- **Do not pair CSS transforms with GSAP on the same property.** Use `fromTo` or transform aliases.
- **Do not trust a successful render as creative proof.** Open decoded frames.
- **Do not add audio by default.** The standing delivery rule is silent unless explicitly requested.

## Verification

- `npx hyperframes check <project-dir>` passes with zero errors, and safe-area warnings are reviewed.
- `npx hyperframes snapshot` frames match the approved storyboard intent.
- The smallest viable render is probed for duration, fps, resolution, codec and audio presence or absence.
- Every motion change names the shot it belongs to. For a spatial pilot, deliver an animated test, representative decoded frames, and a same-camera depth diagnostic; compare against the earlier version and name the remaining gap to the reference.
