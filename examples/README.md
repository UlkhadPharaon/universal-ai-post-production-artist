# Examples

Real, executed examples live next to the tests they came from — not duplicated here.
After running the validation suite you will have on disk:

| What | Where |
|---|---|
| Faceless short (1080×1920, 12 s, H.264) | `../validation-run-20261211/validation-full/01-faceless-short/` |
| Motion explainer cut sequence | `../validation-full/02-motion-explainer/` |
| 4:5 promo ad (H.264+AAC) | `../validation-full/03-promo-ad/` |
| Static poster (1080×1350 PNG) | `../validation-full/04-poster/` |
| Style-reproduction dossier (DNA + re-render) | `../validation-full/05-style-reproduction/` |
| VO/subtitle pipeline output (SRT + final.mp4) | `../validation-full/06-audio-vo-subtitles/` |
| Resumable production state (.json) | `../templates/example-production-status.json`, live copy in 07-resume |
| Minimal HyperFrames composition (engine smoke) | `../tests/validation-suite/hf-engine-check/index.html` |
| Example brief to feed the orchestrator | `../templates/example-brief.json` |
| Business profile to adapt for your brand | `../business-onboarding/templates/business-profile.template.yaml` |

End-to-end walkthrough of a brief from receipt to delivery: follow stages 1–17 in
`../workflows/universal-production-workflow.md`, with the schemas in `../schemas/`.

None of these are sample assets for direct reuse — they are validation artifacts.
They exist to prove the pipeline and to serve as regression references.