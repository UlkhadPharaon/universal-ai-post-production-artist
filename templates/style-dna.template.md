# Style DNA — <reference name / URL>

Analyzed: <date> · Analyzer: <agent> · Reference duration: <s> · Source quality: <res>

## 1. RHYTHM
- Shot count / duration: <n shots, median <s>
- Rhythm class: fast (<2s) / medium (2–5s) / slow (>5s)
- Cut rhythm curve: <where cuts accelerate/decelerate>
- Transitions inventory: <hard cut %, dissolve %, motion-match %, etc.>
- **Reproduces as:** <abstract rule, e.g. "cuts on downbeats; median 2.1s; hard cuts only; one rhythm break per act">

## 2. TYPE
- Font class: <geometric sans / serif display / mono / condensed...> (no font lifting)
- Weight & scale: <scale ratio hero:body, poster-scale check>
- Animation treatment: <reveal style, tracking, weight shifts>
- **Reproduces as:** <rule, e.g. "condensed grotesque display, hero ≈85% canvas width, mask-reveal up, 60ms stagger">

## 3. COLOR
- Dominant palette: <hex clusters from frame sampling>
- Grading mood: <contrast, saturation, highlights/shadows behavior>
- **Reproduces as:** <rule, e.g. "dark graded base #0E1116, single accent, lifted blacks 5%, saturation 85%">

## 4. COMPOSITION
- Framing tendency: <thirds / centered / symmetry>
- Depth: <FG/MG/BG usage, parallax amount>
- Negative space & hierarchy: <what leads the eye>
- **Reproduces as:** <rule>

## 5. MOTION
- Easing character: <fast-out-slow-in / springy / linear-avoided>
- Camera movement: <pushes, pans, orbits; speed class>
- Element choreography: <stagger, follow-through, overshoot>
- **Reproduces as:** <rule, e.g. "cubic-bezier(0.22,1,0.36,1); max move speed S1-class; foreground parallax mandatory">

## 6. SOUND
- Music structure: <BPM class, arc, drop points>
- SFX inventory: <impacts, risers, whooshes; density>
- VO cadence (if any): <pace, pauses>
- Mix behavior: <ducking depth, stereo width>
- **Reproduces as:** <rule — original sound design only>

## 7. STRUCTURE
- Narrative arc: <hook timing, development, payoff>
- Beat sheet: <0–3s hook, 3–X development, X–end CTA>
- **Reproduces as:** <rule>

## 8. RETENTION
- Mechanisms observed: <pattern interrupts, open loops, pacing changes, text hooks>
- **Reproduces as:** <rule>

## 9. IP-BOUNDARY (must NOT be copied)
- <list: specific footage, music tracks, logos, character designs, verbatim copy, voice cloning of identifiable persons>

## 10. CAPABILITY MAP (this environment)
| DNA principle | Engine/skill here | Status |
|---|---|---|
| rhythm rule | hyperframes + ffmpeg concat | reproducible-now |
| type rule | ... | reproducible-now / approximate (delta: ...) |
| sound rule | ... | remote-service / not-reproducible |