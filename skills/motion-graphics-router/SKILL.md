---
name: motion-graphics-router
description: "Motion graphics: brief, style picks, storyboard gate."
version: 1.3.0
author: "Jordan (Hermes Agent)"
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [motion-graphics, routing, storyboard, style-selection, video]
    related_skills: [motion-director, animate, lemo-opuscar, hyperframes-production-patterns]
    category: creative
---

# Motion Graphics Router

You are the front door of the motion-graphics library. Every request lands here first.
Output of this skill is a **decision plus pictures**, never a render.

## When to Use

Load this FIRST on any request for a motion graphic, animation, ad, promo, teaser, title
sequence, explainer, product film, logo animation, UI animation, or a "premium / not-AI-slop"
look — before any other creative skill.

Don't use for: a single still poster with no motion (go straight to the image skill), pure
sound design, or editing footage the user already shot.

Also load for **catalogue and reference-sheet requests** about the motion library — "show me every
style", "a reference sheet / PDF I can keep", "an interactive gallery of all of them". Those are
Step 6, and they are a dataset problem, not a design problem.

## The law

1. **Never pick the aesthetic for the user.** Name 2–3 directions, with forces and limits, and stop.
   The user chooses. Standing rule, not a preference.
2. **Never propose a style you have not shown.** A style name without a picture is not a proposal.
   Every direction ships with a rendered frame: a labelled library sample for a catalogue choice, or an original study for a project-specific comparison (Step 3). Neither counts as the storyboard.
3. **STORYBOARD GATE — no full render before the user approves stills of EVERY shot.** Hard gate.
   One PNG still per shot → one contact sheet → hand it over → wait for an explicit yes.
4. **No render is "done" without ffprobe evidence and a frame you actually looked at.**
5. **Never claim a capability you have not run on this machine.**
6. **Preserve approved work, human edits, and the production engine.** Start on a versioned copy with the accepted shots and locked VO intact. Treat the requested native editor as a deliverable: if EffectCraft-native is specified, build live footage layers, transforms, cameras, masks, effects, text and keys in `.ecproj`; HTML/CSS, editable code, or a rendered plate imported into the editor is not equivalent. Use a hybrid plate only when expressly agreed, preserving its editable source and identifying which edits require returning to it. If the requested route cannot do something, show a minimal reproducible test and ask before substituting an engine. Reopen human-saved projects and patch only the requested properties; never rerun a builder on them.
7. **A narrative beat is a change in what the viewer understands, not a new image file.** Map the exact frame ranges against the locked narration, then give each beat a distinct visual action, composition, or reveal. A continuous camera can carry several beats in the same space. Do not fill a target beat count with unrelated images or poster variations; file uniqueness and continuity checks prove coverage, not meaning.

## Step 1 — Frame the brief

Extract or ask only what blocks execution; assume the rest and say so.

| Field | If missing |
|---|---|
| Deliverable (film / overlay / poster / UI animation / sound) | ask |
| Duration + aspect | assume 10 s 16:9, say so |
| Platform | assume web/YouTube |
| Brand assets (logo, palette, fonts, screenshots) | assume none → code look |
| Reference (a film, a still, a site) | ask — it changes the style pick |
| Audience + where it plays | ask — it changes the style pick |
| Language of VO + on-screen text | for Ulkhad's own Burkinabè/personal work default to **all-French** (VO and captions), say so and confirm — platform reach (global EN feed) is a separate question from identity |

Batch blocking questions in ONE `clarify` call, recommended option first.

For dual-engine production, keep one locked VO/word clock, rights ledger, asset pool and seam intent; build separate editable timelines and exports at identical frame bounds. Verify each independently and keep expensive renders sequential on a shared GPU. After the user requests full films, treat chapter proofs and preflights as internal checks, not replacement deliverables; keep the shot-still gate and continue production once it passes. Separate a progress report (live job and actual progress) from delivery (verified playing exports). Own creative construction and integration directly unless the user authorizes delegation and the worker is verified to meet their requested model tier. If routing cannot be verified, work directly. Cancel disallowed workers on request and do not reuse partial outputs without independently rebuilding or verifying them.

## Step 2 — Route the STACK

