# Universal Production Workflow — 17 stages

The standard stage machine. Every brief runs a SUBSET adapted to its content category
(a poster skips stages 9–14). State is written to `production-status.json` after every
stage; any stage may be resumed after interruption.

## Stage machine

| # | Stage | What happens | Exit criterion |
|---|-------|--------------|----------------|
| 1 | Brief ingestion | Validate brief JSON; fill gaps with stated assumptions | Validated brief object |
| 2 | Business context retrieval | Load `business-onboarding/profiles/<id>.yaml`: brand, palette, fonts, style prefs, platform rules, approval gates | Context object in memory |
| 3 | Reference analysis | If references supplied → `style-engine/` pipeline → Style DNA spec | Style DNA doc or "no references" |
| 4 | Creative concept development | Layer-1 intelligence: objective, audience psychology, emotional arc, concept in one sentence | Approved-by-default concept statement |
| 5 | Script analysis/development | Final script or script generation; voice segments timed | Script with per-segment timing |
| 6 | Creative direction | Layer-2 skill selection per category; direction named (2–3 options when the operator must choose) | Direction locked or fork presented |
| 7 | Storyboarding & shot plan | Shot list: one row per shot (duration, content, motion, assets) | Shot plan doc |
| 7.5 | **APPROVAL GATE (if required)** | One still per shot → contact sheet → human yes | Explicit approval recorded |
| 8 | Capability orchestration | Orchestrator loop: engines, adapters, resource profile selected | Execution plan |
| 9 | Asset sourcing & generation | Stock (licensed), generated images, icons, fonts — manifest with licenses | Asset manifest |
| 10 | Voiceover & transcription | TTS (ElevenLabs primary) → normalize → transcribe for captions (faster-whisper) | VO wav + word-timed transcript |
| 11 | Editing & animation | Engine execution (HyperFrames primary) per shot plan | Rendered segments/master draft |
| 12 | Sound design | SFX, impacts, risers, ambience, ducking, mix — per `media` sound-design methodology. SKIP if delivery is muted-by-default | Mixed audio or explicit "silent delivery" |
| 13 | Visual & technical finishing | Color, contrast, export spec, metadata tags, subtitle burn-in or sidecar | Master candidate |
| 14 | Quality assurance | `quality-assurance/QA-DOCTRINE.md`: automated + visual + (optional) independent reviewer | QC report |
| 15 | Revision | Apply revision requests (schemas/revision-request); segment re-render preferred | Revised artifacts |
| 16 | Final render & delivery | Encode delivery copies ONCE from best intermediate; verify with ffprobe; write delivery record | Delivery record + files |
| 17 | Archive & knowledge retention | Project folder archived; reusable lessons written back to skills | Archive path + skill updates |

## Category adaptations (stage subsets)

- **Poster / thumbnail:** 1, 2, 4, 6, 8, 9, 13, 14, 16, 17. (No script, VO, edit, sound.)
- **Short-form social:** all stages; 7.5 gate common; captions mandatory (stage 10→11).
- **Faceless explainer:** all; stage 9 heavy (stock/generated B-roll).
- **Motion graphics explainer:** all; stage 11 is the bulk (HyperFrames).
- **Promotional ad / product demo:** all; stage 5 script is conversion-structured.
- **Podcast clip:** 1, 2, 3, 5, 7, 8, 10 (transcription), 11 (reframe/captions), 13, 14, 16.
- **Documentary / long-form:** all; stage 11 chunked; 14 sampled review.
- **Carousel:** 1, 2, 4, 6, 8, 9, 13, 14, 16 (static pipeline, no video stages).

## Resumability rules

1. Every stage writes: `{id, status, engine, artifacts[], attempts, error}` to
   `production-status.json` (schema: production-status.schema.json).
2. On resume: read status file, skip `done` stages, retry `failed`/`running` stages,
   pause at `awaiting-approval`.
3. Versioning: every rendered artifact gets an incrementing version + sha256 in the
   status file. Rollback = re-point delivery at a previous version.
4. Never delete intermediates before stage 17; disk pressure → move to archive dir,
   don't destroy.

## Checkpoints & gates

- Default approval gates (from business profile): storyboard-stills, first-sample,
  final. If the profile sets none, still gate: (a) first rendered sample frame at
  full quality, (b) final before delivery — unless the brief says fully autonomous.
- Every gate produces an artifact a human can look at (PNG still, contact sheet,
  720p proxy) and records the decision.