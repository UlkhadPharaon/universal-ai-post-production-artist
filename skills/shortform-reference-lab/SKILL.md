---
name: shortform-reference-lab
description: "Analyze short-form references and testable retention rules."
version: 0.1.0
author: "Ulkhad Pharaon, Hermes Agent"
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [short-form, references, analysis, ffmpeg, evidence]
    related_skills: [hyperframes-core, media-use]
---

# Short-Form Reference Lab Skill

Builds a reusable, non-destructive reference library from short-form videos. It produces measured technical metadata, sampled visual evidence, provisional scene evidence and one analysis JSON per reference.

Do not use this skill to claim that a technique caused a reference to go viral, and do not infer software, lenses, plugins or models from visual appearance alone.

## When to Use

- New viral short-form references must be inventoried, reviewed and translated into reusable patterns.
- An existing reference corpus changed and the library must be rebuilt.
- A creative direction needs evidence-backed style candidates.

## Prerequisites

- `terminal`, `ffmpeg`, `ffprobe`, Python 3, Pillow.
- Set the lab root once per shell:

```bash
export SF_LAB="${SF_LAB:-F:/AI-POST-PRODUCTION-LAB}"
export SF_REF_OUT="$SF_LAB/03_REFERENCE_ANALYSIS/VIRAL_SHORT_FORM"
```

- Keep the reference folder read-only. Never move, rename, transcode or overwrite source videos.

## How to Run

1. Build the technical inventory and 8-frame contact sheets:

```terminal
terminal(command="python \"$SF_LAB/05_PRODUCTION_SYSTEM/SHORT_FORM_SYSTEM/scripts/analyze_references.py\" --input \"$SF_LAB/Viral  Instagram reels short from content reference\" --output \"$SF_REF_OUT\"", timeout=600)
```

2. Extract post-candidate scene evidence from the saved inventory:

```terminal
terminal(command="python \"$SF_LAB/05_PRODUCTION_SYSTEM/SHORT_FORM_SYSTEM/scripts/scene_evidence.py\" --skip-existing", timeout=600)
```

3. Read `VISUAL_REVIEW_PROTOCOL.md` and `analysis_schema.json`, then write one `analyses/VIR-NNN.json` per reference.
4. Rebuild the searchable library:

```terminal
terminal(command="python \"$SF_LAB/05_PRODUCTION_SYSTEM/SHORT_FORM_SYSTEM/scripts/build_reference_library.py", timeout=300)
```

## Procedure

1. **Inventory first.** Confirm processed count, failure count, unique hashes and total duration from `reference_inventory.json`.
2. **Sample, then inspect native sequence evidence.** Use uniform and scene-candidate sheets for triage; scrub the original at normal speed. For a named reveal, typography lifecycle or seam, run `terminal(command="python <SKILL_DIR>/scripts/reference_probe.py <source.mp4> <fresh-QC-dir> <start-frame> <end-exclusive>")` with paths quoted. It saves numbered PNG sheets, `timeline.csv` and `summary.json`, using decoded presentation timestamps rather than an assumed constant frame rate. Inspect before, through and after the event at native cadence and in slow playback; inspect individual full-resolution frames for tight type. Record the fixed anchor, relative near/far movement, independent objects, text in/hold/out, and whether the incoming scene actually inherits the outgoing anchor or only appears after a cover. Separate observed displacement from the proposed implementation.
3. **Tag claims.** Timeline, reusable principles, motion statements and retention hypotheses must say whether they are observed, inferred, measured, provisional or recommended.
4. **Separate structure from style.** Record the concrete technique first, then the abstract principle.
5. **Check audiovisual timing separately.** Align observed visual events to decoded PTS and compare with the track in context. When useful, transcribe locally through `subtitle-edit` for spoken phrase landmarks, use the probe’s mono RMS for candidate energy changes, and measure whole-track loudness separately with FFmpeg `ebur128=peak=true`. Do not infer a word-accurate cue, the source of a transient, a Foley hit, or sync from ASR or mix amplitude alone; mark listening, measurement and inference separately. The probe accounts for initial stream offsets, not internal audio discontinuities. Record unverified easing, tooling and causality as such.
6. **Build the library.** The aggregator validates that every curated pattern references an existing reference ID.

Completion criterion: every discovered reference has an analysis JSON, evidence and a library entry; zero missing references.

## Pitfalls

- **Hash recursively discovered media before counting unique films.** Renamed downloads and curated aliases can be byte-identical; keep both paths in the manifest and trust decoded pixels over titles.
- **Review image-delta flags in context.** Flashes, camera moves, masked swaps and UI changes also generate peaks; a peak is not proof of a cut. Uniform sample sheets are triage, not replication evidence.
- **`volumedetect` is not loudness.** It reports mean/max volume, not integrated LUFS or true peak.
- **Do not identify software by look.** Requires credits, behind-the-scenes material, project files or a practical test.
- **Do not write viral causality.** Use observable technique plus a testable retention hypothesis.

## Verification

- `reference_inventory.json` failures are zero.
- `reference_analysis_library.json` `analysis_count` equals `reference_count`.
- `scene_evidence_report.json` has zero failures when rebuilt.
- Every public claim is traceable to a saved frame, timecode or measured metadata field.
- A human still approves the resulting patterns before a creative direction is locked.