| The ask | Stack | Skill |
|---|---|---|
| Branded 10–30 s film, launch, product, B-roll, overlay | HyperFrames + motion-director | `motion-director` |
| Human-editable documentary compositing and kinetic typography | Native EffectCraft when requested; retain procedural plates only in an expressly approved hybrid | [Editable compositing and titles](references/editable-compositing.md) |
| A named look from the 99-style library | Lemo-Opuscar | `lemo-opuscar` |
| A library of data charts / infographics (bar, bar race, donut, pie, line, area, radial gauge, KPI cards, counters) | HyperFrames white-ground 4K | `hyperframes-production-patterns` §35 + `references/whiteground-dataviz-4k.md` |
| Exploded view / teardown / product reveal of an object | Anatomy Reveal | `anatomy-reveal` |
| Procedural explainer, any style incl. matched from refs | Animate | `animate` |
| Cinematic product promo from a real site, shot cards, SFX | video-shotcraft | `video-shotcraft` |
| UI motion, micro-interaction, transition | Motion / LottieFiles | `motion` + `motion-design` |
| A screen that looks AI-made | Unslop / taste-skill | `unslop` / `taste-skill` |
| Poster, key visual | `gpt-image` / `mono-color` | those |
| Sound design, score | mgaudio / ACE-Step | `libs/mg-styles/audio` |
| 3D scene, camera move | Blender | `blender-render` |

## Step 2.5 — Rebuilding a rejected direction: write the creative lock first

When the user rejects a visual direction, do not re-derive a look from the brief. Recover the
validated decisions from the prior versions and write `CREATIVE_LOCK.md` **before any new
frame**, separating: mandatory artistic principles, validated technical implementations (each
with the evidence that proved it), rejected approaches (named individually), unresolved defects,
and flexible project-specific choices. Use it as the QC gate for every later scene, and keep the
rejected board beside it so the regression is auditable. Matching palette, fonts and colour is
**not** matching direction — direction is scene construction, motion grammar and choreography, and
a scene that passes only on render success fails the gate.

**If the accepted method was lost, repair one representative chapter before expanding.** Keep
accepted work and locked narration untouched; skip new direction pitches and stop batch concept
images. When the user explicitly requests a bounded animated chapter as the review artifact,
construct it and verify a short internal excerpt first, then deliver that chapter with editable
sources and construction evidence. Do not turn this into another concept-still approval request
or interpret the chapter request as permission to render the whole film. Pause before any other
chapter; the full film still requires explicit approval of every shot still.

## Step 3 — PROPOSE STYLES WITH PICTURES

Never type a style name in prose. Do this instead:

1. **Shortlist from metadata, not vibes.** Read candidates' `style.json` (`category_en`,
   `uses`, `line`) and pick 3–4 that genuinely fit the subject and the audience:

   ```bash
   python <skill>/scripts/styles.py "premium coffee brand, warm, handcrafted" --n 6
   python <skill>/scripts/styles.py --list        # all 99, numbered
   python <skill>/scripts/styles.py --cat "Print & Printmaking"
   ```

   The script's ranking is a keyword first pass and it is **unreliable** — it has returned a
   moon-base AI terminal for a sneaker launch. Treat it as a way to *dump the field*, then pick
   yourself from `category_en` + `uses` + `line`. The model's taste is the matcher; the script is
   only the index and the picture renderer.

2. **Render the sheet and show it:**

   ```bash
   python <skill>/scripts/styles.py --show 28 30 82 44
   ```

   Post it with `MEDIA:` and one line per style: what it is, why it fits *this* brief,
   and its limit. Then stop and wait.

3. **Use comparable project studies when the choice depends on the subject.** Library frames show the look, not how the user's story plays in it. For a bespoke editorial decision or a request to see the proposed treatments, **build one style plate per candidate around the user's own hook** and show them together. Label these as direction studies, not approved shots. Keep the copy and aspect ratio fixed so the user is comparing treatments rather than scripts or formats.

   - For a static decision, build the studies as distinct layered sections in one standalone HTML review page (SVG/CSS and editable text are enough). Capture the comparison container as one PNG in Chromium after `document.fonts.ready`. Open the PNG with `vision_analyze`; check the HTML at desktop and narrow-mobile widths for horizontal overflow. This checks composition and readability, not motion or sync, and does not lock the eventual production engine.
   - If the choice depends on motion that a still cannot communicate, use the composition snapshot route below; do not render a whole film to show the options.

   - For the composition snapshot route, put one `index.html` per candidate under `style_plates/<slug>/`, at the target aspect ratio, with the same real copy. Settle on the earliest frame that actually shows the distinguishing idea; a three-second preview window is usually enough.
   - Each plate must lead with its style's **signature move**, not a generic headline: panel border
     + screentone + SFX stamp for manga, Ben-Day dots + misregistered plate for pop art, cropped
     type past the frame edge for text-flash, real overprint for riso.
   - `npx hyperframes check .` per plate, then
     `npx hyperframes snapshot . --at 1.7 --no-end --keep -o ../../qa/plate_<slug>`.
   - Tile with ffmpeg into ONE image: two `hstack` rows then `vstack`, each tile scaled to 540 wide.
   - Read the tile with `vision_analyze` **before** sending it. Plates fail in ways the library
     posters cannot show: a style that reads as a generic Swiss poster because the props are present
     but the grammar is not, a palette missing one of its inks, a cropped word reading as a typo.
     Fix and re-shoot; a plate that misrepresents its style loses the user's trust in the whole set.

   This is also the cheapest possible answer to "I like all of them" — the user picks a quadrant of
   an image they have already seen, not a letter from a list.

