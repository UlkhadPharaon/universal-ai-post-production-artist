# Live engine — topic carousels and finished carousels brought to life

A **live carousel** is a normal carousel post where each slide is a short MP4 instead of a still image: 1080x1350,
30 fps, its own sound, and a **seamless loop** of whole 120 BPM bars (4, 6 or 8 s). People swipe, every slide moves,
and the music carries on from one slide to the next. Everything is local and $0: HyperFrames (open-source HTML →
video, run through `npx`), GSAP, Node.js, ffmpeg, Python with numpy + opencv, free OFL fonts (bundled), and music
made in code (`../../shared/audio/soft_bed.py`).

`ENGINE` below = this folder (`<motion-carousels>/engines/live`). Every script finds its templates relative to its
own location. Run Python through `ENGINE/scripts/py` (it picks the interpreter setup prepared).

| the user gives you… | mode | input |
| --- | --- | --- |
| a topic, an idea, notes, a niche ("a carousel about…") | **motion** | a topic (+ optional theme, slide count, CTA keyword) |
| images: finished slide PNG/JPGs, an exported carousel, a folder of slides | **photo** | the slide images, in order |

Defaults when the user doesn't say: 4 slides (hook, two value slides, CTA), the `cobalt` theme, the user's language,
a "comment KEYWORD" CTA. Projects go where the router/user says, else `~/motion-carousels/<short-slug>/`.

## 0. Setup (once per machine)
```bash
bash ENGINE/scripts/setup.sh          # prints "All set"; safe to re-run (~3 s when cached)
bash ENGINE/scripts/selftest.sh       # renders the motion demo + a photo-mode demo, checks sound; "SELFTEST PASSED"
```
setup checks Node 22+, ffmpeg and Python 3.9+, reuses a Python that already has numpy + opencv (writing
`ENGINE/.python`) or builds a private venv in `ENGINE/.venv`, and downloads HyperFrames' headless Chrome once.

## 1. MOTION mode: topic → new carousel
```bash
OUT=~/motion-carousels/<slug>
ENGINE/scripts/py ENGINE/scripts/new_carousel.py "$OUT" --theme cobalt|tomato|forest|noir \
    --title "<series name>" --caption "<post caption>" [--mood bright|warm|calm|dreamy|pop|lift|night]
ENGINE/scripts/py ENGINE/scripts/render_all.py "$OUT"     # audio → sound check → build → check → render → QA files
```
1. **Scaffold.** The template is a complete, working 4-slide carousel ("Motion Design 101": one orange ball teaches
   with its motion). Rendering it unchanged is a valid demo of the target quality (`--only 01-hook`).
2. **Concept.** Read `references/house-style.md` and `references/slide-recipes.md`, then rewrite `BRIEF.md`,
   `STORYBOARD.md` and the copy in `frame.md`. The strongest concepts have **one protagonist object** that belongs to
   the topic and proves every point by moving (a coin for money, a cursor for UX, a dumbbell for fitness). Write the
   storyboard beats as times on the 0.5 s beat grid.
3. **Build the slides.** Edit `src/*.html` and `shared/*`, never `slides/` (build.py regenerates it). Keep each slide's
   chrome: top bar, small line / BIG WORD / small line, bottom triplet, timeline ruler. Read `references/engine-api.md`
   before touching `render(t)`. If you rename/add/remove slides, update `"slides"` in `carousel.json`, the `0N / 0M`
   counters, the ruler's `frameStart`, and the `SLIDES` list in `audio/make_audio.py`.
4. **Sound.** Retime the events in `audio/make_audio.py` so every sound lands on the frame its visual happens
   (read the times off `render(t)`). The music itself comes from `carousel.json → sound` (seed, mood): a soft piece
   of its own for every carousel. See `references/sound-design.md`.
5. **Render and QA** (section 3). Expect 30–60 min of your work per carousel (mostly design and QA); the render is ~2 min.
6. Themes: `cobalt` (default), `tomato`, `forest`, `noir`; or write a custom 8-token palette into `theme.json`
   (see `references/house-style.md`). Use different themes for carousels shown side by side.

## 2. PHOTO mode: finished slides → brought to life
```bash
OUT=~/motion-carousels/<slug>
ENGINE/scripts/py ENGINE/scripts/new_carousel.py "$OUT" --mode photo --images 01.png 02.png …   # in slide order
cd "$OUT" && ENGINE/scripts/py prep_photo.py [--cutout]      # --cutout when a person or product should pop forward
ENGINE/scripts/py ENGINE/scripts/render_all.py "$OUT"
```
- **Input:** the slide images in order (a folder: sort by filename, skip contact sheets and files starting with `_`).
  Non-4:5 images are centre-cropped to 4:5. Try it on the bundled samples: `ENGINE/samples/photo/01.jpg … 03.jpg`.
