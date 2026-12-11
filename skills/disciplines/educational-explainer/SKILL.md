---
name: educational-explainer
description: Turn complex ideas into clear, saveable visual lessons.
version: 2.0.0
author: AI Post-Production Lab, Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [educational, explainer, cognitive-load, diagrams, tutorial]
    related_skills: [short-form-creative-core, talking-head-personal-brand, faceless-documentary, podcast-interview]
---

# Educational & Explainer Content

Transform complex technical, scientific, financial, or workflow concepts into `25–120s` vertical lessons engineered for **genuine comprehension and saves**, grounded in **Sweller's Cognitive Load Theory, Paivio's Dual Coding, and Mayer's Multimedia Principles**. Inherits Layer 1 (`short-form-creative-core`).

## When to Use
- Explaining difficult technical/science/finance topics, step-by-step tutorials, mental models, or software workflows (`ref-10`, `ref-16`, `ref-22`, `ref-25`, `ref-27`, `ref-51`, `ref-53`, `ref-56`, `ref-61`).
- Don't use for: Pure brand mood films (use `cinematic-storytelling`) or comedy sketches where teaching ruins the joke (use `entertainment-comedy`).

## 1. Comprehension-First Architecture (`25–120s`)
1. **Outcome / Paradox Hook (`0–3s`)**: State the concrete question, counter-intuitive number (`"35,000 decisions every day"`, `ref-25`), or real-world problem being solved.
2. **One Analogy Before Jargon**: Anchor unfamiliar mechanisms in a familiar physical model before introducing technical terms.
3. **Chunked Progression**: Mark steps with numbered badges (`ref-22`, `ref-56`), top progress pills (`ref-51`), or horizontal timelines (`ref-27`).
4. **Meaning-Matched Visuals**:
   - *Workflows / Causality* → Node pipelines (`ref-16`), checklists (`ref-27`).
   - *Relationships / Math* → Comparison curves (`ref-25`), radial diagrams (`ref-51`), max `2` variables per frame.
   - *Physical / UI Demos* → Multi-angle action cuts (`ref-61`) or **simplified mobile UI cards** (`ref-43`) — never unreadable `16:9` desktop screen recordings.
5. **Takeaway & Save CTA (`Last 4–6s`)**: Distill one memorable rule + `Save this` or `Comment "[KEY]"` for the cheat sheet.

## 2. Cognitive Load Guardrails (Mayer & Sweller)
- **Comprehension-Over-Retention Override**: For dense logic or math, **strip away** `0.5s` pop-ups, spinning 3D props, and loud risers. Hold clean diagrams **`3.5–5.0s`** with max `3–5` data points on screen.
- **Anti-Redundancy Rule**: Don't force viewers to read long on-screen paragraphs while listening to narration and decoding a chart simultaneously. Keep labels short (`1–3` words) and let spoken narration explain.
- **Audio**: Crisp, unhurried dialogue (`-12 LUFS`), neutral non-distracting bed (`-24 dB`), soft UI-click SFX only on step transitions.

## Pitfalls
- **Flash-Card Pace**: Flashing complex charts for `0.8s` makes viewers feel confused rather than smart.
- **Unreadable Micro-Text**: Tiny `16:9` spreadsheet/IDE labels fail on `360px` mobile screens.
- **Jargon Without Mental Model**: Defining technical terms using other technical terms.

## Verification
- Every dense diagram or UI card holds `≥3.5s` with `≤3–5` data points visible at once.
- Complex concepts use at least one concrete analogy or visual comparison.
- All labels and UI elements are legible at `360px` phone width inside safe zones.
