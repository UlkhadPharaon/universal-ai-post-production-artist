---
name: motion-design-and-vfx-direction
description: Choreograph kinetic type, animation timing, and effects.
version: 3.0.0
author: AI Post-Production Lab, Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [motion-design, animation, kinetic-type, vfx, timing]
    related_skills: [universal-creative-core, cinematography-and-film-editing, graphic-design-and-posters, audio-and-sound-storytelling, educational-explainer]
---

# Motion Design & Visual Effects Direction

Direct **2D/3D motion graphics, kinetic typography, animated diagrams, transitions, and narrative/invisible VFX** using **the 12 Principles of Animation, Staging, Cognitive Load rules, and unified motion language** (`DISCIPLINES/06-motion-design-and-visual-effects.md`).

## When to Use
- Deciding *what deserves motion* and *what must stay still* in explainers, brand films, title sequences, UI demos, and commercials.
- Specifying motion physics, kinetic typography pacing, motivated transitions, or VFX integration principles (software-independent).
- Don't use for: Layer 3 After Effects expressions, Remotion JSX, or Hyperframes rendering syntax.

## 1. Motion Purpose & Restraint Filter
Every animated element steals involuntary orienting attention (`CORE/01`). Animate **only** when motion:
1. Clarifies causality, process, or change over time (node pipelines, curves, timelines, before/after wipes).
2. Directs eye-trace cleanly across spatial relationships.
3. Expresses emotional rhythm or tactile craft (`2.5D` paper collage, subtle light drift).
- **Hold Still Override**: Hold dense multi-variable charts `3.5–5.0s` motionless after arrival; hold emotional human close-ups with zero floating graphics.

## 2. Applying Animation Physics & Unified Motion Language
1. **Lock 1 Motion Physics System**: E.g., *Crisp Editorial Ease-Out (zero bounce)* vs. *Tactile 12fps Stop-Motion* vs. *Snappy Spring Pop*. Never mix cartoon overshoot with solemn luxury fades.
2. **Staging & Stagger (`Common Fate`)**: Separate focal arrival from supporting labels by `50–200ms`; never animate 4 unrelated widgets identically.
3. **Timing Expresses Weight**: `150–250ms` snaps = precision/tech/comedy; `800–2000ms` drifts = scale/elegance/gravity.
4. **Motivated Transitions**: Bridge scenes via graphic shape matches, matching velocity vectors, or foreground occlusion wipes rather than random spin/glitch presets.
5. **Invisible VFX Integration**: Screen replacements, set extensions, and composited 3D metaphors must match motion blur, lens perspective, contact shadows, light wrap, and organic grain (`DISCIPLINES/04`).

## 3. Direct the complete typography lifecycle
1. **Classify the text before animating it.** Give expressive titles a designed entrance and exit. Treat a track list, sleeve, or document as permanent ink: move the paper, focus, light, or a separate annotation, not the letters. Keep subtitles, source credits, and reconstruction labels stable and readable. Put moving markers in a clear margin so their travel cannot cover the evidence.
2. **Stage hidden → entrance → stable reading hold → exit → hidden.** Key the hidden states inside the active layer, leaving a short guard interval at both ends; trimming a layer must never be the mechanism that makes type appear or disappear. Start the exit as the camera or foreground object begins carrying attention away. Let incoming type emerge from the next composition without blocking the visual landmark that connects the shots.
3. **Preserve shaping first.** Keep editable text as whole words or lines; preserve accents, kerning, and ligatures. Use subtle line or word offsets and restrained easing before reaching for character effects. If a baseline mask slices through visible glyphs, open the aperture before the line becomes visible and close it only after visibility returns to zero. Pair a small directional move with opacity so the entry and exit read as complete actions, not detached letters.
4. **Prove the middle, not just the poster.** Inspect consecutive rendered frames at approach, reveal, hold, exit, and handoff. In an isolated or locked-camera test, compare the title region with a text-free frame: both hidden states must match, the settled hold must be stable, and printed ink must remain unchanged. Use `delivery-qc` for the final full-frame and playback review.

## Pitfalls
- **Motion Wallpaper**: Pulsing orbs, floating particles, and bouncing captions fighting spoken logic.
- **Robotic Linear Keyframes**: Constant-speed motion with zero acceleration/deceleration curves.
- **Unreadable Flying Text**: Kinetic typography leaping across shifting baselines faster than eye tracking (`~1–3` words per hit; keep critical baselines steady).

## Verification
- Every animated element serves a clear narrative, causal, or emotional purpose.
- Motion physics, easing personality, and kinetic type readability stay consistent with brand tone.
- Visual rest pockets (`1.5–3s` holds) prevent sensory fatigue across the sequence.
