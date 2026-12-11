---
name: lemo-opuscar
description: Direct and produce a short film made entirely in code, in one of the styles of the Lemo-Opuscar library (e.g. Impasto Oil Painting 油画厚涂, Watercolor Brush 水彩笔刷, Ukiyo-e 浮世绘, Satellite Briefing 卫星简报, Exploded Teardown 产品拆解). Use when the user asks for a video, film, short, promo, explainer or animation (视频、短片、动画、宣传片) in a named style, including explainers built from real material such as satellite imagery, laser scans, CAD files or archive scans (数据解说、科普、产品拆解), and new films cut from real archive footage and documents (剪辑纪实, e.g. 用档案影像剪一支新闻片); when they want a film about their own topic and haven't chosen a style (help them choose); when they want to change a style into their own, make their own style from a blank page, or use a style they saved (改风格、从空白开始、我的风格); when they start the skill without saying what they want; or when they ask which film styles there are. Not for plain editing, trimming or converting the user's existing video files.
---

# Lemo-Opuscar

The styles, guides and tools live in the Lemo-Opuscar library (github.com/lemomo-ai/lemo-opuscar). This skill fetches it and hands you over to it.

1. **Get the library.** Run `sh "<skill base directory>/scripts/setup.sh"`. It clones or updates the library (default `~/lemo-opuscar`; a clone the user is standing in is used as it is), lists any missing system tools (Node, ffmpeg, Python) and prints `LIB=<path>` on its last line.
   If the script prints `↓ downloading the style library into …` and then aborts with `cd: … No such file or directory`, its own clone step failed on this host — clone by hand and re-run: `git clone --depth 1 https://github.com/lemomo-ai/lemo-opuscar.git ~/lemo-opuscar`. The script adopts an existing clone as-is, so `setup.sh deps` then works.
2. **Install the core tools early.** Start `sh "<skill base directory>/scripts/setup.sh" deps` right away, in the background if you can: it takes a few minutes the first time. Add `deps voice` or `deps music` later, only if the film needs them (`$LIB/TECHNIQUE.md` §1). Report missing system tools (Node, ffmpeg, Python) in your one round of questions; don't install system software yourself. A style marked ✦ also needs an image generator the user provides (`$LIB/AGENTS.md`, Workflow, Brief). Packages a style needs (its `STYLE.md` lists them) you install yourself, into the project folder.
3. **Follow the library.** Read `$LIB/AGENTS.md` and do what it says, starting with **Start** (the user's own styles in `~/lemo-my-styles/`; when they started the skill without writing anything, the language question first, then the ways in): finding the style or making their own, the one round of questions, the treatment, production and delivery.

What changes in skill mode:

| | |
|---|---|
| Project folder | `<name>/` in the folder the user started from (lowercase letters, digits, hyphens; avoid `#` and `?` in the path). Wherever the guides say `films/<name>/`, read this folder |
| Running tools | from `$LIB`, with the project's absolute path: `cd "$LIB" && node core/render/still.mjs "<project>" 1.5 3` |
| Library files in pages | absolute URLs: `/core/lib.js`, `/node_modules/three/…` (the project is served at `/<film>/`) |
| Library files in scripts and `build.sh` | `$LIB/…`, with `LIB=<path>` at the top of `build.sh`; never `../..` |
| Demo source | not downloaded. `sh "<skill base directory>/scripts/setup.sh" demo <slug>`, only after your `TREATMENT.md` is written, to read its techniques; it is not meant to be rendered. An Edit & Documentary style is the exception: fetch it before the treatment to use the material tools its `STYLE.md` names in `demo/tools/` (`$LIB/AGENTS.md`, "Treatment first") |

## Choosing a style without the ✦ image generator

Most people pick a style before they have an image generator wired up, and the ✦ styles (manga-panels,
text-flash-cuts, comic-history and the rest) say "the film cannot start" without one. That is true of
the library's own demo path, not of the grammar. When the user wants a ✦ look now:

- Build it **code-only** in the project folder — panels, screentone, lettering, speed lines and
  bursts are all CSS/SVG, and a code-only read of the style is legitimate work, not a downgrade.
- Say plainly that it is the code-only path and that the library's ✦ route (generated art) is
  still available later. Never imply the ✦ requirement was waived.
- Do not copy the demo's `content.json` or swap text into it — that is a technical check, never a
  delivery (see `AGENTS.md`, "Style and story").

A 34 s / 1080×1920 / 30 fps reel built this way renders in ~3 min with `--workers 1` on the 4 GB
laptop, and the bed from ACE-Step cloud drops straight in as an `<audio>` element.

## Client films: French, local, usable

When the user asks for client-ready output (not a style test), the default is **French**, set in
**Burkina Faso / Ouagadougou**, and drawn from his own body of work rather than invented: Studio
Voix d'Or, Bangre Néo Lab, Rain Power, Itaoua Hoka, Nefertem, Dagara. Local subject matter (markets,
craft, daily life) beats generic stock imagery, and the on-screen text must be French.

