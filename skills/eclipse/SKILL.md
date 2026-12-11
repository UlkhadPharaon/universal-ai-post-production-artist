---
name: eclipse
description: "Talking take → 9:16 poster short; black, white, one red."
---

# Eclipse

Use whenever the user says eclipse, /eclipse, the red disc style, moving posters, minimalist poster edit, Swiss / Japanese poster motion graphics,
"things behind my head", or asks for a short in this look from a take, a voice note or a script.

Moving posters on a voice, with the user talking in real colour between and inside them. Look at `reference/preview.jpg` and `reference/posters.jpg` first, then read
`reference/style.md` and `reference/guardrails.json`. Plans to copy: `examples/face-mini/plan.js` (6 s, 5 scenes, every helper),
`examples/editing-2027-face/plan.js` (50 s, 33 scenes, the real thing), `examples/ai-cant-copy/plan.js` (19 s, no face until the end).
Windows run (validated end to end on this machine): `references/windows-production.md`.

- `EC` = `node "<this skill>/scripts/eclipse.mjs"`. One command, the same on Windows, Mac and Linux. Never write .sh or .bat files for this skill.
- Videos go in `~/Eclipse/<name>/` unless the user says otherwise (`V` below). Tools live in `~/.eclipse`.
- On Windows use PowerShell, quote every path, `~` is `$HOME`.

## Before the first video

`EC doctor`. Anything MISSING: `EC setup` (its own Python in `~/.eclipse/venv`, the speech model, the two cut-out models, the renderer; about 2 GB once; ends
with "All set"). If ffmpeg, Node or Python is missing it prints the one install command: tell the user, run it only after a yes, and on Windows run setup again
from a NEW terminal. Then once: `EC selftest` must print **SELFTEST OK** (1.5-10 minutes).
- **Pin the vision stack:** the private venv is permanent, and an unpinned `pip install opencv-python-headless` can pull a new major with breaking API
  changes. After setup, check the venv's `cv2.__version__` is 4.x; if not, `pip install "opencv-python-headless<5"` before any face-dependent step.

## What you need from the user (one message, then don't ask again)

- **Their talking take** (any camera, phone or webcam; 16:9 or vertical; HDR off is best) and, if they care, which part. 15 to 60 s of finished video.
  If they don't say, run `listen` and pick the best stretch yourself: a claim, the middle, a last line that turns on one word.
- Or no face: a voice note, or a topic (you write 35-45 words for 16-18 s, a free local voice reads it).
- Optional: their own music file. Without one a quiet bed is made in code. Never pick or download a track.

## Steps

1. **Project:** `EC new V` (page + art library + starter plan).
2. **Voice:** `EC listen V --from-file <take>` prints every word of the take with its time (`work/take.txt`, waveform `work/wave_take.png`). Choose what to keep: drop
   restarts, mistakes, filler and long pauses; cut inside silences. `EC take V --from-file <take> --keep 0.4-6.1,7.0-12.3 --rate 1.035`
   (rate 1.0-1.05). This also writes `work/face.json`, so the picture follows the same cuts.
   Then `EC words V` and **read `work/words.txt`: a join that keeps 0.2 s of the next line adds a stray syllable**; re-cut until it reads clean.
   A first word at `0.00` preceded by silence is usually a phantom: whisper parks a word at the cut start when the real first syllable is ~0.3-0.7 s later.
   Trim dead head/tail before trusting the table — keep from just before the first real onset and re-run `take`/`words`.
   Put each word on the start you SEE on `work/wave_words.png`.
   **Match the transcription model to the spoken language before trusting a single word:** the default model is English-only, so it invents words in other
   tongues (a French take transcribed with it reads 'clients' where the audio says 'créateurs') and the captions then repeat the error. Pass the take's own language
   (`--lang fr`) with a multilingual model and RE-READ the list before writing a caption. A caption nobody re-checked against the model's language is a caption
   nobody verified.
   No recording: write `script.txt` (one phrase a line, `| 0.4` = pause after it) and `EC voice V`.
