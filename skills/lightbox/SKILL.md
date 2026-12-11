---
name: lightbox
description: "Lightbox: 9:16 talking-head shorts, words behind the head."
---

# Lightbox

Use whenever the user says **lightbox**, `/lightbox`, *the white spotlight style*, *things behind my head*, or asks for a premium talking-head short or reel in this look (Reels, TikTok, Shorts).

A talking take becomes a 9:16 short: the user on screen in real colour 75-80% of the time with things behind their head, and a few light-grey full-screen scenes with
one real object each. Look at `reference/preview.jpg` and `reference/scenes.jpg`, then read `reference/style.md`. Edits to copy: `examples/face-mini/scenes.js`
(5.6 s, the pieces) and `examples/editing-2027/scenes.js` (55 s, the real thing).

- `LB` = `node "<this skill>/scripts/lb.mjs"`. One command, the same on Windows, Mac and Linux. Never write .sh or .bat files for this skill.
- Videos go in `~/Lightbox/<name>/` unless the user says otherwise. Tools live in `~/.lightbox`.
- On Windows use PowerShell, quote every path, `~` is `$HOME`.
- **Format: 9:16, 1080x1920.**

## Before the first video

`LB doctor`. Anything MISSING: `LB setup` (its own Python in `~/.lightbox/venv`, the speech model, the person cut-out model, the renderer and its Chrome; about 1.5 GB
once; ends with "All set"). If ffmpeg, Node or Python is missing it prints the one install command: tell the user, run it only after a yes, and on Windows run setup
again from a NEW terminal. Then once: `LB selftest` must print **SELFTEST OK** (1-8 minutes).

## What you need from the user (one message, then don't ask again)

- **Their talking take** (camera, phone or webcam; 16:9 or vertical; HDR off is best) and, if they care, which part. 25-55 s of finished video.
- Optional: 3-8 of their own finished videos (they play as tiles behind the head and inside giant words), their music file, their brand colour. Nothing else. No mid-edit questions.

## Run it

0. **A take filmed sideways** (landscape raster, portrait content, no rotate metadata): de-rotate BEFORE `LB new` — the face detector and the 9:16 crop both need an upright picture. Extract one frame, rotate it both ways (`transpose=1` / `transpose=2`), look, keep the upright one. Encode near-lossless and carry the colour to bt709 tv range once (a phone file tagged `yuvj420p` + `smpte170m` is full-range bt601: `scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv` + bt709 tags, CRF 10): rotate first, normalize once, then the pipeline treats it as a plain take. Recipe in `references/windows-run.md`.
1. `LB new <dir> <take>`. Needs about 1 GB free.
2. `LB words <dir>` (`--lang fr` for other languages): read the take (`work/take_words.txt`). Choose 40-55 s: **hook, myth or cost, turn ("now"), three things, close.** One idea only.
   **A wrong language reads as repeated filler** ("about it, about it"): the English model forced on other audio. Re-run with `--lang fr` — the small multilingual model downloads once.
   Verify suspect lines before trusting them: re-transcribe that window with `vad_filter=False, beam_size=5`; the VAD pass is the sloppier one. Then check the tail: energy above the floor after the last word is undetected speech (baked-in credits, a stray line) — set the segment end inside that silence, never after it.
3. Write `work/clip.json`: `{"title", "src": "raw/take.mp4", "segments": [[start, end], ...], "fix": {"misheard": "right"}, "frame": {"head": 0.39, "top": 0.172}}`
   (`"lang": "fr"` if needed). Then `LB cut <dir>`. **Read the words back and check every join**: a segment end that is 0.2 s long drags in the start of the
   next sentence. Put misheard words in `fix` and cut again.
   `fix` is GLOBAL per token: only correct a word that occurs once in the whole take. For a token that repeats elsewhere, leave the audio alone and carry the line as scene text instead (the scene shows the intended wording, the caption zone stays hidden there).
4. `LB frame <dir>`, look at `work/aroll_sheet.png`. 16:9 takes: the wall is extended above and the bottom falls into dark; head ~39% of the height, hair at 17%.
   Locked camera, **colour untouched**.
5. Plan every line as face, on the face, or full screen: **the user on screen 75-80%**: face with captions and something behind the head by default, 2-3 full-screen
   scenes per short (4-5 s each), the rest as split screens or glass cards. Something new every 1-2 s.
6. `LB matte <dir> 0-6.3 15.9-18.8 ...` for the behind-the-head beats only (about 4 frames a second on a fast Mac, up to 5x slower on an old PC). Look at
   `work/matte_sheet.png`: hair, hats and glasses whole, no wall fringe.
7. `work/sprites.json` = `{"name": {"src": "path to a video", "t": 3.0, "x": 0.5}}`, then `LB sprites <dir>`: the user's own videos as playing tiles (their work only, never other people's
   footage). No videos: use the take itself (`"src": "work/aroll.mp4"` at different `t`).
8. Write `comp/scenes.js` (+ `comp/edit.css` for drawn objects). Start from the examples; every time is a word's time in `work/words.json`.
9. `LB build <dir>`, `LB look <dir> 1.2,3.4,...` and **read the stills**: the middle and the first 0.2 s of every scene, every label, both ends of each wipe.
   Every `look` run DELETES `work/look` — copy out any frame you still need before re-looking. A downscaled contact sheet lies: giant words mid-rise and letters hidden behind the head read as "clipped" when they are not. Before changing a size, open the full-res frame and measure the ink bounding box, and compute the true width with `scripts/text-width.py` instead of guessing. On Windows, if `look` dies with EPERM on rm, delete `work/look` from the terminal and re-run.
