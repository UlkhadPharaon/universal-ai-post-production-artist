# Building a film on a style's page engine

Depth for the normal case: you keep the style's engine and replace only its page.
Applies to any style whose demo is a single `index.html` (ipad-sketch, chalkboard,
blueprint, marker-paper, sketchnote and the rest of the sketch/diagram families).

## 1. Fetch the demo, then verify it actually landed

`setup.sh demo <slug>` prints `demo source: …/styles/<slug>/demo` whether or not the
sparse-checkout add succeeded. **Check with `ls` before you read anything.** If the
folder is missing, add it by hand from the clone root:

```sh
git -C "$LIB" sparse-checkout add "/styles/<slug>/demo/" "/styles/<slug>/poster.jpg"
```

The styleboard reference frame is a separate file and is always present:
`F:\AI-POST-PRODUCTION-LAB\05_PRODUCTION_SYSTEM\MR-STYLE-LAB\lib\styleboard\img\<slug>_0.jpg`.
Read it before drawing — it is the only picture of the target look you get.

## 2. Fonts are gitignored; fetch them without curl

The demo's `fonts/` holds only OFL licence files. `tools/fonts.sh` uses `curl`, which
fails on some hosts (exit 23, no output). Fetch with Python instead, then cut the
static instances with the library venv interpreter — on Windows that is
`.venv/Scripts/python.exe`, **not** `.venv/bin/python`:

```python
G = "https://github.com/google/fonts/raw/main/ofl"
# Caveat%5Bwght%5D.ttf -> fontTools.varLib.instancer wght=700 / wght=500
```

Then build the lettering skeletons: `python tools/skeleton.py` (needs fontTools +
Pillow in that same interpreter).

## 3. Check glyph coverage before the first render

`glyphs.json` maps each face to the characters it can letter. The Latin faces (CB/CM)
cover the full printable ASCII set; the Chinese face covers only the demo's own
subset. **Diff the union of every string your page draws against `glyphs.json` and
print the missing characters** — a missing glyph renders as nothing and the line
looks like a layout bug.

A film with no Chinese must also drop the unused `@font-face` blocks and the
`voice/cues.json` fetch, or the page 404s on a font that is not there and the
render aborts on the page error.

## 4. Splice the page, keep the engine

The demo file is engine + one page block. Replace only the page:

- swap the text between `// ---------- the page ----------` and
  `// ---------- camera ----------`; keep the camera helpers that follow
  (`gease`, `sstep`, `cam`, `toScreen`, `toWorld`) — every effect that follows a
  subject must go through `toScreen`, never hand-typed screen coordinates;
- set `FULL` to your duration (the render length comes from it);
- set the canvas domain (`X0, Y0, DW, DH, S`) to your page size in world units —
  leave it at the demo's 2160×1260 and a larger page lands off-frame with no error.

Engine contract you are coding against: `PEN(points, opts, t0, dur)` (pencil stroke,
`layer: 'light' | 'graph' | 'coral'`), `BLOB(poly, colour, opts, t0, dur)` (offset
colour block, `stop` leaves it half coloured), `OCC(poly, t0)` (object in front clears
what is behind), `TXT(text, x, y, size, opts, t0, dur)` (stroke-by-stroke lettering),
`DYN.push({t0, t1, draw(t, cam)})` for screen-space actors, `SFX.push(...)` for cues.
Marks are pure functions of time — no clocks, no unseeded random.

## 5. Zone the page before drawing the first line

A page that gains one object per beat is unreadable at the final pull-back: the last
panel of the first attempt collapsed into overlapping text. **Lay the page out as
named zones with 40-unit gutters and give every drawing one zone**, sized for the
whole-page shot, then push in for detail. A 112 s film needs ~7 zones on a
2400×1800 page; a 50 s film needs ~6 on 2160×1260.

## 6. Storyboard gate: real stills, not a mockup

When the user asks to approve a storyboard first, render one still per scene from the
page itself and tile them — the sheet is then a promise the render keeps:

```sh
node core/render/still.mjs "<project>" 3 11 21 33 … --q clean=1 --out <dir>
```

`--q clean=1` hides the stylus and the subtitles, which is what you want on a sheet.
Sample **after** each camera move settles, not at the cut — a still taken mid-pan reads
as a broken crop. Tile with `xstack` and burn a caption bar under each panel; read the
sheet back with vision before showing it, and re-shoot any panel that is empty,
cluttered or cropped.

