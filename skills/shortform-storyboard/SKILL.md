---
name: shortform-storyboard
description: "Break a chosen direction into an approvable shot plan."
version: 0.1.0
author: "Ulkhad Pharaon, Hermes Agent"
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [short-form, storyboard, planning, gates, approval]
    related_skills: [shortform-direction, shortform-motion-system]
---

# Short-Form Storyboard Skill

Transforms a selected direction into a shot-level plan where every beat has message, visual composition, assets, motion intent, camera intent, transition, sound note, production method and still path.

This skill prevents promising a full video before Ulkhad Pharaon has inspected every shot.

## When to Use

- A creative direction has been explicitly selected.
- A script, outline or brief must become a shot plan.
- A plan must be validated before motion design or render work starts.

## Prerequisites

- `shortform-direction` project initialized and `approvals.direction` true.
- Required script for the gate: one still per shot plus a single contact sheet.

## How to Run

1. Author `01_PLANNING/plan.json` with a `shots` array. Each shot requires `id`, `start`, `end`, `vo_or_message`, `composition`, `assets`, `animation`, `camera`, `transition`, `sound`, `production_method` and `still`.
2. Import and structurally validate the plan:

```terminal
terminal(command="python \"$SF_LAB/05_PRODUCTION_SYSTEM/SHORT_FORM_SYSTEM/scripts/shortform_project.py\" import-plan --project-dir \"$SF_LAB/08_PROJECT_WORKSPACES/<PROJECT>\" --plan \"<PATH>/plan.json\"", timeout=300)
```

3. Assemble the single review sheet:

```terminal
terminal(command="python \"$SF_LAB/05_PRODUCTION_SYSTEM/SHORT_FORM_SYSTEM/scripts/shortform_project.py\" assemble-storyboard --project-dir \"$SF_LAB/08_PROJECT_WORKSPACES/<PROJECT>\"", timeout=300)
```

4. Validate the storyboard gate:

```terminal
terminal(command="python \"$SF_LAB/05_PRODUCTION_SYSTEM/SHORT_FORM_SYSTEM/scripts/shortform_project.py\" validate-plan --project-dir \"$SF_LAB/08_PROJECT_WORKSPACES/<PROJECT>\" --gate storyboard", timeout=300)
```

## Procedure

1. **Map the message first.** Listen to the approved VO where playback is available. Mark the words that change the viewer’s understanding and name the visible action or evidence that pays off each cue. Let several beats share a shot if the composition genuinely develops. Keep silence out of the narration text.
2. **Prevent silent gaps.** The timeline must cover the exact brief duration without unexplained gaps or overlaps.
3. **Declare production method per shot.** Name the real tool and the smallest viable render route. For editorial collage, declare the separately editable elements and what changes on the cue; route construction to `shortform-motion-system`.
4. **Capture one still per shot from the assembled composition.** Label any material reference or placeholder as such. Never substitute a distinct generated photograph or a file-count check for a meaningful visual beat; reject frames whose imagery does not communicate the associated line.
5. **Assemble the contact sheet.** One sheet for every shot, never a partial storyboard. Fit each still without cropping; check the native framing separately from any browser or social UI crop. If the default assembler crops vertical stills, supply a custom lossless sheet and set `storyboard_contact_sheet` to that file before running the same `validate-plan --gate storyboard` check. For a zoomable review dossier, embed review copies of the frames and verify each image, anchor, and the zoom control in a real browser at phone and desktop widths.
6. **Bind the receipt to the composition.** Record a per-still SHA-256 plus the hash of the exact composition file the stills were captured from. Any post-approval edit — a regenerated composition, a patched transition — changes that hash, which makes the change detectable instead of silently shipping under the old approval.
7. **Freeze the render.** `approvals.storyboard_every_shot` stays false until the User explicitly approves every still. Write the approval quote and what it covers into the receipt — a bare "render it" or "go" is a direction confirmation, not a shot approval, unless the still sheet was already approved.

Completion criterion: `validate-plan --gate storyboard` passes, the contact sheet exists, and the human approval state is explicit.

## Pitfalls

- **Do not render a full piece to show the idea.** Still approval comes first.
- **Do not hide a missing still behind a placeholder.** The gate fails unless every still exists.
- **Do not overload a shot.** Multiple claims reduce hierarchy and retention.
- **Chapters are not shots.** Use the beat count in the brief as a planning target, not an artistic acceptance test. Follow router law 7 for meaningful progression and exact frame ranges.
- **Do not violate the safe area.** Keep reading content out of platform UI zones.
- **Do not silently change duration.** The importer rejects a plan duration that mismatches the brief.

## Verification

- Import returns `status: IMPORTED` and `validation.status: PASS`.
- Storyboard shot count equals the number of JPEG/PNG stills.
- Contact sheet is generated, and `storyboard_status` remains pending until explicit approval.
- Every gate failure is recorded in `07_QC/plan_validation_*.json`.