4. **If the user sends references** (video preferred, stills acceptable), measure them first —
   palette, line weight, texture, cut rhythm, motion curve — then save as a reusable style
   (`animate/new-style.md`, or `lemo MY-STYLES.md`). A reference beats any library style.

## Step 4 — STORYBOARD GATE (mandatory)

1. Split the piece into shots. Write `shots.json`:

```json
[{"id":"S1","label":"Cold open — city at dawn","src":"out/s1.mp4","t":1.5}]
```

2. Build the sheet — one command, one image:

```bash
python <skill>/scripts/storyboard.py shots.json storyboard.png --width 520
```

Exits non-zero if any shot produced no frame. A missing frame is a failed gate.

3. For a full-piece render, hand it over and **STOP**. Ask for approval shot by shot. For an explicitly requested bounded chapter proof, follow Step 2.5 without opening the full-piece gate.
4. Only on explicit approval advance to full production. Rebuild and resubmit rejected shots; never carry them into the full render.

**A data-viz board rejected on aesthetic grounds is a named-direction fork, not a style re-pick.**
When the complaint is legibility, dead space, weak composition or "too plain" on a chart/infographic
board, do not go back to the 99-style library: fix the objective errors, then fork 2–3 named identity
directions on two representative charts and let the user choose — full doctrine, verified type scale
and zone geometry in `hyperframes-production-patterns` §35 and its
`references/whiteground-dataviz-4k.md`.

**Reading your own sheet — the reviewer lies about timing.** A vision pass on a contact sheet
reports any element that has not drawn yet as *missing*, and any label it cannot resolve at
sheet scale as *absent*. Both are sampling artefacts, not defects. On any "missing X" finding:
open the full-resolution frame, check the element's reveal window in the code, and fix the
sample time — never edit correct code to satisfy a sampling error.

Use rendered stills from the actual layered composition for framing, typography and shot-by-shot approval. Asset studies and reconstructions not yet assembled are materials, not storyboard evidence; never plug in mismatched images just to reach a count. For a hybrid revision, render only the required clean background frames at the approval timecodes, composite the actual native titles over them, and label any held-still review project as layout-only. Do not use a still or held-still proxy to certify motion continuity or audio sync. Use short internal frame strips to check reveal phases before approval; after approval check the full sequence at normal speed and critical transitions at half speed.

## Step 5 — Pilot, verify, scale

- Render the pilot at half scale or 3 s.
- `ffprobe`: duration, fps, resolution, codec, audio streams.
- Look at 2–3 extracted frames with `vision_analyze`.
- Report numbers, not adjectives. Scale only after approval.

**Verify the delivered file numerically, not just the source.** A vision pass cannot see a freeze,
and a contact sheet flatters a dead hold. Sample the muxed file for ink coverage and frame-to-frame
motion, and measure loudness on the final encode — single-pass `loudnorm` does not survive AAC.
Method and the working gain-trim recipe in
[`references/qc-and-audio-spec.md`](references/qc-and-audio-spec.md).

## Step 6 — Reference sheets and catalogues

When the ask is a *library* rather than a film — "show me every style", "a reference sheet I can
keep", "an interactive catalogue" — do not describe the set in prose. Emit two artifacts from one
dataset:

1. **One `styles.json`** as the single source of truth (number, name, category, logline, uses,
   poster path, full prompt text). Every deliverable is generated from it, so they cannot disagree.
2. **`index.html`** — self-contained, offline, data injected inline. 3-up card grid, poster,
   category chips, search, click for the full prompt, arrow-key nav.
3. **PDF** via `reportlab` — cover, contents by category, then N styles per page with poster +
   trimmed prompt.

Rules that cost time when skipped:

- **Inline the data; never `fetch()` it.** `fetch()` on `file://` is blocked by the browser, so a
  shipped folder silently shows "Prompt file not found" while the file sits right there. Inject the
  dataset as a JS literal and read `d.md` directly.
- **Embed the prompt text in the dataset**, not a path to it, for the same reason.
- **Size cards to the page before building the PDF.** Measure one card's height in points and pick
  N so N cards + heading fit the frame; a card that is 2 pt too tall drops the page to N-1 and
  wastes half of every sheet. Verify by counting images per page afterwards — a repeating
  `3,3,3,2,1,3,3` pattern means the height is wrong, not the content.
