---
name: audio-and-sound-storytelling
description: Direct voice, foley, music arcs, and spatial mix balance.
version: 3.0.0
author: AI Post-Production Lab, Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [audio, sound-design, music, foley, mixing]
    related_skills: [universal-creative-core, cinematography-and-film-editing, long-form-video-and-youtube, motion-design-and-vfx-direction, podcast-interview]
---

# Audio & Sound Storytelling

Shape emotion, spatial reality, and narrative pacing through **voice/dialogue, ambience, foley, designed SFX, music trajectory, and conceptual mixing** grounded in **Michel Chion's Audio-Vision and David Sonnenschein's Sound Design framework** (`DISCIPLINES/07-audio-and-sound-storytelling.md`).

## When to Use
- Designing soundscapes, music arcs, foley cue sheets, dialogue pacing, or sonic branding for short-form reels, long-form documentaries, commercials, and podcasts.
- Diagnosing why a sequence feels emotionally flat, fatiguing, muddy, or rhythmically disjointed.
- Don't use for: Layer 3 DAW plugin chains or ffmpeg filtergraph commands.

## 1. Four-Layer Sonic Architecture
1. **Voice / Dialogue (Priority #1)**: Target `-14` to `-12 LUFS` (short-form) / `-16` to `-14 LUFS` (long-form). Trim accidental stumbles while preserving `0.3–1.2s` dramatic/comedic pauses; smooth edits with `0.1–0.3s` J/L-cuts.
2. **Ambience / Room Tone**: Maintain continuous natural space under every scene so cuts never drop into dead artificial vacuum.
3. **Foley & Motivated SFX (`Synchresis`)**: Ground visuals in their physical world (paper/shutter for collage, steam/ceramic for coffee, crisp mechanical clicks for UI cards) synced cleanly (`0–2 frames`).
4. **Music Trajectory**: Select instrumentation by emotional arc and brand status (never trending pop on solemn/luxury subjects); duck `-20` to `-26 dB` under speech and shift stems across chapter pivots.

## 2. Expressive Audio Techniques
- **Strategic Silence (`0.4–1.0s` Music Drop)**: Cut music entirely right before critical confessions, twists, or comedic punchlines (`ref-31`).
- **Acousmatic Sound**: Let an off-screen sound arrive `0.3–1.5s` *before* its visual reveal (`J-cut`) to spark curiosity and smooth scene transitions.
- **Audio-Visual Counterpoint**: Contrast calm/cheerful sound against tense imagery (or vice versa) for mature documentary subtext.

## Pitfalls
- **Vocal-Frequency Music Clashes**: Choosing lyric-heavy tracks or dense mid-range synths that mask speech intelligibility.
- **SFX Spam**: Firing a whoosh or pop on every caption/icon until listeners tune out.
- **Flat Loop Fatigue**: Leaving one repetitive 16-bar music loop unchanged across an entire 15-minute video.

## Verification
- Dialogue remains effortless to understand (`-20` to `-26 dB` music clearance; zero competing vocals).
- Foley and SFX match the physical materials shown on screen without exceeding tasteful density.
- Sound transitions use J/L-cuts, room tone continuity, and dynamic silence/swell contrast.