3. **Pictures:** for each phrase decide the ONE image that IS the line (light bulb for a head = same brain; gramophone = louder; pocket watch + draining red timer =
   no time; empty chair = nobody did it; tiny diver on a block = one thing; diving helmet = deep). Surreal joins beat stock: swap a head, fill a
   screen, shrink a figure, multiply a thing. Look in `art/` first (bust_body, bust, bulb, tv, helmet, watch_face, gramo, diver, stone, eye0, eye1, reel, panel,
   hourglass, hand, chair, typew, chimp, bino, cine, magnet, buzz, sr71, saturn, all `.webp`). More:
   `EC find V tv "television set"` → look at `src/tv.png` → `EC get V tv 3 tv` → `EC cutout V tv.jpg tv.png`. Photos on a plain ground cut best.
   Options: `--gamma 1.75` darker (for white type), `--poly` / `--drop` split or erase, `--hole` a screen, `--silhouette`.
   **Keep Commons queries to 1-3 words** ('candle flame', not 'burning candle melted wax flame') — search ANDs the words, so a phrase returns zero candidates.
   An empty cut-out (coverage ≈ 0) means the matte found nothing: the subject sits on a plain ground, or the shot is a scene rather than a thing. Recrop to the
   subject (`--crop x,y,w,h`, 0-1 fractions) and keep every piece over the matte (`--pick 0`); flat sheets (brochures, calendars) need ONE panel, not the whole
   spread. When the subject is a PLACE (stairs, a street) instead of a discrete object, swap it for a discrete object rather than fighting the model.
   **Look at every cut-out on red before using it.** CC0 and public domain only; `src/CREDITS.txt` keeps the sources.
4. **Plan:** write `comp/assets/plan.js` (see below). One scene per phrase, starting 0-4 frames before it.
   **Orientation before face.** A phone held in portrait is often STORED as 1920x1080 landscape — the head lies on its side inside the file itself, the detector
   still finds it, and every cut-out comes out rotated 90°. `ffprobe` the take and look at ONE frame before `face`: if the head is not upright, rotate the source first
   (`ffmpeg -i take.MOV -vf transpose=2 -c:a copy upright.mp4`, `transpose=1` when it lands the other way), then keep the audio path on the original file and run
   `EC face V upright.mp4`. Pivoting the picture never changes the audio or the word times, so `take` and `words` stay valid. Nothing downstream repairs a rotated
   take — the cut-outs inherit it, and the error only surfaces when someone finally looks at the finished video.

5. **Face:** `EC face V <take>` makes the real-colour footage for every `face` scene in the plan (0.6 s a frame on a fast Mac, up to 5x that on an old PC; it
   prints an estimate). Look at `work/face_sheet.png`: clean edges, cap and hair whole. Run it again when a face scene's times change (`--only 3` redoes one range).
   Budget the job and run it as a background task — face seconds take minutes on an old PC and the 600 s foreground timeout will cut it mid-range.
   If it exits "no face found in the kept parts": pip OpenCV's FaceDetectorYN can return a face count with an empty results array for the bundled
   YOLOX-form YuNet model. `facecam.py` falls back to a skin-tone face box (median of 9 samples per kept range) — that fallback is the fix; do not
   re-derive the ONNX decode by hand.
   Wrong size or place: `"head": 0.39` (head height as a share of the frame) and `"top": 0.172` in `work/face.json`.
   Needs about 2 GB of free disk.
   Photo cut-outs use a big model on computers with 14 GB of memory or more, a light one under that (`ECLIPSE_CUT=isnet` or `birefnet` to force one).
6. **Look:** `EC snap V 0.1,1.9,...` (one after the last word of every scene + one mid-scene), read `work/snap.png`. Fix: type cut off or white on white,
   covered words, words on the mouth, floating cut edges, two subjects competing, empty margins.
   When no image viewing is available, QC the snap frames numerically instead: mean luma within the world's band (light ~150-170, dark ~5-40),
   red coverage per scene type (big disc 5-20%, small accent 0.3-1.5%), a cut-out blob present, and edge density in the type zone; see
   `references/windows-production.md` for the calibrated check.
   Two QC traps learned in production: (1) **an `img` layer hides what is behind it by aspect, not by `w`** — `panel.webp` is portrait
   (1031x1500), so `w: 1000` covered the entire 1080x1920 frame and swallowed a red disc at z 8 behind it. Before sizing an image, read its
   real pixel size and compute the drawn height (w * H/W); check z-below shapes still peek out (red coverage 0 means occlusion, red paint
   a bright suspect). (2) **face captions live below y 1150** — a type-zone edge check limited to y 230-1190 false-flags every face scene;
   measure the caption band y 1150-1450 (bright-pixel share) for scenes with `face`. (3) **orientation and emptiness are invisible to numbers** — a head lying on
   its side passes luma, skin and blob checks on every metric, so confirm the head is upright on one face frame with your own eyes before the full render; and on a
   dark world measure the share of the subject zone below luma 20 — above ~60% the subject reads as lost and must be enlarged or brightened.