- **Lazy-loaded `<img>` reports `naturalWidth === 0` until scrolled into view.** Wait, or count only
  `complete && naturalWidth>0`, before calling a thumbnail broken.
- Verify the PDF by geometry, not by eye: walk `page.get_text("blocks")` and `get_image_info()`
  and assert nothing crosses the margin. Zero out-of-margin items plus the expected image count is
  the pass condition.

## Step 7 — Batch: one film per style in a library

When the ask is "a real version of *every* style" ("produce them all", "one per style, 10–25 s each"),
the unit of work is the **style**, not the film, and the pipeline is a loop over a library — not 99
hand-built compositions. Structure it as: copy the style's demo → patch its duration → fetch its
fonts → render → mux → probe.

**Measure one before promising 99.** Render a single style end-to-end and time it; multiply. A
12 s / 1080p / 24 fps style film measured ~72 s on the 4 GB laptop, so a 99-style library is a
~2 h batch, not a multi-day one. Quote the measured number, never a guess.

**Clamp the duration at every source.** Library demos run 45–60 s and the target is 10–25 s.
`DUR` is often *computed* (`export const DUR = +(CARD0 + 4.4).toFixed(3)`), not a literal, so a
literal-only rewrite silently does nothing and the render comes back at full length. Rewrite the
expression to `Math.min(<expr>, <target>)` and patch `timeline.json` (any of `dur`/`DUR`/`duration`)
plus every `DUR` literal in the demo's `*.js`. Verify with `ffprobe` — a 12 s request that returns
58 s means the clamp missed a source.

**Fonts are the batch's real cost, not the render.** They are not in git and each demo fetches its
own; a style whose fonts fail produces a page error and no frames. Rules that hold across the
library, and the exact failure each one prevents, are in
[`references/batch-style-rendering.md`](references/batch-style-rendering.md).

**Make it resumable and honest.** Skip a style whose output already probes clean; append one JSON
line per style (slug, status, elapsed, tail) so a long run can be inspected without re-running it;
and never report a batch as done on the strength of the loop finishing — count the probes.

## Pitfalls learned on this machine

- **Write production artifacts to `F:\`, never `C:\`.** The system drive runs at ~99% full; the
  user corrected this explicitly. Libraries, build trees, renders and PDFs all go under
  `F:\AI-POST-PRODUCTION-LAB\`, and the C: profile is for skills and config only.
- Always pass **native Windows paths** (`C:/Users/...`, `F:/...`) to ffmpeg/node/python. MSYS
  `/c/...` fails inside native binaries, and a failed frame grab must fail the gate, not slip through.
- Sample stills late enough that the shot is fully composed — an early frame of a build-on
  animation reads as an empty panel (see the reviewer note in Step 4).
- **Parse-check an inline script before rendering it.** A single typo inside an object literal
  (`{weight='bold'}` instead of `{weight:'bold'}`) is a hard SyntaxError: the page never sets
  `window.__ready`, and the harness reports only a `waitForFunction` timeout with no hint of
  the real cause. Bisect the script to the offending line:
  `new Function(lines.slice(0,i).join('\n'))` in a loop, first `Invalid shorthand` = the line.
  Recipe in [`references/mg-styles-harness.md`](references/mg-styles-harness.md).
- **Render every still for a sheet in ONE harness call.** `--stills 1.6,4.6,7.8,14.4,18.2,23.0` in a
  single invocation; a `rm -rf out` between calls destroys the earlier frames and the gate then
  fails on files that were valid a minute ago.
- **A visible MP4 is not necessarily finished.** A running or interrupted encoder can leave a large file without its `moov` atom. Wait for the tracked encode to exit, then probe and decode the artifact; if it fails, recover from verified image frames rather than rerendering them. Use absolute native paths for queued commands so a changed shell directory cannot skip the build.
- Windows: `MG_CHROME` must point at `chrome.exe`; the mg-styles harness auto-detects it and falls
  back to software WebGL. Override with `MG_GPU_ARGS`.
- `libs/mg-styles/audio` needs `numpy scipy numba pedalboard soundfile pyloudnorm` (installed).
- The vendored `libs/mg-styles/` ships `harness/`, `audio/` and `prompts/` but **not** `demos/` —
  pull one demo with a sparse clone before rendering:
  `git clone --depth 1 --filter=blob:none --sparse <repo> mgsparse && cd mgsparse && git sparse-checkout set demos/<slug> harness lib`.
- Disk is tight (~8 GB free): never re-clone full repos; vendored libs live in `~/AppData/Local/hermes/profiles/jordan/libs`.
- `hermes skills install <owner>/<repo>` only works for registry skills; these came from local clones.