Deliver silent unless he asks for sound — that is a standing rule across his video work. Say so
when handing over, so the silence reads as a choice rather than an omission.

**He always wants the storyboard gate, even when he did not ask for it.** The library default is
"storyboard only if the user asked"; for this user invert it. Before any full render, shoot one
still per scene from the page itself, tile them into ONE labelled sheet, hand it over and wait for
an explicit yes. A rejected panel is re-shot and the sheet re-submitted; never carry it into the
render. Real frames from the page, never a drawn mockup — the sheet is a promise the render keeps.

## Cutting a film to a voice-over: lock every event to the WORD

When the film is cut to a supplied VO, the picture is not timed to the beat grid —
it is timed to the words. A beat grid places a cut on a bar; a voice places it on
the syllable that names the thing. Guessing the beat is what makes a diagram
appear a second after the narrator says "pinch", and it reads as a mistake even
when every individual shot is fine.

1. **Transcribe with word timestamps first.** Whisper large-v3-turbo with
`word_timestamps=True` (the `whisper` skill), and keep the JSON. Fix the proper
nouns the ASR mangles (product names, `Three.js`, `MediaPipe`) against the real
SCRIPT, but never move a timestamp.
2. **Build the timeline from the words.** Give the page a `T` object whose values
are word times, not round numbers: `T.pinch = 46.36` is the moment the voice says
"pinch". Every `PEN`/`TXT`/`BLOB` and every camera key reads from `T`, so a
re-record that shifts a word moves the picture with it.
3. **Camera moves must ARRIVE on the word, not leave on it.** Start each move
~0.45 s early (`const pre = t => Math.max(0, t - 0.45)`) and land on the word.
A move keyed AT the word is still travelling while the narrator names it — the
single most common sync failure.
4. **Put a mark on the named thing.** A small coral tick drawn as the word lands,
the 21 landmark dots appearing one by one on "21 points", a highlight block that
rides the active item: the viewer should see the noun arrive.
5. **Verify sync by measurement, not by eye.** Decode the master to 16 kHz mono,
measure RMS in 0.5 s windows, and compare against the transcript segments. Quiet
windows inside a line should cluster within ±1 s of a sentence boundary (breaths);
a systematic offset in one direction is real drift.

Frame 0 must already carry a mark — start the first stroke and the sheet border at
a negative `t0` so the thumbnail is not an empty page.

## Style overview page

Two different "show me the styles" requests — pick by whether the user wants to *read* the list or *see* the looks:

**A. Visual gallery ("what does each style look like" — the usual ask).** The MR-STYLE-LAB styleboard ships a real reference frame per style at `F:\AI-POST-PRODUCTION-LAB\05_PRODUCTION_SYSTEM\MR-STYLE-LAB\lib\styleboard\img\<slug>_0.jpg` (~100 JPGs) plus `catalog.json` (99 entries: slug, num, en, cn, cat_en, film, line, uses). Build the image gallery from those — never a CSS-only card page when the user asked to see the styles:

```
python "<skill base directory>/scripts/styleboard-gallery.py" [STYLEBOARD_DIR]
```

Defaults to that F:\ path; writes `style-gallery.html` into the styleboard folder, referencing `img/<slug>_0.jpg` relatively so it opens offline. Dark glassmorphism, per-category accent colours, live search + category chips. Verify in a browser that the thumbnails actually load (`naturalWidth>0`, 0 broken) before handing over — lazy-loading means only on-screen images report loaded at first.

**B. Text-only index ("which styles are there", a metadata list).** From the clone's `styles/<slug>/style.json` (num, en, cn, category_en, film, line, uses, needs):

```
python "<skill base directory>/scripts/style-reference.py" "$LIB"
```

Writes `<LIB>/style-reference.html`. The clone carries no thumbnails (demos are fetched on demand, never rendered in), so this page is pure CSS — use it only when the user wants the list, not the looks. Counts are computed live so the page stays correct after a library update.

## Building on a style's page engine

When the film keeps the style's engine and replaces only its page (the sketch and diagram
families), read `references/page-engine-and-assets.md` first: fetching the demo and fonts,
checking glyph coverage, the splice points, the canvas domain, and the storyboard gate.

## Where the work lives

Put the library clone, the project folder and every render on `F:\` — the system drive runs at
~99% full and the user corrected this explicitly. `C:\` is for the Hermes profile (skills, config)
only. A 99-style library plus its renders is tens of GB.

Batch-rendering every style in the library (one short film each) is a loop, not 99 hand-built
compositions — copy each `styles/<slug>/demo`, clamp its duration, fetch its fonts, render, probe.
The procedure and the font-fetch rules live in the `motion-graphics-router` skill, in its
`references/batch-style-rendering.md`.

Deliver what `$LIB/DIRECTOR.md` §11 lists, in the project folder, and tell the user where it is.
