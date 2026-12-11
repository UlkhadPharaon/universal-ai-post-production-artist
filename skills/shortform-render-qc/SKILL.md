---
name: shortform-render-qc
description: "Gate pilots and deliver QC-verified short-form renders."
version: 0.1.0
author: "Ulkhad Pharaon, Hermes Agent"
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [short-form, render, qc, gates, delivery]
    related_skills: [shortform-storyboard, shortform-motion-system, hyperframes-cli]
---

# Short-Form Render & QC Skill

Controls the production gate: pilot first, still approval first, full render only after explicit direction, storyboard and pilot approval, then technical and visual QC with evidence.

This skill does not mark a video approved because the render command returned zero. Approval requires artifact plus evidence.

## When to Use

- A HyperFrames or FFmpeg short-form render is ready for pilot or final QC.
- A delivery spec must be checked on real media.
- A render must be blocked because an approval gate is incomplete.

## Prerequisites

- `shortform-storyboard` plan and approvals.
- `shortform-motion-system` composition and `hyperframes-cli` render route.
- `ffmpeg`, `ffprobe`, Pillow.

## How to Run

1. Block or authorize the full render:

```terminal
terminal(command="python \"$SF_LAB/05_PRODUCTION_SYSTEM/SHORT_FORM_SYSTEM/scripts/shortform_project.py\" validate-plan --project-dir <PROJECT_DIR> --gate full", timeout=300)
```

2. Render only after the gate passes:

```terminal
terminal(command="npx hyperframes render <COMPOSITION_DIR> --output <OUTPUT.mp4>", timeout=600)
```

Render the pilot slice with `--start 0 --end <reveal-end> --quality draft` before committing to a delivery-quality full render; a design defect found in a 3 s slice costs a minute, the same defect found in the master costs the whole render.

3. Run technical QC:

```terminal
terminal(command="python \"$SF_LAB/05_PRODUCTION_SYSTEM/SHORT_FORM_SYSTEM/scripts/shortform_project.py\" qc --video <OUTPUT.mp4> --output <QC_JSON> --duration <SECONDS>", timeout=300)
```

## Procedure

1. **Pilot scope.** Inspect one frame or the first three seconds first. If the decision depends on an opening reveal spanning two shots, extend only through that reveal and its immediate audio payoff. A lightweight review animatic is enough to test the hook; clearly label guide VO as provisional. Do not treat pilot scope as permission to render the whole film.
2. **Storyboard gate.** Confirm every shot has an approved still.
3. **Full-render gate.** Require `brief.approvals.direction`, `storyboard_every_shot` and `pilot` all true.
4. **Technical QC.** Verify duration, resolution, fps, codec, pixel format, color metadata, audio only if required, black/freeze events and contact sheet. Assert the delivery contract explicitly: `fps == 30/1` (string comparison, not a float), `width/height` in the declared order, `pix_fmt`, `color_range`/`color_space`/`color_primaries`/`color_transfer`, and for a silent short that `len(audio_streams) == 0` — a passing render does not imply an absent track.
5. **Visual QC.** Open the decoded contact sheet and full-resolution frames before, during and after each tested transition. If a visual state change is ambiguous at contact-sheet scale, isolate the relevant frame crops or sample the pixels around the changing mark. Separate intentional collage overlaps from hidden reading text; fix persistent occlusion and review social safe-zone warnings with the target UI before release.
6. **Audio QC only when in scope.** Before mixing a supplied clip, audition the intended excerpts rather than assuming its file start is the music start. If the opening is quiet, sample several offsets with `ffmpeg -ss <offset> -i <source> -t 5 -vn -af volumedetect -f null -`; use this to locate candidates, not to identify a song or measure LUFS. After muxing, isolate and verify the exact music-only payoff span as well as the whole mix—a valid audio stream and an aggregate peak can both pass even when the intended excerpt is silent. Use `ebur128=peak=true:framelog=verbose` for integrated loudness and true peak against the target. Silent deliveries must be explicitly silent.
7. **Deliver with evidence.** Store the file path, probe output, QC JSON, decoded frames, assumptions and approval records together.

Completion criterion: render exists, QC JSON status is PASS or every error is converted into a named recovery, and the visual review record is present.

## Pitfalls

- **Extract QC frames with an accurate per-frame seek, not a streamed `select=` expression.** `ffmpeg -ss <t> -i <file> -frames:v 1` seeks the container and decodes from a real keyframe path, while a `select='eq(n,K)'` filter marks the target frame but ffmpeg still decodes and re-times the stream, which can emit a stale or blank tile. A seek artifact that looks like a black frame will send you chasing a defect that does not exist — cross-check any suspicious tile against adjacent native frames before treating it as a render bug. Single-image outputs from a filter graph also need `-update` (or a `%03d` pattern), or the image is silently discarded.
- **A zero exit code is not creative approval.**
- **Do not re-encode intermediates casually.** Lossless or deliberately authorized intermediates only. For a visual-only revision with unchanged timing and a compatible approved audio stream, remux with `ffmpeg -i <new-render> -i <prior-cut> -map 0:v:0 -map 1:a:0 -c copy -movflags +faststart <review.mp4>` instead of trusting the renderer to preserve the mix. Compare audio hashes on both files with `ffmpeg -v error -i <file> -map 0:a:0 -c:a copy -f hash -hash sha256 -`, then verify both stream start times and durations with `ffprobe`: a payload match alone does not prove sync.
- **Do not declare a revision finished on a technical pass alone.** A picture-locked remux can be bit-perfect and still sound wrong. Measure the new score under the first spoken line and in the authored pause, and obtain a separate human listening approval before replacing the delivered master. See the sibling skill `svo-documentary-collage`, which carries the reference `references/picture-locked-music-revision.md`.
- **Do not silently override delivery spec.** If the spec is unknown, record the assumption.
- **Do not add music by default.** Standing rule: silent unless explicitly requested.
- **Do not report a full render before pilot approval.**

## Verification

- `validate-plan --gate full` returns PASS before final render.
- QC JSON contains duration, fps, resolution, codec, pixel format and color fields.
- Decoded contact sheet exists under the project QC folder.
- Any audio requirements are checked against the exact target, not a generic loudness value.
- Final report separates **Done / Evidence / Next**.
