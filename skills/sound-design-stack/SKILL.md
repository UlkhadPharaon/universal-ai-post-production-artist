---
name: sound-design-stack
description: Use when a video or motion piece needs sound design, SFX, music beds, or when the user asks to find, download, place, fabricate or judge a sound. Drives the installed trio — sons-openverse (CC0/CC BY search), real-sfx (place real sounds on the exact frame), earshot (hear, describe, judge, make sounds in code) — through one script, with the F:\AI-POST-PRODUCTION-LAB layout, the commercial-licence rule and the pitfalls that cost time here.
---

# Sound design stack

One library, three tools, one driver. Load this before any sound work; load the
named skill only for the deep detail.

| Need | Tool | Entry point |
|---|---|---|
| Find / download a free sound | **sons-openverse** | `~/.claude/skills/sons-openverse/scripts/search.py` |
| Place real sounds on the exact frame | **real-sfx** | `~/.claude/skills/real-sfx/scripts/` |
| Hear, describe, judge, fabricate | **earshot** | `earshot` on PATH (`EARSHOT_HOME=E:\EARSHOT_HOME`) |
| Do all of the above in one line | **this skill** | `scripts/soundlib.py` |

## Start here

```bash
S="C:/Users/ulric/AppData/Local/hermes/profiles/jordan/skills/media/sound-design-stack/scripts/soundlib.py"
python "$S" doctor     # library, the three tools, disk — one OK/FAIL per check
python "$S" report     # counts, credits split, free space
```

Use the **native** `C:/...` path for `$S` — a `/c/...` MSYS path is not
translated for Python and fails with `can't open file 'C:\c\Users\...'`.

## The loop

```bash
# 1. find + download (commercial filter is the default)
python "$S" search "short whoosh" --limit 4 --download
python "$S" search "glass shatter" --license cc0 --download     # no attribution

# 2. index — a sound absent from library_index.json does not exist for real-sfx
python "$S" index

# 3. read the picture, then place (real-sfx folder, PYTHONUTF8=1)
cd ~/.claude/skills/real-sfx
python scripts/from_hyperframes.py PROJECT/index.html --out work/cues.json
python scripts/suggest_cues.py work/cues.json --out work/cues2.json
#   put "video": "<abs path to the render>" into cues2.json, then:
python scripts/mix.py work/cues2.json --out result/film_sfx.mp4
python scripts/critique.py result/film_sfx_resolved_cues.json result/film_sfx_sfx_track.wav

# 4. verify the artifact
python "$S" verify result/film_sfx.mp4
```

For a plain video instead of a HyperFrames project, replace step 3's first
command with `python scripts/find_moments.py FILM --out work/moments`
(then `suggest_cues.py work/moments/moments.json`).

## Non-negotiable: commercial licence

Treat Studio Voix d'Or publication exports as commercial unless told otherwise. For open-library sourcing, use **CC0 and CC BY only** — never NC, SA, ND. Confirm any specifically requested recording and its clearance before locking the soundtrack. If the user expressly authorizes a supplied recording for a private, noncommercial test, make a separately named private review copy; keep the publication mix and export intact. Private-review permission is not publication clearance.
Use the commercial filter in `soundlib.py search`, then confirm the licence on each source's own page. If an aggregator cannot supply a result, retrieve a public HQ preview linked by the original publisher (e.g. Freesound), not a guessed CDN URL or a mirror. Label preview quality honestly; verify the downloaded file with `ffprobe`.

Record title or role, creator, source page, actual download URL, and exact licence/version in the project ledger before ingest. The library driver's downloads append to `F:\AI-POST-PRODUCTION-LAB\CREDITS.md`; for direct downloads, log the same evidence yourself. Ship the credits for used assets, including all required CC BY attribution. Clear music and recordings separately from ambience; a public link or credit is not publication permission. If original music is uncleared, use an original or appropriately licensed alternative without presenting it as the artist's recording.

## The library

```
F:\AI-POST-PRODUCTION-LAB\
  sfx\        main pack (tier main) — whooshes, hits, risers, subs, foley
  ui\         interface pack (tier main)
  music\      beds        raw\   un-triaged        credits\  per-project notes
  projects\   per-project sound work
  CREDITS.md  one line per downloaded file
```
Real SFX reads it via `~/.claude/skills/real-sfx/config.json`
(`main` → `sfx/`, `ui` → `ui/`, index `library_index.json`).

**C: is chronically full (6 GB free).** Never install models or packs there.
Earshot's 1.1 GB of models live in `E:\EARSHOT_HOME`.

## Quality gate before delivering

`critique.py` scores ten axes; **every axis must reach 8**. In practice:

- `variety` is the one that fails. It collapses to 1.0 when the picker reuses
  one file for every cut — no re-mix fixes it, only more distinct sources or
  explicit per-cue ids (`"pick": {"id": N}` in a rotation).
- `pacing` is capped by the **edit**, not the sound: a 9.5 s hole in the cut
  scores 2.4 and `texture.py` rightly refuses to fill it over music. Report it.
- `sync` and `coverage` read `n/a` without `--video` / `--moments` — that is not a pass.
- Check soundtrack identity and music audibility separately from master loudness. Audition the expected entry, a representative spoken section and the music-forward payoff from the encoded file; also measure the music stem over those exact windows (`ffmpeg -ss START -t LEN -i STEM -af ebur128=peak=true -f null -`). A compliant full mix can hide a missing recording or inaudible substitute. Flag any substitution before delivery.
  a pass.

