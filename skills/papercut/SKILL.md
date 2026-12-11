---
name: papercut
description: "Papercut: a talking-head or podcast clip cut like an editor's portfolio reel, loud with motion — graph-paper and black grid cards spelling the line word-by-word on the spoken word, web archive pictures, one red #D22836 keyword per card, all sounds made in code, -14 LUFS. The 16:9 talk sits in a black 9:16 reel; makes 9:16 and 16:9 on this computer, $0. Learned frame by frame from joshrenders' reel. Use whenever the user says papercut, the podcast edit, the paper style, the joshrenders style, graph paper cards, or asks for this style."
---

# Papercut

Papercut was learned frame by frame from one reel (joshrenders, "POV: I fixed your podcast") with Reverse Engineer, then pushed
past it: about twice the reel's motion and sound hits. Pacing (0.65-0.8 cuts a second), moving shots, held frames and loudness
still match the reel. Working code to copy for your next video: `examples/decisions-1111/` (a talking take) and
`examples/hormozi-reps/` (a podcast clip).

**Format: both.** The reference's content is a 16:9 band (1080x608 at y=656) on a black 9:16 reel. Build once at 16:9
(1920x1080), deliver the 9:16 (band on black) and the 16:9 (band full frame). Never crop one into the other.

**Ulkhad overrides (validated 2026-12-06, EP01 hook intro — his explicit rules, these win over the defaults above):**
- **The 9:16 deliverable is FULL-FRAME 1080x1920, NOT a band on black.** Re-crop the speaker from the ORIGINAL source to vertical (face centred, e.g. `crop=608:1080:x:0`), and adapt every element to the narrow canvas: captions WRAP (`white-space:normal; max-width`), never clip; keywords/corners repositioned; the talk re-framed, never letterboxed. Build the vertical as its own composition (band_v), not by cropping the 16:9 render.
- **Transcribe with Subtitle Edit** (whisper-cli large-v3-turbo + silero VAD, `-l fr`), and let the SRT choose the segment. Pick a **complete 30-60 s hook passage** — a shocking or important moment with a full arc (negotiation → thesis → emotional peak → climax). NEVER just take the start of the video; that is lazy work and he refuses it.
- **Captions REPLACE, never overlap**: sequence same-role units so caption N ends when caption N+1 begins (a `content_overlap` check error otherwise). Fix whisper mis-hearings against the SE segment SRT (e.g. batte→herbe, guère→guéri, magnifique→magnétisme).
- **SFX come from the real-sfx library** (sound-design-stack skill: `from_cues.py` typed cue list → `mix.py` → `critique.py`), placed on the exact frame — NOT made in code. The builder's design-time moments (impacts, word/flick times, card cuts, slices, burst, grid) become the typed cue list: papercut theme → `paper` role for card cuts/mid impacts (light, no sub), `hit` reserved for the biggest moments, `whoosh` for speaker returns/dark cards, `pop`/`chime`/`click`/`tick` (uisfx) for words/red/stickers/grid.
- **An intro carries a music bed** (dynamic, cinematic, suspenseful) — not effects-only. Duck it under the voice, dip under dark cards, swell into the finale.
- **Podcast voice stems are quiet (~-28 LUFS integrated)**: normalise to ~-18 LUFS (`loudnorm=I=-18:TP=-2.5`) before mixing, or the mix lands ~-17 and music dominates. Then `--voice-safe --voice-depth deep --loudnorm --sfx-trim-db 1.5` reaches -14 LUFS with the voice clear (speech axis ≥8).
- MSYS `$PWD` (`/f/...`) breaks native Python/libsndfile — always pass native `F:/...` paths as `PAPERCUT_PROJECT`.
**No hook of the editor's screen.** The reel opens on the creator filming their own monitor to show they made it. That's the creator, not the
edit. Papercut opens straight on the edit.

Read `reference/study-joshrenders.md` first (look, type, every transition frame by frame, beat map, sound), then
`reference/notes-01.md` (one line per cut). `reference/targets.json` holds the measured numbers the edit is scored against.

## What you need from them

- A talking take, any framing. Papercut reframes it into two shots with the face in the right half (wide: crop 87% from the
  left edge; close: crop 69%), so the left 45% stays free for captions and prints.
- No music by default (effects only). If they want a bed, set `PAPERCUT_MUSIC=/path/to/bed.wav` (48 kHz) before `mix.py`.
- Nothing else: the card pictures come from the web (below). Never their face on the cards.

## How to run it

**On Windows/Hermes, read `reference/windows-hermes-notes.md` first** (native install paths, the PyAV fallback in transcribe.py,
multicam-source adaptation, render pitfalls — validated on the EP01 intro POC).

