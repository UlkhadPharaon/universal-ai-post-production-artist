---
name: shortform-asset-sourcing
description: "Find, verify, license and manifest short-form assets."
version: 0.1.0
author: "Ulkhad Pharaon, Hermes Agent"
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [short-form, stock, assets, licensing, verification]
    related_skills: [stock-media-library, shortform-direction]
---

# Short-Form Asset Sourcing Skill

Sources footage, photography, audio, music and SFX for short-form work. It prefers existing User assets first, then free stock libraries, then explicit external generation prompts. Every downloaded asset is probed, hashed and recorded with a license status before it enters the manifest.

This skill does not call paid generation without explicit project authorization and never exposes keys.

## When to Use

- A storyboard names missing footage, images, logos, textures, music or SFX.
- Existing project assets must be audited and turned into manifest records.
- Stock search must be scriptable and repeatable.

## Prerequisites

- `terminal`, Python 3, `ffprobe`.
- `stock-media-library` available; keys are already handled by that skill, never printed.
- Set `SF_LAB` as in `shortform-reference-lab`.

## How to Run

1. Search stock sources:

```terminal
terminal(command="python \"$SF_LAB/05_PRODUCTION_SYSTEM/SHORT_FORM_SYSTEM/scripts/shortform_assets.py\" search --query \"<QUERY>\" --kind footage --sources all --limit 5 --output \"$SF_LAB/08_PROJECT_WORKSPACES/<PROJECT>/02_ASSETS/candidates.json"", timeout=300)
```

2. Download one candidate by id:

```terminal
terminal(command="python \"$SF_LAB/05_PRODUCTION_SYSTEM/SHORT_FORM_SYSTEM/scripts/shortform_assets.py\" download --candidates \"$SF_LAB/08_PROJECT_WORKSPACES/<PROJECT>/02_ASSETS/candidates.json\" --candidate-id <ID> --output \"$SF_LAB/08_PROJECT_WORKSPACES/<PROJECT>/02_ASSETS/stock/<FILE>\" --record \"$SF_LAB/08_PROJECT_WORKSPACES/<PROJECT>/02_ASSETS/stock/<FILE>.json\" --intended-use \"<USE>\"", timeout=300)
```

3. Inspect the real file before claiming fit.
4. Ingest verified records into the project manifest:

```terminal
terminal(command="python \"$SF_LAB/05_PRODUCTION_SYSTEM/SHORT_FORM_SYSTEM/scripts/shortform_project.py\" ingest-asset --project-dir \"$SF_LAB/08_PROJECT_WORKSPACES/<PROJECT>\" --record <RECORD.json>", timeout=300)
```

## Procedure

1. **Ask for supplied assets first.** Never assume everything must be generated.
2. **Inventory real User assets.** Probe audio/video, hash the file, record path and role.
3. **Search before generating.** Use `shortform_assets.py` and `stock-media-library`; prefer free sources with commercial-use clarity.
4. **Reject bad fits explicitly.** Direction, resolution, safe area, watermarks, trademarks and brand marks must be recorded as reasons.
5. **Verify every download.** `ffprobe` the file; a 200 response is not proof.
6. **Record license honestly.** `license.verification` stays `TESTING` until source terms are reviewed.
7. **Generate only on explicit request.** When generation is needed, write a ready-to-use prompt instead of inventing an unavailable tool.

Completion criterion: every asset in the manifest has provenance, technical metadata, hash, license status and a human fit status.

## Pitfalls

- **Do not expose API keys.** Read keys from the configured environment only.
- **Do not treat generation as rights clearance.** Record model/source/version and restrictions.
- **Do not use trademarks, platform UI or archive footage without an approved rights note.**
- **Do not declare a stock clip usable before inspecting it.** A 16:9 clip may be unusable in 9:16 without unacceptable upscale.
- **Do not silently substitute a cheaper or free asset when the brief requires a specific protected asset.**

## Verification

- Stock search/download output parses and contains no key values.
- Downloaded file exists, is non-empty and probes successfully.
- Project manifest records the asset with `fit_status: PENDING_CREATIVE_DIRECTOR_APPROVAL`.
- Any rejected asset has a written reason in the project notes or manifest record.