## Pitfalls that cost time here

1. **Role matching is by file name.** `sub-a-2-secs.wav` → `misc`, not
   `sub_drop`; a hyphen (`sub-drop-sink`) does not match the regex
   `sub ?drop` in `scripts/common.py`, a space does. Rename or drop the layer.
2. **Duration gates are strict.** `max_dur: 1.2` rejects a 2.5 s whoosh. Get a
   short variant or fabricate one (`earshot sfx render ... --dur 0.7`).
3. **A thin library makes the picker repeat itself** — see `variety` above.
4. **First `earshot describe` costs ~7 min** on this laptop (CLAP load). Run it
   in the background. `measure`, `sfx`, `kit` load no models and answer at once.
5. **Never `earshot llm`** — it uploads audio to Google. No key is set; keep it
   that way.
6. **MSYS paths break Python.** Pass native `E:/...`, quote anything with
   spaces or accents, and set `PYTHONUTF8=1`.
7. **Openverse anonymous**: 20 searches/min, 200/day. The script prints what
   is left and backs off on 429.
8. **A decodable file is not yet a clean cue.** Run `earshot measure --light --out source_qc.json FILE...` to screen peaks, clipping, noise floor, and useful duration; inspect the actual selected region in context. Trim clipped sections or replace the source instead of turning a damaged recording down. For radio or public-space recordings, exclude recognizable broadcasts or other embedded works unless separately cleared.

## Fabricating instead of downloading

When the library has no short/tonal match, make one and index it:

```bash
earshot sfx list --kind whoosh                       # 35 variants, no models
earshot sfx render swish/bright -o F:/AI-POST-PRODUCTION-LAB/sfx/whoosh-swish-bright.wav \
     --dur 0.7 --apex 0.30
earshot sfx check FILE.wav                           # clicks, tails, clipping
python "$S" index
```
Name fabricated files so the role regex matches (`whoosh-…`, `sub drop …`), and
tell the user they are code-made, not recordings.

## Separating the voice: LavaSR, not ffmpeg

A VO recorded in a noisy room is not fixed by `afftdn`/`dynaudnorm` — gating alone
leaves the room audible under the words. Use **LavaSR** (Apache-2.0, ~50 MB, Vocos
bandwidth-extension + denoise, ~60× realtime on CPU, no GPU needed):

```sh
python -m venv .venv-lava
.venv-lava/Scripts/python.exe -m pip install "git+https://github.com/ysharma3501/LavaSR.git"
.venv-lava/Scripts/python.exe tools/lavasr_enhance.py in.wav out.wav 48000
```

Model call (the signature is `input_sr`, and `load_audio` returns a **tuple**):

```python
from LavaSR.model import LavaEnhance2
m = LavaEnhance2("YatharthS/LavaSR", device="cpu")
a = m.load_audio(path, input_sr=48000)
if isinstance(a, tuple): a = a[0]          # (wav, sr) — unpack or enhance() raises .dim()
out = m.enhance(a, enhance=True, denoise=True, batch=True)
```

`denoise=True` is the flag that removes the room; `enhance` alone only restores the
 top end. Verify with `astats`: the noise floor should fall to `-inf` between phrases
 (from ~−90 dBFS), and peak-normalise to −1 dBFS afterwards. Keep the result at the
 project rate (48 kHz) and feed it to the mix in place of the raw VO.

### LavaSR field notes (verified on the MSI GL66, 16 GB, ~1–2 GB free)

1. **It pads the output.** A 58.77 s input comes back 60.16 s. Re-align by
   cross-correlating 10 ms RMS envelopes (FFT) and slicing `[lag : lag+len(input)]`;
   the measured lag is 0 — the extra is tail padding, not a time shift.
2. **Chunk it when RAM is tight.** 15 s blocks through `m.enhance(...)` in a loop,
   `torch.inference_mode()`, `gc.collect()` between blocks, `torch.set_num_threads(2)`.
   A single 60 s call dies with `DefaultCPUAllocator: not enough memory` on a 11 MB alloc.
3. **`torchaudio.save` 2.11 needs torchcodec** (not installed) → write the WAV with the
   stdlib `wave` module + numpy int16.
4. **`-ss/-to` as OUTPUT options break `afade`.** The fade-out `st` is read on the
   original timeline, so a segment cut at 4.14 s with `st=1.514` renders fully silent.
   Put `-ss/-to` BEFORE `-i` (input-side, timestamps restart at 0) and the fades land.
   Symptom: every segment of one file silent while another file built with the same
   code is fine — check per-segment `astats` peak, not just the concatenated file.
5. **Loudness for a VO deliverable:** two-pass `loudnorm` to −16 LUFS, TP −1.5 dBTP,
   LRA 11, `linear=true`; verify with `ebur128=peak=true` on the encoded MP3, not the WAV.
6. **Prove the cut didn't clip words:** transcribe the delivered MP3 with
   faster-whisper and read the segments back; a mid-word break shows up immediately.

Do not add a second denoiser on top — LavaSR's output is already clean, and stacking
gates makes the voice pump.

## Verify before claiming

`python "$S" verify FILE.mp4` prints streams **and** EBU R128 loudness. A mix is
not done until the file exists, probes, and the critique's axes are read.

The delivered master resolves to 1920×1080, 25 fps, h264/aac, ~101 s,
final −11 LUFS true peak −0.4 dBTP; typical SFX track has 80+ cues from
≥30 distinct source recordings, CC0+CC BY credits ship with delivery.