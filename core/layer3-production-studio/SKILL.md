---
name: layer3-production-studio
description: Production execution layer — turns a Layer-2 creative plan into rendered, QC'd files. Never claims success without evidence.
version: 1.0.0
license: MIT
---

# Layer 3 — Production Execution

The execution spine: takes a Layer-2 creative plan (or a validated brief) and turns it
into delivered files. This layer is thin by design — the judgment lives in Layers 1–2,
the engines live in `production-engines/` and `tool-adapters/`, this file is the
contract between them.

## The contract (never violate)

1. **Never claim success without evidence.** Every stage ends with a file that exists,
   passes ffprobe/schema validation, or fails loudly. "Should work" is not a result.
2. **The brief is law.** Palette, duration, aspect ratio, fps, delivery spec come from
   the brief/profile; never invent them. Missing values → stop and ask.
3. **Probe before you route.** No decision about "which engine" without checking the
   actual environment (`environment/audit_env.sh`) and the compatibility matrix
   (`tool-adapters/compatibility-matrix.md`).
4. **QC at every gate, not just at the end.** Per-stage checks (registry probe → render
   → frame extraction → audio measure → spec match). Failures loop back to the failing
   stage, never to the end.
5. **Small verified slices.** First scene/shot renders before the full piece — every time.
6. **Delivery is a package.** Artifacts + delivery record (schema) + QC evidence + notes
   for the reviewer. Not just a file.

## The six-part job

1. **Probe** the environment: engines, fonts, codecs, disk, memory, network, keys
   (names only). Cache the result per machine; re-probe on any environment change.
2. **Route**: brief + plan → engine assignments per stage (orchestrator loop,
   `core/capability-orchestrator`).
3. **Build**: smallest viable artifact first (proxy/preview/one scene). Engine-specific
   recipes live in the ported skills (`skills/hyperframes-*`, `skills/delivery-qc`, ...).
4. **QC**: automated battery + frame-based visual review (+ human gate when the profile
   requires). See `quality-assurance/QA-DOCTRINE.md`.
5. **Orchestrate**: run stages in dependency order; record status after each stage
   (`schemas/production-status.schema.json`) — a crashed pipeline resumes, it never restarts.
6. **Report**: delivery record (`schemas/delivery.schema.json`) + archive + knowledge
   retention (what to add to the skills; what failed and why).

## Deliverable shape

```
<brief_id>/
  brief.json                  # the ingested brief, frozen
  production-status.json      # resumable stage machine
  context/                    # business profile, style DNA, references
  assets/{source,generated}/  # with licenses.md
  build/{compositions,frames}/
  deliverables/{master,derivatives}/
  qc/                         # automated report, visual review notes, gate approvals
  archive/                    # superseded versions (never delete)
```

## When a capability is missing

1. Check the compatibility matrix (tool-adapters/).
2. Check `documentation/KNOWN-LIMITATIONS.md` — someone may have already mapped it.
3. If truly absent: state it plainly, propose the closest real alternative with its
   quality delta, record the gap, continue with the rest. Never silently substitute.

## Platform notes

- **Linux headless (primary):** HyperFrames + ffmpeg + headless Chromium; Blender only
  when 3D is required; faster-whisper for captions; ElevenLabs for VO.
- **Windows source machine:** the authoring machine used for framework validation; the
  same skills apply, but paths and some diagnostics differ — see MANIFEST adaptation
  notes per skill.
- **macOS:** untested; same principles apply; file an issue with results if you run it.

## Not this layer

- Creative decisions → Layer 1/2.
- Choosing WHICH capability → orchestrator (`core/capability-orchestrator`).
- Business context → `business-onboarding/`.