Tile **exactly** the number of panels you have. An `xstack` grid larger than the input
count leaves solid filler cells that read as broken/empty slots to the reviewer — size
the grid to the count (`cols=3`, `rows=ceil(n/3)`), or crop the sheet after tiling.

## 7. Depth: a shadow block under every solid

"Too flat" is the first note on a page built only from outline + one fill. The engine
has no lighting, so depth is drawn:

- **Shadow block** — the same polygon as the object, offset down-right, filled with a
  warm grey at 0.30–0.40 alpha, laid down *before* the object. Every solid gets one
  (cell, cards, book, file window). This is the single highest-value change.
- **Sheet on sheet** — a larger soft-edged block under the page border, so the paper
  itself sits on something.
- **Cast shadow** — a wide low-alpha polygon under a big object, offset further than
  its own shadow block.
- **Gutter curvature** — two narrow dark wedges either side of a spine, angled along
  it, at 0.34–0.40.
- **Vignette** — a corner falloff, already in the compositing pass.

Colour reads richer with a second accent spent as *light* (a mustard highlight block
under one word) and a coral reserved for annotation (arrows, underlines, the boundary).
Keep the subject hues chalky and warm; pure primaries kill the paper illusion.

## 8. A drawn artifact needs the artifact's real anatomy

When a scene draws a real-world object (a textbook, a phone, a camera, a gauge), a
generic rectangle with a label reads as "a weird shape" and comes back. Use the
object's actual structure:

- **A book spread** = page stack (2 offset sheets) + cover + spine gutter + running
  heads on the outer corners + chapter opener (numeral, title, rule) + a numbered
  figure with caption and *a/b* callouts + **two folios, one per page** (a spread
  numbers both) + body copy as ruled lines with short last lines.
- Size the drawing for the whole-page shot, then push in — a detail that is correct
  at 1.5× is unreadable at the pull-back.

## 9. Camera fit: the visible-world formula

At zoom `z` the frame shows `1920/z` × `1080/z` world units. To fit a page of `W×H`
with margin, `z ≤ min(1920/W, 1080/H)`. A 2400×1980 page needs `z ≤ 0.545`; at 0.70
the bottom row is cut with no error. Compute this once per page size and reuse it for
every whole-page key — guessing z is what crops the last row and the frame corners.

## 10. Layering a second style as a screen-space overlay

Two styles can coexist without a second engine: keep the page as the world and add the
other style as a `DYN` actor drawn in **screen space** (`t0..t1`, `draw(t, cam)`).
A sci-fi HUD over a sketch page = dot grid with slow parallax, corner brackets, a 45°
target lock that snaps to the active subject, a scan plane sweeping it, a leader to a
readout plate, and a telemetry line. It reads as the same film because the page never
changes; only the overlay ignites. Fade it in over ~0.6 s and out over ~0.5 s.

## 11. Colour state is per-frame, never baked

A highlight that must follow the active item cannot be a static `BLOB` — bake it and
it stays on item 1 while the story moves on. Draw the state block inside the `DYN`
that already knows the active index, so colour tracks the subject every frame.

## 13. A 100 s film overruns the render, not the page

The engine is fine at feature length; the capture is not. A page whose world is
2400×1980 at `S=2.0` allocates ~4800×3960 buffers, and the headless surface stops
accepting screenshots after roughly 480–720 frames — the render dies at the same
frame on every retry with RAM free. Render in `?from=&to=` slices of ~16 s (384
frames) and concatenate with `-c copy`; shrink the last slice to 4 s or 2 s if the
pull-back is the densest frame. Procedure and the lock/segment cleanup:
`hyperframes-render-recovery`.

Budget the whole pipeline for it: 2700 frames at 1 worker is ~45 min, and the tail
slices are the slowest because that is where every zone is drawn.

## 12. When a render tool cannot see a project that exists

`still.mjs` / `video.mjs` report `no index.html in "<path>"` for a folder you just
listed successfully. The path is reaching the tool mangled — a long name with
mixed case or spaces is the usual trigger. **Copy the project to a short, lowercase,
hyphenated path and render from there**, then copy the outputs back:

```sh
cp -r "<project>" /f/ct && node core/render/still.mjs "F:/ct" 3 11 21
```

Pass native `F:/...` paths to Node, never `/f/...` — MSYS paths are not translated
for native binaries. Keep the real project folder as the source of truth and treat
the short path as a render mirror, or the two trees drift and you edit the wrong one.
