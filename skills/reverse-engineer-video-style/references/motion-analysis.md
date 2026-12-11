# Motion measurement battery

Run during Measure/Review whenever the brief asks for motion/editing grammar — how elements animate, camera motion, transition signatures — or when layout-only review leaves motion questions open. Complements `style_lab.py` (which measures deltas/candidates); this battery measures the *character* of motion. Pure stdlib + Pillow; ffmpeg on PATH. All probes via `scripts/motion_probe.py`.

## Probe order and what each reveals

1. **spans** — classify every candidate zone from a style_lab measure dir (`frame-metrics.csv` + `shot-timeline.json`):
   - 1-frame spike = hard cut; 3–5 frames = fast ramp; >5 = animated transition. Asymmetry (ramp_in/ramp_out) separates smear-out/resolve-in whips from symmetric dissolves.
   - Caveat: a blur-masked content swap can *look* like a 1-frame spike because blur preserves local means. Confirm any surprising spike classification with `sharp` over the same range before recording.
2. **sharp** — FIND_EDGES luma mean per frame across a zone: the blur detector (RGB deltas barely see blur). A dip = blur ramp; the trough marks a hidden content swap. Log the bracket (last visible outgoing / first visible incoming), never a manufactured cut frame.
3. **ghost** — 50% blend + amplified-diff sheet for a held-scene pair (early vs late): whole-frame edge doubling incl. background grid = ambient camera drift/push-in; localized diff on elements only = locked camera, element motion. This is the camera-posture detector — the distinction layout review cannot make.
4. **strips** — labeled montage of selected frame numbers (every 2nd–6th frame) around entrances/transitions: read stagger (frames between word onsets), settle duration, easing character (monotonic vs overshoot), slide direction, blur-to-sharp vs clean fade, word-level vs char-level reveal.
5. **luma** — center-crop luma profile: radial dynamics — iris-wipe phases (cover = fast drop to near-black; emerge = gradual recovery), glow pulses, dark-state builds.

## Interpretation rules

- Verify consequential sheet readings against pixel stats before recording observations: vision can misread dark gutters/labels and low-contrast swaps (a "pure black" sheet reading was actually a hard cut into a slightly darker state — mean frame diff + luma means settled it).
- Copy supplements (strips, ghost sheets, profile text files) into the source's measure root before citing them as evidence in review decisions — evidence paths must exist inside the measurement folder.
- Downscale montage sheets to ≤1400px max dimension, JPEG ~q85, before sending to vision endpoints; large PNG sheets time out the download.
- Measured constants (stagger frames, ramp lengths, easings) belong in the project's motion addendum/DNA parameters, not in this skill — the battery measures, the project records.
- Review decisions keep honest coverage: `full_sequence_checked` stays false unless the whole sequence was inspected; motion findings attach as observed visual events with evidence, and zone classifications outside probed ranges stay inferred.

## Environment notes

- ffmpeg ≥9 dropped `-vsync`; use `-fps_mode passthrough`. The script auto-falls back to `-vsync 0` for older builds.
- Extraction uses the `select='eq(n\,F)+…'` filter with exact frame indices — indices are coded frames, matching style_lab's frame-metrics numbering.
- Agent sandboxes may lack numpy; the script is deliberately stdlib+Pillow only.
- Batch extraction scripts can hit tool timeouts even after writing all outputs — check the output dir state before re-running instead of assuming failure.
