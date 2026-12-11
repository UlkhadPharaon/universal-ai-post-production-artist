# Style Engine — Reference → Style DNA → Reproduction

Purpose: given a reference video (URL or file), extract its production principles as a
structured **Style DNA** specification, then map that DNA onto capabilities this
environment actually has — reproducing the visual/editorial LANGUAGE with original
content (never copying third-party IP: no lifted footage, logos, music, or verbatim
text).

## Pipeline (systematic progression)

```
Reference acquisition
  → Shot & rhythm analysis
  → Style DNA extraction (structured spec)
  → Creative interpretation (original content in that language)
  → Capability discovery (what can THIS environment render?)
  → Skill selection or creation
  → Production (pilot first: one shot/sample, approval gate)
  → Visual QA (compare against DNA, not against the reference frame-by-frame)
  → Iteration
  → Knowledge retention (new/updated skill if the pattern is reusable)
```

## Stage 1 — Reference acquisition

- Video file: work locally. URL: download if license/terms allow; if not downloadable,
  analyze via available extraction tooling and document the constraint.
- Extract: full file at source quality for analysis; a 720p proxy for frame work.
- Audio: separate stem analysis (music structure, SFX events, VO cadence).

## Stage 2 — Shot & rhythm analysis (measurements, not vibes)

```bash
# Scene/shot boundaries
ffprobe -v error -show_entries frame=pts_time -of csv ... # or:
ffmpeg -i ref.mp4 -vf "select='gt(scene,0.3)',metadata=print:file=scenes.txt" -f null -
# Average shot duration → rhythm class (fast <2s, medium 2-5s, slow >5s)
# Cut density per 10s; transition types (hard cut / dissolve / wipe / motion match)
# Audio onset map (SFX/beat positions) for sync-point extraction
ffmpeg -i ref.mp4 -af "silencedetect=noise=-35dB:d=0.3" -f null -
```

Record: shot count, median shot duration, cut rhythm curve, transition inventory,
camera movement tendencies (from frame-pair analysis), typography inventory (font
class, weight, size scale, animation treatment), palette extraction (dominant colors
via frame sampling + clustering), composition patterns (rule of thirds vs centered,
FG/MG/BG depth), lighting/texture mood, graphic element vocabulary, motion easing
character (fast-out/slow-in vs linear vs springy), sound design inventory, narrative
structure (hook → development → payoff timing), retention mechanisms (pattern
interrupts, open loops, pacing changes).

## Stage 3 — Style DNA specification (artifact format)

Write `context/style-dna.md` (template in `templates/style-dna.template.md`) with
sections: RHYTHM · TYPE · COLOR · COMPOSITION · MOTION · SOUND · STRUCTURE ·
RETENTION · IP-BOUNDARY (what must NOT be copied). Every trait gets: observation →
principle → reproduces-as (the abstract rule, e.g. "cuts land on musical downbeats;
median shot 2.1s; hard cuts only" rather than "like reference X at 0:12").

## Stage 4 — Capability mapping

For each DNA principle, ask: which installed skill/engine expresses this here?
Consult `core/creative-intelligence-layer2` mapping + `tool-adapters/compatibility-matrix`.
Mark: reproducible-now / reproducible-with-config / approximate (document the delta) /
not-reproducible (be explicit — never claim equivalence).

## Stage 5 — Skill selection or creation

- If an existing skill covers the aesthetic principles → use it, note the DNA deltas.
- If not → create a new skill via the skill-creation procedure (your runtime's
  mechanism; for Hermes: skill_manage). The skill must encode: trigger conditions,
  the DNA principles as production rules, parameters that matter, pitfalls. Test it on
  a pilot before registering it as reusable.

## Stage 6 — IP boundary (hard rules)

- Reproduce the LANGUAGE, never the CONTENT: original script, original assets,
  original music, no third-party logos/footage/voices.
- Palette and rhythm principles are not copyrightable expression; specific footage,
  music tracks, character designs, and verbatim copy ARE. When in doubt, redesign.
- Record the IP-boundary section in the Style DNA and re-check it at QA.

## Stage 7 — QA against DNA

Visual review compares the render against the DNA checklist (rhythm class matches,
type scale matches, palette distance acceptable, motion easing character matches,
retention beats present) — NOT pixel-diff against the reference. Score each DNA axis
1–5 in the QC report.