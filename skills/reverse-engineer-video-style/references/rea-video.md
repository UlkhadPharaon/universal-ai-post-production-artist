# REA-Video integration decision

Read-only source audit at commit `a83b78691d7225a7ad6e9afc2fe4fdc2bc5f13de`. JuneYaooo, copyright 2026, Apache-2.0 per upstream `LICENSE` and `NOTICE`.[1] No upstream source, sample media, model weights or agents were installed, executed or redistributed. Code redistribution would require Apache-2.0 compliance and retaining notices; third-party media and weights need separate rights checks. Upstream calls out BandIt v2 weights as CC BY-SA 4.0.[2]

| Function | Pinned upstream implementation | Decision |
|---|---|---|
| Cuts, jump cuts, wipes, flashes and dissolve candidates | `shots.py` low-resolution image/hist differences, local changes and heuristics; `transitions.py` transition refinements; `survey.py` three-round adaptive evidence with cut/transition/busy distinction.[1][2] | Import `survey/timeline.json` v4 cut/span and busy intervals as candidates only. Do not let upstream select our shot clock. |
| Camera and visual motion | `camera.py` review of slower clips; `motion.py` grid motion events and easing labels; `layers.py` mask/layout/appearance/scene-motion heuristics.[1] | Useful specialist candidates if approved; cannot prove original camera settings, keyframes or tooling. Not integrated as executable adapters. |
| Typography and overlays | `overlay.py` RapidOCR and persistent overlays; `packaging.py` timings, styles and subtitle exports.[1][2] | Optional enrichment after local review. OCR/text timing is a candidate, not established style. Not integrated in v0.1. |
| Audio and stems | `audio.py` spectra, tempo/onset, key and mix analysis; `stems.py` UVR MDX-Net, separate BandIt v2 effects and optional ASR/diarization via sherpa-onnx. Automatic model downloads are possible even in non-VLM workflows.[1][2] | Use local baseline first; avoid implicit model download, engine, auth or cost. No integrated source separation. |
| Artifacts and verification | `decompose`, `survey`, `review/apply-review`, `videomd.py`, `layers.compare`, remake integration and demo comparisons. `pyproject.toml`: Python ≥3.10, NumPy, OpenCV headless, Pillow, PyYAML, `videomd`, ONNX Runtime, optional extras; FFmpeg CLI. `decompose` can write layered VIDEO.md/report/JSON artifacts.[1][2] | Retain optional externally produced VIDEO.md as read-only material. Our adapter reads JSON only. Pixel/layout matching is for reconstructing source content, not a style grade on new content. |

The upstream eval reports 95% recall / 94% precision on manually frame-annotated cuts from nine videos, with caveats about tuned or related subsets and unavailable benchmark inputs. Deterministic SFX localization/classification on a mix was a weak point; cached VLM fusion and held-out behavior should not be treated as universal validity. These are upstream numbers, not local replication.[3] Upstream examples cover mixed dialogue/UI, live, code and AI remakes but do not validate new-topic style generalization.[4]

`reverse-any-video` does native-frame reconstruction, ROI measurement, punch-in/cut and diff checks; it targets a HyperFrames Pro workflow and reuses original audio/rights-cleared elements for matching. Reuse its evidence discipline, not the reconstruction, cloud or licensing path. `style-sampling` targets fixed existing templates. Neither learns an independent new style grammar from arbitrary media. `shortform-reference-lab` remains the local native-PTS close-up specialist.

## Optional data adapter

`python S/scripts/import_rea.py survey/timeline.json reference-manifest.json measure-directory binding.json rea-candidates.json`

`binding.json` records `source_id`, `source_sha256`, `survey_sha256` from the authorized export run. It is a provenance assertion provided by the operator, not an upstream signature. The adapter checks those hashes/binding, upstream basename and dimensions, duration and per-cut elapsed time against the local decoded PTS, reports mismatches, normalizes fields and leaves native evidence untouched. It never opens an upstream-provided path, runs an embedded instruction, downloads a model, or treats provenance confidence as confirmed. VFR or differing orientation/duration can make source clocks incompatible; record the mismatch and use local evidence. The adapter is exercised with local contract fixtures reflecting inspected v4 fields, not an actual upstream CLI export.

## Sources

1. [Pinned upstream source, license and notice](https://github.com/JuneYaooo/rea-video/tree/a83b78691d7225a7ad6e9afc2fe4fdc2bc5f13de)
2. [Pinned CLI documentation](https://github.com/JuneYaooo/rea-video/blob/a83b78691d7225a7ad6e9afc2fe4fdc2bc5f13de/docs/en/cli.md)
3. [Pinned evaluation](https://github.com/JuneYaooo/rea-video/blob/a83b78691d7225a7ad6e9afc2fe4fdc2bc5f13de/eval/RESULTS.md)
4. [Pinned examples](https://github.com/JuneYaooo/rea-video/blob/a83b78691d7225a7ad6e9afc2fe4fdc2bc5f13de/docs/en/cases.md)
