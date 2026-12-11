---
name: shortform-direction
description: "Turn a short-form brief into named direction choices."
version: 0.2.0
author: "Ulkhad Pharaon, Hermes Agent"
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [short-form, brief, creative-direction, styles, approval]
    related_skills: [shortform-reference-lab, shortform-storyboard]
---

# Short-Form Direction Skill

Converts a raw brief into a project manifest and then into 2-3 named creative directions with strengths, limits, assets and a recommended direction that Ulkhad Pharaon still chooses.

This skill does not choose the aesthetic for him.

Keep approvals separate: direction choice → script and VO audition where applicable → every-shot still board → animated pilot → master. Obtain separate approval for revisions that change an approved look or mix. Direction approval never authorizes publishing.

## When to Use

- A new short-form video needs a brief, manifest and creative direction.
- Existing content, scripts or references must be mapped to production options.
- A direction choice needs an evidence-backed fork rather than taste-only guesses.

## Prerequisites

- `terminal`, Python 3.
- `shortform-reference-lab` library built, or another approved style source documented.
- Set `SF_LAB` as in `shortform-reference-lab`.

## How to Run

1. Initialize the project and ingest supplied assets:

```terminal
terminal(command="python \"$SF_LAB/05_PRODUCTION_SYSTEM/SHORT_FORM_SYSTEM/scripts/shortform_project.py\" init --project-dir \"$SF_LAB/08_PROJECT_WORKSPACES/<PROJECT>\" --project-id <PRJ-ID> --title \"<TITLE>\" --topic \"<TOPIC>\" --objective \"<OBJECTIVE>\" --audience \"<AUDIENCE>\" --platform reels --duration <SECONDS> --language fr --script \"<BRIEF TEXT>\" --assets <FILE-1> <FILE-2>", timeout=300)
```

2. If audio is explicitly requested, add `--audio`; otherwise keep the project silent by default.
3. Read `reference_analysis_library.json` and `VISUAL_STYLE_LIBRARY.md`.
4. Update `00_BRIEF/brief.json` `creative_direction_options` with named forks, evidence references, strengths, limits and required assets.

## Procedure

1. **Frame the brief.** Topic, objective, audience, script/content outline, duration, platform, language, supplied assets, deadline and delivery target. Ask only blocking questions.
2. **State assumptions.** Delivery defaults to 1080x1920, 30 fps, H.264, silent. Flag every assumption.
3. **Select style candidates from the library.** Cite reference IDs and explain adaptation, not copying.
4. **Present the fork.** Give 2–3 named directions with trade-offs: strongest use case, limits, assets, production route and risks. For a supplied style reference, keep the learned style, hook copy and aspect ratio fixed; vary the narrative carrier (e.g. a physical prop versus a path that connects scenes). Render one representative still per option and inspect the labels and legibility on the assembled comparison. This isolates what the user is choosing; changing palette, copy and layout together obscures which idea won. For side-by-side review, the verified lightweight route is a self-contained HTML/SVG board, a Chromium headless PNG capture through `terminal`, and `vision_analyze` on the capture before sharing. Label direction studies as such; they neither lock the render engine nor count toward all-shot approval.
5. **Wait for selection.** Set `selected_direction` only after explicit user choice.
6. **Mark gate.** `approvals.direction` becomes true only after explicit creative approval.

Completion criterion: brief, delivery target, direction options, selected direction and approval state are machine-readable and consistent.

For a multi-film brief, run the concept and direction gate **per film**: three concepts for the brief, then a named fork inside the chosen concept, and only the selected film advances to script. Record each approval quote and never let approval of one film satisfy the gate for another.

## Pitfalls

- **Do not choose for the User.** Present named choices even when one option looks obvious.
- **Do not turn every video into the same style.** Pick by objective and audience.
- **Do not promise unsupported gains.** A retention mechanism is a hypothesis.
- **Do not silently override French language, local context or brand constraints.**
- **Do not start production renders before the direction gate passes.**
- **Do not present a style fork as a set of moods.** Each option must name the spatial idea, the material that carries the story between compositions, the evidence it needs, and the risk. A direction approved for one film does not approve another.

## Verification

- `project_manifest.json`, `brief.json` and `delivery.json` exist and parse.
- Direction options are distinct and evidence-linked.
- `approvals.direction` is false until the User explicitly picks a direction.
- Any missing User input is recorded as an assumption, not invented.
- When a finished film is approved by the User, record the approval quote and the version it applies to; a later revision requires its own approval.