10. `LB final <dir> <name> [--sfx full|soft|none] [--music <their file>|none] [--music-db -23]` → `out/<name>.mp4`, -14 LUFS.
    A `bed.wav` or `bed.mp3` in `~/.lightbox` is used as their bed every time. Never pick or download music.
11. **Colour check, always:** `LB colour <dir> out/<name>.mp4 1 5 12 ...` at face times, with and without things behind the head. Whole face within 3 levels of the raw take.
12. `LB sheet <dir> <video>`, look at it, transcribe the final once: every word must still be there.

## Components (template/lightbox.js, objects.js)

| On the face | Full screen | Marks and sound |
|---|---|---|
| `captions(words, hidden)` two words, hidden where a scene shows the words | `scene({s,e,inn:'circle'\|'white'\|'blur',out:'blur'\|'none',ground:'spot'\|'clean',gopt:{shadow:'band'\|'window'\|'blind'}})` | `label` red sweep |
| `stack` italic + bold hook | `text` it / bd, `words` per word | `pen` circle or line |
| `bigWord` behind the head, `reelsRow`, `obj` in `#behind` | `obj` + `stopwatch`, `bulb` (three.js); draw others in DOM/SVG | `select` drag box |
| `glass` card | `cutout` giant word made of clips, `tile` | `cue(t, kind)`: every component registers its own sound |
| `faceReturn(t)` after every blur-out | `split({from:'full'\|'top'})` + `.hold(scene)`, `grid`, `rings`, `leaf`, `loops` | |

Sounds: whoosh, whooshS, click, pop, tick, label, pen, paper, card, riser, hit, type. All made in code.
New objects: real 3D in `objects.js` style (black, chrome, white + the accent; `MeshBasicMaterial` for anything that must stay true red or white) or DOM with
gradients and shadows. **The object must act on the word** (the printer prints the item, the stopwatch runs, the bulb switches on).
Accent: red `#f0352b` by default; set `--acc` in `comp/edit.css` for the user's brand colour.

## Rules

- New objects about the user's own words every time; the example's receipt, stopwatch and bulb are examples, not a kit to repeat.
- One object per scene, one accent per scene, a few words per scene.
- A scene that follows a scene (`inn:'white'`) needs the earlier one to overlap 0.3 s (`e` later, `out:'none'`), or the face flashes through.
- No empty middle: whatever fills the centre arrives within ~0.4 s of the scene (grey ghost first, then fill on the word).
- Behind-the-head words: foot under the hair (y ~300, size 264-372 by letter count, at most ~92% wide). Needs a matte over those seconds. Size them from real font metrics (`python scripts/text-width.py "WORD" size` → pixel width, keep under ~1000 px): the per-char advance is ~0.6 em, so a 10-letter word caps near 160-170 px even though the band above says 264-372.
- A label or a `stack` in `#caps` is INVISIBLE while a full-screen scene covers it (scenes render at z-index 20, caps at 16): start on-face text at or after the scene's blur-out end (`e` + 0.3 s), and land scene labels by `e` - 0.6 s so they finish sweeping before the blur eats them.
- Captions and cards sit under the scenes, so wipes cover them. A word that is huge behind the head is dropped from the captions (automatic).
- Dark or saturated tiles inside `cutout`; light ones break the letters.
- Numbers on screen must be ones the user said. No invented stats or view counts. No logos or footage the user doesn't own.
- **Never change the user's colour:** no `dimRoom`, no grade; the bottom fade is only the last rows. Locked camera on the face, no slow pushes.
- If the user doesn't want sound effects: `--sfx none` (or `soft`: only the moves).

## What it can't do

- 9:16 only. The face cut-out is a person model: hats, headphones and a microphone touching the head usually stay; a picture frame right beside the head sometimes does too.
- Written for Windows and Linux too and RUN end-to-end on Windows (RTX 3050 laptop, Python 3.10 from the `py` launcher, winget ffmpeg on PATH, npx from the node dir): cut, frame, matte, sprites, build, look, final and colour all work. See `references/windows-run.md`. If a step still fails there, read the error, fix it on their computer and go on.

## Files

`scripts/lb.mjs` the one command · `cut.py` + `snap.py` cut and word times · `frame.py` 9:16 · `matte.py` cut-out · `sprites.py` tiles · `build.mjs` page · `cues.mjs` reads the sounds from the page ·
`mix.py` every sound in numpy · `colour.py` the colour proof · `template/` runtime, objects, css, starter · `assets/` fonts, three.js, GSAP, face detector · `examples/` · `reference/` · `references/windows-run.md` the validated Windows run · `scripts/text-width.py` measure a line before guessing its size.

## Livraison

Deliver the render inside the frame-accurate review engine (skill `video-review-engine`): the user reviews image by image and exports a correction brief that maps back to `comp/scenes.js` line by line — a revision is a patch, not a rebuild. Keep the editable project (`raw/`, `work/`, `comp/`) beside the delivery.
