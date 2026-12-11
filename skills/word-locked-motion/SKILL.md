---
name: word-locked-motion
description: Cut motion graphics to the exact word in a voice-over.
version: 1.0.0
author: Jordan
license: MIT
metadata:
  hermes:
    tags: [motion, sync, voiceover, subtitles, animation]
    related_skills: [hyperframes-render-recovery, subtitle-edit]
---

# Word-locked motion graphics

## When to Use
Use when a VO-driven explainer feels late, when the voice talks about something
already gone from the screen, or when animating to a script's guessed beats
instead of the real voice.

## The rule
Never animate to a beat you invented. Transcribe the VO at **word level**, then pin
every visual event to the word that names it. If the voice says "pinch" at 46.36,
the pinch lands at 46.36 — not at the nearest bar line.

## Why the delay happens
A camera move written as `{ t: <the word> }` **leaves** on the word and arrives
late. The fix is a pre-roll: start the move ~0.45 s before the word so it
*arrives* on it.

## Procedure
1. **Transcribe word-level.** `faster-whisper` with `word_timestamps=True`, or any
   ASR that emits per-word `s`/`e`. Keep the JSON — it is the single source of truth.
   On a machine without `faster-whisper`, the installed `whisper-cli` reaches the same
   granularity with `-ml 1 -osrt` (one word per cue); see `subtitle-edit` for the exact
   command. Whisper emits BPE subtokens, so a "one word per cue" SRT splits French words
   mid-token ("résult" + "ats", "fix" + "ais"): **merge subtoken cues into whole words first**
   — consecutive cues that overlap or sit <80 ms apart belong to one word; the merged word
   keeps the first token's start and the last token's end. Then group words into phrases by
   ~0.55 s gaps plus sentence-ending punctuation.
2. **Correct the proper nouns.** ASR mangles names (Cellab to CellLab, Celly to
   selling, Three.js to 3.js). Fix the text, keep the timings.
3. **Build a `T` map** of named word times (`T.pinch = 46.36`) and reference those
   everywhere. Never type a raw second into a scene.
4. **Pre-roll the camera**: `const pre = t => Math.max(0, t - 0.45)` and wrap every
   camera key. Objects can fire exactly on the word; the camera must anticipate.
5. **Add a metronome mark** — a small tick that lands on each named word. It makes
   the sync visible and exposes any drift immediately.
6. **Verify by measurement, not by eye**: decode the master to 16 kHz mono, compute
   RMS in 0.5 s windows, and confirm every window inside a spoken line is above the
   noise floor. Quiet windows should cluster only at sentence boundaries (breaths).

## Pitfalls
- A single zero crossing—even after the ASR postroll marker—is not silence. Use full ASR segments to locate the last scripted phrase and disposable sentence, then inspect contiguous 5–10 ms PCM windows on both sides. Trim only in a sustained near-silent valley between their actual waveforms, ideally at least 90 ms near the floor; if narrower, require clear separation on both sides and a human check of the tail, or retake. Preserve the speech prefix byte-for-byte; add separate zero padding after the cut, not a fade over the last phoneme. Do not lock a cut or fix cue wording until the review WAV is approved.
- A cue on a beat where nothing changes on screen reads as a sound with no cause.
- Re-timing text without re-timing the camera just moves the problem.
- The last 10 s of a dense page often OOMs the renderer at full buffer scale; drop
  `S` for that tail only (invisible on a static end card).
- Frame 0 must already carry a mark — it is the thumbnail on social players.

## Audio chain that survives contact with a real recording
- **Denoise with LavaSR, not with ffmpeg filters.** `pip install
git+https://github.com/ysharma3501/LavaSR.git`, then `LavaEnhance2("YatharthS/LavaSR",
  device="cpu")` and `enhance(load_audio(f, input_sr=sr), enhance=True, denoise=True,
  batch=True)`. ~50 MB, 60x realtime on CPU. Measured on a noisy VO: noise floor
  -90.3 dB -> -inf, true silence between phrases. `load_audio` returns a tuple; take
  `[0]`.
- **Duck the bed under the voice** with `sidechaincompress` keyed from the VO, not by
  hand-drawn volume automation: `[vo]asplit=2[vo][sc]; [bed][sc]sidechaincompress=
  threshold=0.05:ratio=6:attack=25:release=320`.
- Master to -14 LUFS / -1 dBTP with `loudnorm=I=-14:TP=-1.0:LRA=11`.
- A 286-cue foley pass overflows the Windows command line: render it in batches
  (~60 inputs each) into stems, then `amix` the stems.

## Verification
`ffprobe` for A/V start offsets (both 0.000), `loudnorm` for -14 LUFS / -1 dBTP,
and the RMS-vs-transcript check above. Report the measured numbers, not an impression.
