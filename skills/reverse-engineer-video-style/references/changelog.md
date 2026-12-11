# Changelog

## 0.1.0 — Experimental core

- Added local non-destructive discovery and original-PTS evidence, with separate candidate clocks for shot boundaries and localized visual change.
- Reuse the existing native-PTS close-up probe for dense windows. Use nearest decoded PTS for evenly spaced sampling: ceiling-snapping dropped important frames from the calibration overview even when the detector was right. Verify exact frame edges separately from sparse overview samples.
- Added evidence-linked review, engine-neutral DNA schema, optional read-only REA survey v4 import, experimental bundle builder, and evidence-gated comparison.
- Reuse the orchestrator for stage selection, DAG state, registry and invalidation; do not promote a staged bundle via the fixture test.

## 0.1.1 — First real reference exercised (Ingest → Study)

- Ran the pipeline on a supplied 11 s vertical reference. Ingest, Measure, Review (dense native windows at every candidate seam plus a full overview) and Study (evidence-linked DNA, schema validation) all completed. Confirmed the intended separation: the largest image-delta peaks came from foreground props crossing the lens while the plate underneath stayed identical, so they were recorded as visual events, not cuts, and cut-rate criteria were withheld.
- Cross-checked the baseline boundaries with `scdet`; the two disagreed on several timestamps, so the local decoded-PTS clock stays authoritative and any external tool is a candidate source only.
- Reconstructed a foreground-carrier device in a new production. The first pass scaled the carrier to fill the frame, which hid both the outgoing and incoming compositions and broke the motivated-wipe read; scaling it to a partial cover fixed it. Size and time carriers to keep both plates readable.
- Direction fork was rendered as comparable stills (same hook and framing, different carrier) rather than prose, which made the choice reviewable in one image.

## 0.1.2 — pipeline reference fix + measured run on the 7-reference family

- pipeline.md probe guidance now points at the in-skill motion battery (`scripts/motion_probe.py` / references/motion-analysis.md); the `shortform-reference-lab/scripts/reference_probe.py` path it previously named does not exist.
- Frozen rubric + validated DNA (15→16 rules) on a 7-reference Canva-faceless family; blur-masked swaps confirmed only via sharpness troughs (RGB deltas stay flat across the hidden cut); iris wipes measured as two-phase (cover ~2f, emerge ~6f); particle wipes are occlusion layers over static plates; measurement roots must be per-source fresh dirs.
- `factory.py` gate documented: all reviews must carry `shots_reviewed: true` or the bundle is refused.

- Still unexercised: factory packet and skill registration on a real learned style, independent invocation, second-brief generalization, promotion.