7. **Render:** `EC render V`, then `EC cuts V` and read `work/cuts.png`: every throw leaves and arrives the same way.
8. **Sound:** put `cues` in the plan, `EC mix V` (or `--music <their track>`), `EC finish V --name <Name>` → `out/<Name>_9x16.mp4`, -14 LUFS.
   Transcribe the finished file once: every word must still be there. Show the user the video, say how much of it they're on screen.

## The plan

`PLAN = { dur, vo, red, cutSound, cues, scenes }`. `vo` = when the voice starts; write times as `T(voice seconds)`. **Copy the helpers from `examples/face-mini/plan.js`**
(`ws`, `two`, `micro`, `hair`, `corner`, `cap`, `ROOM`, `CUT`): a scene is then 3-6 lines.
Scene: `{ id, t0, t1, world: 'light'|'dark', face, cam, in, out, lamp, groundKf, layers, type }`.
- `cam`: `{x, y, z, r}` numbers or keyframes `[[t, v, ease], ...]`, plus drift `vx vy` (px/s), `vz` (zoom/s). Hook: `y: [[0, 560], [0.82, 0, 'io5']]`.
- `in: { dir, amt, dur }`, `out: { dir, amt, dur }`: `right left up down zoom`. Defaults: in 620-900 px over 0.8 s (outExpo), out 240-760 px over
  0.3 s (in5), zoom out 2.6x. **The out of one scene and the in of the next share a direction.**
- `lamp: { t, dur, side }`: the poster starts dark and the light comes up. At most two a video. `groundKf`: fade the ground to black (eclipse).
- Layers: `{ k, x, y, d, z, ... }`. `d` = how much the camera moves it: 0 pinned margin type, 0.5 far, 0.8 red shape, 1 subject, 1.1-1.5 in front.
  Any layer: `on, off, enter: {x, y, k, dur, ease}, rot, spin, sway, vx, vy, scale, oKf, blend`.
  Kinds: `img` (shadow, bright, flip, rim), `disc`, `pie` (draining timer), `rect`, `dots` (dotted ring), `circle`, `hair`, `micro` (style `head`/`caps`),
  `pill`, `roundel`, `barcode`, `matrix`, `cross`, `aster`, `steps` (jumping square), `marquee` (giant word, `blur` in front or grey behind),
  `rings`, `live` (the user moving in black and white), `swap` (pictures changing in a screen), `wheel` (copies round a hub), `slabs` (built from slices),
  `solid` (real 3D ico / cube / octa), `filament` (bulb), `eye` (eye inside a screen, `irisOn`, `stare`), `hands` (watch), `bubbles`, `eclipse`, `html` (anything else, with `fn`).
- Type: `{ x, y, d, shadow, color, off, colorKf, lines: [{ size, x, y, weight, ls, words: [[word, t], ...] }] }`. Small line 74-108 px, big line
  122-190 px, big line's `y` = about 0.65 x the small size, offset 30-70 px in `x`. White + `shadow: true` on a cut-out, black on the bright ground.
- Cues: `[t, kind, {gain, dur}]`: `switch` (lamp), `bulb`, `static`, `ticks`, `bubbles`, `under` (bed goes underwater), `drop`, `riser`, `boom`, `shimmer`, `horn`, `pop`.
  Whooshes and low hits on cuts and the dry tick under each word are automatic.

## The face (real colour)