- **Layers:** `prep_photo.py` splits each slide into a still-held layer (text, faces, objects, UI) and a moving sky.
  `--cutout` cuts the person/product out (HyperFrames' free local remover, ~170 MB once) so they pop forward on the
  hit; type printed **over** the person is kept on a static layer above the cut-out automatically (no smear, no ghost).
  A cut-out covering most of the frame (no person) is dropped.
- **LOOK at every `prep/NN_maskvis.jpg`:** red = held still, green = text lines, blue = headline, magenta = type over
  the person. Sky, gradients and plain backgrounds should be clear; text, faces, objects, UI red. Fix with
  `--headline NN=x0,y0,x1,y1[:light|dark]` (wrong headline), `--subject-box NN=x0,y0,x1,y1` (one person out of a
  crowd), `--edge` / `--busy` (see `references/photo-mode.md`), or edit `assets/NN/geo.json`.
- **Direct the motion** in `carousel.json → cues.NN`: `dur`, `hits` (the one big moment, on the beat), `shine`
  sweeps, `sky` drift, `motes`, `extrude` (a 3D pop behind the headline), `hitAt`, `push`. The defaults work; give each
  slide one moment that fits what it says (a count-up on a stat, pills lighting in sequence, a cursor pressing the
  CTA): recipes in `references/photo-mode.md`. Custom moments go in `src/NN.html`, their sounds in `extra()` of
  `audio/make_audio.py`.
- **The promise:** frame 0 of every slide IS the user's image (only fine grain added). `render_all.py` checks it
  (`renders/frame0-check.txt`: whole frame + worst 40 px tile inside any text box; grain is ~5–13/255, a smeared word 30+).

## 3. Render, check, deliver
```bash
ENGINE/scripts/py ENGINE/scripts/render_all.py <dir>                       # everything
ENGINE/scripts/py ENGINE/scripts/render_all.py <dir> --check-only          # build + HyperFrames checks, no render
ENGINE/scripts/py ENGINE/scripts/render_all.py <dir> --only 02-easing --no-check
```
| output (inside the project) | what |
| --- | --- |
| `renders/slide-<name>.mp4` | one MP4 per slide, 1080x1350, 30 fps, H.264 + AAC: post them in order as one carousel |
| `renders/contact-sheet.jpg` | top row = frame 0 of every slide (what people see after a swipe), bottom row = mid-slide |
| `renders/seams/<name>.jpg` | last frame \| first frame, to check the loop |
| `renders/frame0-check.txt` | (photo) frame 0 vs the original image, `ok` or `CHECK THIS SLIDE` |
| `preview.html` | a local Instagram-style swipe preview (open it for the user) |

QA before calling it done (details in `references/render-qa.md`):
1. `render_all.py` finishes with every slide listed with its length, no "NO AUDIO", and the **sound check** `ok` on
   every slide. HyperFrames `check` errors (overlap, off-canvas, contrast) stop it before rendering: fix `src/`.
2. **Look at** `renders/contact-sheet.jpg`: the top row is finished designs (photo: identical to the originals), the
   bottom row shows each slide's moment with nothing clipped. **Look at** `renders/seams/*.jpg`: the loop is invisible.
3. Photo: `renders/frame0-check.txt` says `ok` for every slide.
4. Deliver: the MP4 paths in order, the contact sheet, `preview.html`, the caption + CTA keyword. A 4-slide carousel is
   ~24–30 s and 40–60 MB of MP4s. Spot-check one moment: `npx --yes hyperframes@0.8.121 snapshot --at 2.5 --no-end`
   inside `slides/<name>/`.

Render time (base M-series Mac, 2 workers): ~10–25 s per slide; photo prep with `--cutout` ~15–30 s per slide.
HyperFrames refuses to render under 1 GB free disk: check `df -h ~` on a full machine.

## Rules that keep renders correct (and why)
- **Everything is a pure function of `t`.** The renderer seeks frames out of order in parallel workers: no
  `Math.random`, `Date`, timers or `requestAnimationFrame` loops. Use `LC.hash(n)` for randomness.
- **Every loop is seamless.** Whole bars (2 s each); every effect finishes or returns to rest before `DUR`; periodic
  motion is periodic in `DUR`; hits at least 0.8 s before the end. The audio wraps its tails to the start too.
- **Frame 0 is a finished, readable design** (the thumbnail and the first frame after a swipe).
- **Keep the platform overlays clear:** 72 px at the top right ("1/4" counter) and bottom right (sound icon).
- **One HyperFrames project per slide** (`slides/<name>/`), so one broken slide never blocks the rest. Render with
  `--workers 2` (each worker is a Chrome).
- **Soft sound only:** soft_bed events (notes, chimes, swells, round booms). No hats, cymbals, ticks, clicks,
  glitches, beeps or whines (the user finds them painful), no crash on every drop.
- **$0:** never route this through paid image, video or music APIs. It animates designs that already exist and
  designs new ones in code.
- HyperFrames is pinned to `hyperframes@0.8.121`. Before zipping the skill, delete `ENGINE/.python` / `ENGINE/.venv`
  (this machine's environment; setup recreates them).

## References (read when the step calls for it)
| file | read it for |
| --- | --- |
| `references/house-style.md` | the design system: palettes and themes, type, layout grammar, motion rules, copy |
| `references/slide-recipes.md` | hook, value and CTA patterns, continuity tricks, finding the protagonist object |
| `references/engine-api.md` | slide file anatomy, the `LC` engine (ball physics, springs, bursts, ruler, word fitting) |
| `references/sound-design.md` | soft_bed: the per-carousel music, event kinds, levels, using a real track / ACE-Step |
| `references/photo-mode.md` | layers, cues, the `PH` toolkit, per-slide moment recipes, fixing masks |
| `references/render-qa.md` | the QA checklist, troubleshooting, posting tips |