Start a project folder and copy `examples/decisions-1111/` into it (`scripts/`, `band/assets/papercut.js`). That code is one real
20 s video, so rewrite its timings, words and picture lists. Run every script from the project folder (or set
`PAPERCUT_PROJECT=<folder>`). Python (Hermes/Windows install): `C:/Users/ulric/AppData/Local/hermes/profiles/jordan/skills/papercut/.venv/Scripts/python.exe`
(numpy, scipy, Pillow, soundfile, faster-whisper); add `-I` when a script reads downloaded files. Renders: HyperFrames (`npx hyperframes`), local, free.
Copy the fonts too: `mkdir -p band/assets/fonts && cp <skill-dir>/assets/fonts/*.woff2 band/assets/fonts/`
(Patrick Hand and Barlow Condensed, SIL Open Font License). The main type is Helvetica Neue, built into every Mac.

1. **Voice first.** Cut the stretch, transcribe with word times (`scripts/transcribe.py work/voice.wav work/words.json`), check each word start on the
   waveform (whisper merges short words). Write the voice WAV and the two framings, same length. **Grade: as bright as the raw take** (`eq=contrast=1.04:saturation=1.06,colorbalance=rs=0.02:bs=-0.02`), no darkening, no vignette.
2. **Plan every line** as speaker / paper card / dark card (reel: speaker 48%, paper 39%, dark 14%; cut away from the face within
   3 s; ~0.8 cuts a second). Give **every word a picture or a move**: what the word means, shown with a real archive picture.
3. **Get the pictures from the web:** `python3 -I scripts/fetch_images.py work/dl slot="search words" ...` searches Wikimedia
   Commons, keeps public-domain/CC files only, downloads 4 thumbnails per slot plus `credits.json`. One worker at a time:
   Commons answers 429 to parallel requests and blocks original files for a while (thumbnails still work).
   Look at a contact sheet, pick, then `scripts/gen_web_assets.py` makes the prints (black-and-white with grain; colour only
   for the one colour collage and one centre photo; objects on white become multiply cut-outs on paper).
   Write `IMAGE_CREDITS.md`: CC BY / BY-SA pictures need the credit in the description when it's published.