- `face: ROOM` (`{ base: 1 }`) = their real room, full frame. `face: CUT` (`{ base: 0 }`) = the colour cut-out on a poster ground (dark grounds work best).
- Layers with `z` under 20 go BEHIND the head, 20 and over in front. Put the top of the picture behind the head at y 150-700.
- Type goes under the chin: `cap(small, big)` (y 1215, white, shadow, `d: 1`). Never over the mouth or eyes.
- `in`/`out` of a ROOM scene: left, right or zoom, amt 200 (the room has only 210 px spare each side); `out` up or down 700 is fine. CUT scenes throw like posters.
- `face.glow` = the red rim for the eclipse. `faceMask` in the plan hides a lamp or shelf the cut-out model keeps beside them.
- Split a long poster in two: the face says the first half, the poster shows the second. Or fuse: the phrase's own picture behind the head
  (film reel, switchboard with red lights, hands round a red disc, big red X, numbered discs, bulb switching on, pocket watch, a jet flying past, pictures
  changing every 0.24 s, a giant scrolling word, a REC frame with nothing else).
- **How much face:** 50-60% of the video, never more than two face scenes in a row without a poster, and no poster stretch over 5 s. Open on a poster or on the
  user in black and white (`live`), then go to colour.
- **Never change their colour:** no black and white on ROOM or CUT scenes, no dimming, no grade. Skin within 1-2 levels of the raw take.
- The user in black and white for the hook: `EC live V <take> hook --at 0-3.6 [--rate 1.035] --crop 0.16,0.05,0.62,0.95 --height 1200`, about 5 s a frame on a Mac, one
  job at a time (up to 9 GB of memory with the big model). `t` in the plan = the video time of the first frame, so lips stay in sync.

## Rules

- One phrase, one scene, one picture, one red shape. If a poster needs explaining, change the picture.
- Black, white, warm grey, one red (`red` in the plan; the user's own colour is fine, but only one). The only other colour is the user.
- Alternate light and black. One negative-space poster (tiny subject, one small line) before the biggest one.
- Every word on its onset. Never more than 6 on screen; a line that needs more is two scenes.
- Something moves on every frame, and margin type never does. No motion blur, dissolves, flashes, glows on type.
- The eclipse once, on the last word. End on it (a short loops better), or hard cut to black with a wordmark and the sound stopping dead.
- Over 30 s: 25-33 scenes, about 1.6 s each; a list ("the captions, the cards, the 3D objects") is one fast poster per item (0.6 s).
- Vary the directions: never the same throw three times in a row. One jump cut inside a subject per video.
- Shorts-safe: type between 12% and 75% of the height, nothing that matters in the right 120 px below the middle.
- **Learn the edit, never the content:** no film stills or characters, celebrities, logos, other designers' posters. The user is only ever real footage of themselves.
- **Every illustration IS the phrase, literally.** The user rejects generic props that only loosely fit and the `art/` library reused as the plan's cast list.
  Decide the one object that IS the line, source it per phrase (CC0 / public domain via `find`), and when the library offers only a near-miss (a random object, an
  animal, a statue limb) treat that as a signal to search, not to ship.
- Margin type is real words about the video, spelled right; it's texture, so HyperFrames' "below floor", contrast and overlap notes on it are expected.

## What it can't do

- 9:16 only. Hair against a busy ground can need `--poly`; glass keeps the old ground's tint until `--gamma`/`--white` hide it.
- The face cut-out is a person model: hats, headphones and microphones touching the head usually stay, a chair back or a picture frame touching the head sometimes does too (hide it with `faceMask`, or put a layer over it).
- Windows: run end to end (venv, face cut-outs, HyperFrames render, mix). The validated path, environment fixes, timing budget and a vision-free
  numeric QC of the snap stills are in `references/windows-production.md`.

## Files

`scripts/eclipse.mjs` the one command · `facecam.py` the face in real colour · `live.py` black-and-white moving cut-out · `cutout.py` photo cut-outs · `find.py` Commons CC0/PD ·
`voice.py` Kokoro · `words.py` word times · `mix.py` bed + every effect in numpy · `template/comp` page, runtime `assets/eclipse.js`, Inter Tight, GSAP ·
`art/` cut-outs (CC0 / public domain, `CREDITS.txt`) · `assets/` face detector · `examples/` · `reference/` (style, guardrails) ·
`references/windows-production.md` the validated Windows run + numeric QC + timing.