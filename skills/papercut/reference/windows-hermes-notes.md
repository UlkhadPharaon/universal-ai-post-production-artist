# Windows / Hermes install + pitfalls (validated 2026-12-06 on the EP01 Maulana Podcast intro POC)

## Install (Windows native, no WSL needed)

- `setup.sh` assumes rsync and a Unix venv layout (`bin/python`) — neither exists in git-bash. Native equivalent:
  `cp -r skill/papercut <skills-dir>/papercut`, then `py -3.x -m venv .venv` and
  `.venv/Scripts/python.exe -m pip install numpy scipy pillow soundfile faster-whisper`. Checks: ffmpeg + npx on PATH.
- `py -3.13` can resolve to a broken Microsoft Store stub ("Unable to create process"). Use the real interpreter
  (`py -0p` lists paths; the pythoncore-3.14-64 install worked — faster-whisper 1.2.1 installs clean on 3.14).
- Fonts: Helvetica Neue does not exist on Windows. The `build_band.py` @font-face lines carry a `local('Arial')`
  fallback (Arial is the standard Helvetica stand-in; deterministic on every Windows render). Patrick Hand and
  Barlow Condensed ship as woff2 and work everywhere.
- `mix.py` / `sfx_lineup.py` resolve `sfx/` relative to the script location (not `~/.claude/skills/papercut/sfx`).

## Pitfalls (hit during the POC — all fixed, keep the fixes)

1. **faster-whisper + PyAV ≥ 15 (Python 3.14)**: `av.open(..., metadata_errors=...)` raises TypeError.
   `transcribe.py` now falls back to soundfile → 16 kHz float32 array (faster-whisper accepts arrays natively).
2. **fetch_images.py leaves 0-byte files** when a download fails (it opens the file before the request raises).
   Validate candidates with PIL before use — the project `gen_web_assets.py` `pick()` skips unreadable files and
   falls through k+1..k+3. Run fetches with `PYTHONIOENCODING=utf-8`: the final print loop crashes on a cp1252
   console when a Commons title contains exotic characters (downloads and credits.json still complete).
3. **`raw()` outside `card()` is ungated**: elements added with `raw()` need their own `data-on`/`data-off`;
   inside `card(inner=...)` they inherit the card's window. An ungated slab/HUD showed on every frame of the
   pilot and covered the speaker's face.
4. **Whisper tokens carry punctuation**: the same word appears as `énergétique` and `énergétique.` depending on
   position. Match words by (token, approx time), never by index; cross-check mishearings against a second
   transcription pass (e.g. an audit SRT) before writing the plan.
5. **Multicam sources**: the style assumes one talking take. For a multicam podcast edit: map the camera cuts
   (2 s contact sheet + a 10% drawgrid overlay to measure face position per setup), build talk files PER camera
   portion (crop each portion so the active speaker's face lands in the right half, left 45% free), and give
   `video()`/`slices()` an explicit media-start (`m0` = portion start on the source timeline).
6. **HyperFrames on GPU-poor machines**: parallel workers can fail BeginFrame capture — the screenshot-mode
   fallback completes the render; cap with `--workers 3` if it is flaky. The `font_face_local_only` lint ERROR
   is expected with host-font @font-face (local()-only sources); the render continues without `--strict`.
7. **`line_unread` warnings ARE the style**: the checker wants closing lines held ≥ 2 s; Papercut cuts words at
   0.65–0.8 cuts/s by design. Warnings ≠ defects — only errors and runtime issues block.

## POC numbers (EP01 intro, French, 2026-12-06)

- Source: 24 min 47 s multicam podcast → 57.56 s intro segment → 58.90 s band (1.34 s grid outro).
- 33 shots, 226 elements, 112 word cues, 19 cards, 13 speaker shots, 354 audio cues, master -14.1 LUFS.
- 15 Wikimedia slots (59 images) + a 16th Muybridge slot; 2 slots died (0-byte) and were refetched under new names.
- Render: 6 s pilot ≈ 2 min 23 s (5 workers, screenshot fallback) → full 1767 frames estimated ~20-25 min at `--workers 3`.