4. **Write the plan** in `scripts/build_band.py` (writes `band/index.html`). The vocabulary (all on the spoken word):
   - Type: `word(fx='pop')` one word at a time, Helvetica Neue Medium, ~13% of the band tall, left of the face; `fx='flick'`
     bar 2 frames → grey → red sweep → white; `fx='bardark'` on paper; `fx='grey'`; `fx='rgb'` RGB split for the colour word; lockup
     (small word over the big flicker word) on the first shot.
   - Motion keyframes `kf=[[dt,x,y,scale,rot,opacity(,scaleX)],...]`: `POP` (overshoot), `SLIDE`, `DEAL` (prints flying in,
     rotated), `DROPIN` (bounce onto a line), `BURST` (pictures exploding out of a word), `LINE` (a red rule drawing on).
   - Cards: `card('paper'|'grid'|'flat')` with a 5% push; the portal (tall rect → cross → 5 cells → 11-cell circle, a picture every
     2 frames) with a red ring drawn round it; the orbit (photo or film sequence in the middle, handwriting words at the corners);
     `seq` film frames (Muybridge) with sprockets and a timecode; `zoomthru` nested pictures with `speed` lines; the colour collage.
   - On the speaker: `sticker()` prints on paper stuck beside the caption; `slices()` the frame splits into strips that slam in
     on a cut word (`scope` cinemascope bars exist in the runtime but stay off the speaker's shots); design guides (`line`, `label` type-on: W/H, X/Y, BASELINE) when the line is about
     size or place; a spinning record on "music"; `hit(t, amp)` impact shake on every big moment.
   - The outro: every picture snaps into a grid one a frame, the key word slams on top in red.
5. **Render** `cd band && npx hyperframes check && npx hyperframes render -o ../work/band.mp4 -q delivery`.
6. **Sound** (`scripts/mix.py` cue sheet): the drop on frame 0, a thump on cuts to paper, the mask hit on the portal,
   whoosh+boom back to the speaker, sub booms on card changes, a click on every bar, sticker,
   line and landing picture (quieter for piles, grids and portal flips), a pop on 3 of 4 words, the ding when a word turns red
   or a sound is shown, bleeps under typing and waveforms, glitch ticks on flickers, slices and snips. The bed stops for a beat
   before a slice, drops out under the quiet black card and under the big line, and slams back on the hit. No riser into the drop. Voice at the reel's
   level, bed 11.5 dB under before effects, master -14 LUFS, true peak -1 dB.
7. **Assemble** both shapes with ffmpeg (lines in `examples/decisions-1111/README.md`, no hook).
8. **Check** 2 frames either side of every cut plus every flicker, portal and slice, frame by frame. A sticker that
   outlives its shot into a slice, or an empty first frame on a card, is the usual miss.

## Caption placement is measured, not guessed (EP01 v3 lesson)

Text-over-speaker is a GEOMETRY bug, not a styling one. Never place a caption column by eye:

1. **Grid-measure the actual talk asset**, not the source frame: `ffmpeg` one frame of the
   cropped `talk_*.mp4`, draw a 5%-step grid with magenta % labels, and have vision report the
   face centre plus the leftmost/rightmost % where ANY body part appears. Crop decisions change
   those numbers, so measure the file you ship.
2. **Solve the crop, then the column.** Body-left at `B%` means the caption column must end
   before `B%`. If `B` is too small to clear a readable column, re-crop to push the speaker
   outward — do not shrink the type until it is unreadable.
3. **Give each camera its own side.** Host cutaway (body near a frame edge) -> words on the
   opposite side; two-shot guest at ~75% -> words left. A per-shot `cap_h`/`cap_v` override in
   the shot dict beats one global caption position.
4. **Speaker red keywords belong in the caption column too**, stacked below it (cap y, then
   spk_red y + ~240 px). A centred red word on a speaker shot lands on their body every time.
5. **Handwriting corners need `wrap`**, or two long corner strings meet in the middle of a
   paper card. Set `hand_wrap` ~ frame_width/2 so tl and tr can never touch.
6. **Stickers and photos are obstacles too.** Check every `sticker`/`img` rect against the
   caption column and the speaker's body before rendering.
7. **`.lab` headers must wrap.** `white-space:nowrap` with no `max-width` silently truncates
   long hook labels ("LE MOMENT D'ÉC_"). Give the label `max-width: frame - 2*margin`.
8. **Budget the closing line.** A film ending on its last spoken word trips `line_unread`
   (0.7 s vs the 2.00 s closing floor). Add a short dark grid card after the last shot holding
   the final keyword — it fixes the floor and gives the intro a real ending.
9. **Trimming the film means re-cutting everything downstream**: voice (`atrim` + `loudnorm`),
   `env.json` (frame count = DUR x fps), the music window, and the SFX sheets. A stale
   `env.json` or a 45.7 s music stem under a 36 s film is silent breakage.

## Rules

- Learn the edit, never the content. None of the reference's footage, faces, photos, words or sounds. The sounds in `sfx/`
  are made in code (`scripts/make_sfx.py`), free to use anywhere.
- **No screen-recording hook** of the edit on a monitor; open straight on the edit.
- **Pictures from the web, never the speaker's face** on the cards. Archive and public-domain pictures that mean the word.
- **Way more animation than the reel**: every word gets a picture or a move, every move gets a sound. Don't trim back toward
  the reel's density.
- **Never darken the speaker's shots**: no moody grade, no vignette, no black letterbox bars over them. The reel's dark warm
  podcast look does not carry over.
- **No music by default**: effects only. Add a bed only when they ask (`PAPERCUT_MUSIC`). If there is one, keep it out at the
  start and drop it in on a big beat partway (the Hormozi example drops it on "100 repetitions"), not on frame 0. No ~2 s
  voice-only silences on important lines.
- **No risers** (`prerise`, `riser_drop`, `swish` exist only so old cue sheets run). `drop.wav` starts on the hit.
- When a sound is in question, `scripts/sfx_lineup.py` makes `work/Papercut-Sound-Lineup.mp4`: every effect numbered, played
  alone, with where it sits.
- One red (`#D22836`) per card. One colour collage per video; other pictures black-and-white (one colour centre photo is fine).
- Never slow-push or zoom a speaker shot. Static punch-ins and impact shakes are fine.
- No captions at the bottom centre, no caption boxes or strokes, no cross-dissolves, no flash frames.
- Pictures under CC BY / BY-SA need their credit in the video's description: `work/dl/credits.json` has every one.

## Files

- `reference/` the study, cut notes, targets, sources
- `assets/fonts/` Patrick Hand (handwriting) and Barlow Condensed, with their OFL licences
- `examples/decisions-1111/` the first video (a talking take): scripts, word times, README with the ffmpeg lines, `IMAGE_CREDITS.md`
- `examples/hormozi-reps/` a podcast clip: how the clip was found and cut, the plan, credits
- `scripts/papercut.js` the runtime: every effect as a function of time (bars, flicker, rgb, keyframes, portal, seq, zoomthru, spin, draw, type, rings, speed lines, slices, scope, push, dust, timecode, waveform, impacts)
- `scripts/build_band.py` the plan → `band/index.html`; `scripts/gen_assets.py` paper, black grid, dust
- `scripts/fetch_images.py` Wikimedia Commons search + credits; `scripts/gen_web_assets.py` prints, cut-outs, film frames
- `scripts/mix.py` the cue-sheet mix and master; `scripts/transcribe.py` word times (faster-whisper)
- `sfx/` 22 sounds made in code by `scripts/make_sfx.py` (pops, clicks, booms, thump, drop, ding, bleeps, glitch); re-run it to rebuild them
