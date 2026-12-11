# Windows production run (validated end to end)

The skill was written on a Mac; this file is the validated Windows path on this machine (old laptop, RTX 3050 class), with the timing budget and a
vision-free QC method for the snap stills.

## Environment

- Discover interpreters with `py -0p` before anything else. The Microsoft Store `python3.13.exe` stub is listed but cannot spawn — it fails
  "Unable to create process", so `py -3.13` is a dead candidate; the venv base lands on a real 3.10/3.12 install. Run `setup` from a fresh terminal
  when it says so.
- Put the ~2 GB toolchain on a drive with room: `export ECLIPSE_HOME="F:/path/_eclipse-tools"` before `setup`/any `EC` call when the home drive
  is short (a venv + two cut-out models + whisper + the HyperFrames Chrome is the bulk). Projects can live anywhere; prefer the roomy drive.
- git-bash works for every `EC` command with native `F:/...` forward-slash paths — the "use PowerShell" line is a convention, not a requirement.
- After setup, verify the venv's `cv2.__version__` is 4.x. An unpinned `pip install opencv-python-headless` can pull a new major whose API breaks
  (`CascadeClassifier` gone, detector kwargs renamed); downgrade with `pip install "opencv-python-headless<5"`.

## Timing budget (this class of machine)

- `EC face`: budget ~15-20 min for ~19 s of face ranges (ROOM + CUT), ~4-6 min of that per second of CUT range (the BiRefNet pass runs per frame).
- `EC render`: ~4 fps at 1080x1920 — a 43 s piece (≈1317 frames) is ~5-6 min at `-q delivery`.
- Both exceed the 600 s foreground timeout: run them as background jobs with notify and poll, never re-run a half-finished face job to "check" it
  (it restarts every range from zero).

## Voice prep

- Trim dead head and tail before believing the word table: a first word printed at `0.00` with silence before the first syllable is usually a phantom
  (whisper parks a word at the cut start). Keep from just before the first real onset and re-run `take` + `words`.
- When `work/wave_words.png` cannot be viewed, snap every word start to the waveform programmatically: 20 ms RMS envelope, a rise through ≈-32 dB
  within ±0.33 s of the printed time is the onset. The enforced-caption word list should come from that table, not from raw whisper output.
- Verify uncertain words against the audio before putting them on screen: re-transcribe the phrase with `initial_prompt` set to each competing reading
  and caption only what is acoustically real. Rule of thumb: caption strong syllables; a weak blip (~80 ms) before a final word is a compressed
  article or connector — leave it uncaptioned rather than inventing a word.

## Numeric QC of the snap stills (no image viewing needed)

Run `EC snap` with one time after the last word of every scene plus one mid-scene, then check each frame numerically:

- **World band:** mean luma ≈150-170 on light posters, ≈5-40 on dark ones. A light still below ~130 means something large and dark covers the ground.
- **Red coverage:** a big disc/ring reads 5-20% red pixels; a small accent disc 0.3-1.5%; a drained pie timer lands near 0.1%. A LIGHT poster with
  red under ~1% breaks the one-red-shape-per-light-poster guardrail — add the shape to the plan.
- **Type zone:** y 230-1190, x 80-1080 — mean horizontal gradient ≥ ~1.2 says words are actually rendering in the band.
- **Cut-out presence:** a large dark-or-bright blob away from the margins; on dark worlds check for a BRIGHT subject only (darkness is not a subject).

## Face geometry sanity

`EC face` prints one summary line (`take WxH matrix range  scale S  x0 X  picture y Oy..Bot`). For a 16:9 take: the scale should be ≥~1.5 (the head
is meant to fill ~39% of the frame), `x0` must leave ≥ W/S px of the take on both sides of the visible strip, and `Oy` negative but >-600 puts the
head top near 17% down. If the framing is off, override with `"head"` / `"top"` in `work/face.json` rather than re-cutting the voice.

## Known dead end

Do not re-derive the bundled YuNet ONNX decode in onnxruntime: the file is the YOLOX-form export (cls/obj/bbox/kps per stride) and the raw head values
do not match the documented decodes; the attempt burns an hour for nothing. The skin-tone fallback is already shipped in `facecam.py` — if
`EC face` reports "no face found", that path is the fix.

## Handoff

After `EC finish`, generate the frame-accurate review page beside the deliverable (relative video reference) — see the `video-review-engine` skill —
and deliver the correction brief from its export rather than re-cutting blind.
