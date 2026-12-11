# White-ground data-viz at 4K — type scale, chart construction, direction fork, contact sheet

Class recipe for an institutional infographic library (bar / bar race / donut / pie / line / area /
radial gauge / KPI cards / kinetic counters) on a **pure white** ground, 3840×2160, 30 fps, 10 s each.
Every number below was verified on rendered frames.

---

## 1. White-ground token set (contrast-verified on white)

| Role | Hex | Contrast on white | Use |
|------|-----|-------------------|-----|
| Navy (primary) | `#0B1F3A` | 16.5:1 | titles, data values, bars, arcs |
| Near-black ink | `#0A0E14` | 19:1 | category labels |
| Mid navy | `#16386B` | 11.6:1 | deck lines |
| **Gold TEXT** | `#A9761A` | 4.0:1 | projection labels, gold annotations |
| Gold FILL | `#C8912A` | 2.8:1 | bars, arcs, rules, swatches — fills only, never type |
| Silver text | `#66748A` | 4.7:1 | source, page number, axis ticks, unit suffixes |
| Line / grid | `#E3E8EE` / `#EDF1F5` | — | hairlines, tracks, gridlines |
| Panel tint | `rgba(11,31,58,0.035)` | — | plot area fill (kills "empty white") |
| Secondary fills | green `#1F7A55`, orange `#D2601A` | 5.3 / 3.9:1 | delta chips, semantic accents |

Rule: **one colour per column**. Category labels one colour, value column one colour; a projection is
signalled by dash pattern plus the gold TEXT token — never by recolouring the whole value column.

## 2. Type scale at 3840×2160 (craft floor is 56 px; reading text starts at 42 px)

| Element | Size | Notes |
|--------|------|-------|
| Title | 132–168 px | Helvetica Neue Bold, tracking −0.022em |
| Index numeral | 104 px | gold or navy, over a 104×7 gold rule |
| Eyebrow / kind | 44–46 px | Barlow SemiBold, 0.26em tracking, uppercase |
| Deck / subtitle | 46–52 px | navy2 @ 0.82 opacity |
| Category labels | 44–54 px | Barlow Medium |
| Data values | 108–132 px | tabular figures (`font-variant-numeric`) |
| Radial gauge numeral | 200–260 px | the hero of a KPI card |
| Legend rows | value 96 px / label 50 px | |
| Axis ticks | 42–44 px | silver |
| Source / tag / lockup / page | 42 px | `data-layout-ignore` on true metadata |
| Unit suffixes (`B`, `%`, `h`) | 0.42–0.46em of the value | silver, never gold-on-grey |

Verify with `hyperframes check`: `text_below_floor` and Contrast are the two gates that bite a light
charter. Greys under ~4.5:1, and gold FILL used as type, both fail.

## 3. Zone geometry — no dead space, no collisions

Exclusive vertical zones on a 2160-tall canvas; every element belongs to exactly one:

```
116   index numeral            672–1800  PLOT (tinted panel or framed card)
300   eyebrow                  1856       footer hairline
372   title                    1912       source (left) · tag (right)
566   deck                     2008       series lockup (left) · page n/10 (right)
```

Horizontal gutters that keep elements apart: bar-row pitch 282 px with a 118 px track; radial stat
pitch 376 px with 2 px dividers; KPI-card padding 96 px with 88 px card gaps. Values pinned at bar
tips: track starts at x=1180 inside the plot, label at `tip + 40px`, scale max = leader × 1.17 so the
longest value can never leave the frame.

## 4. Per-chart construction (the part that must be right)

- **Bars / bar race** — static inline `width:<value/max>%` on the fill, `transform-origin:left center`,
  `scaleX 0→1` (`expo.out`) plus a 1.8 % overshoot settle. Counter starts with the bar, duration −0.2 s.
- **Donut / pie** — compute arcs at BUILD time from the values (`polar()` + `A` arc path), one
  `<path pathLength="100">` per slice revealed by `strokeDashoffset 100→0` (donut = stroke; pie =
  wedge path plus an explode translate along the bisector). Keep ~1.4° of gap between slices; centre
  counter and legend rows carry the numbers.
- **Line / area** — `pathLength:100` draw-on for the solid historical path, a separate dashed path
  (`stroke-dasharray:2.6 2.6`, gold TEXT) for the projection, area fill faded in after the line.
  Markers pop in on arrival; labels above each point, `anchor:start` on the first point and `end` on
  the last so nothing clips. Legend pair = solid navy swatch / dashed gold swatch.
- **Radial gauge** — 240° sweep (−120°→120°), `stroke-dasharray:100` on `pathLength:100`, ticks every
  5° with labels every 25°, hero numeral centred, stat column on the right.

**Radial geometry — three rules that ship together, and `check` catches none of them.** Any donut,
pie or gauge carrying text inside the shape needs all three, or the user reads it as "the text
touches the circle" plus "the centring is off":

1. **Centre the ring on its REACH, not its radius.** With `viewBox="0 0 1360 1128"`, `r:460`,
   `sw:180`, `cx=620` puts the outer edge (620±550) at 70…1170 — a 120 px left/right asymmetry. Use
   `cx = (boxW − (r + sw/2 + tickReach)) / 2`, `cy = (boxH − same) / 2`. Gauge ticks and the 240°
   sweep make the reach asymmetric, so centre on the bounding box of everything drawn, never on
   the stroke.
2. **Lay the centre text out from the ring centre.** A fixed `centerY` mounts the value stroke above
   centre and drops the sub-line below it asymmetrically. Derive every baseline from `cy`:
   `num = cy − round(blockH/2) + round(valueFont*0.72)`, `label = num + 64`, `sub = label + 61`,
   with `blockH = round(valueFont*0.72) + 30 + 46 + 24 + 55` (number + label + sub, each with its
   own optical line box).
3. **Clear the CHORD, not the diameter.** A label that fits the diameter still collides: at 42 px /
   0.2em, `OF THE WORLD POPULATION` needs 722 px (half 361) against an inner radius of 370 — fine on
   the centre line, but the label sits 166 px BELOW centre, where the chord half-width is only
   `sqrt(370²−166²) = 330` → the first and last letters ride onto the arc ends. Check every line
   against `halfWidth(line) ≤ sqrt(innerR² − dy²)`; when it fails, shorten or shrink the line
   (`WORLD POPULATION` at 38 px / 0.16em), never the data.
- **KPI cards** — grid of 3, one accent bar per card (navy / gold / green), value 190 px × `--hero`
  scale, staggered entrance (card → label → counter → description).

Determinism: no `Math.random`, no network, all fonts vendored under `assets/fonts/`, `gsap.min.js`
copied into `assets/` (§25). Counters via `tl.to(proxy, {onUpdate})` are fine for **snapshots**; §23
governs seek-driven renders.

**Class namespacing — data-zone classes never share a name with page furniture.** A header eyebrow
and a bar row both called `.brow` is one edit away from `toArray('.brow')` matching the furniture,
`querySelector` returning `null` there, and that composition's timeline never registering
(`page_error`). Prefix the plotted classes (`.datrow`, `.lrow`, `.grow`, `.kpi`) so a bulk selector
can only ever reach data.

**Premium motion language (what "the animation must be really good" means, concretely).** Four
moves, all cheap and all seek-safe:

- **Masked word-rise on the title** — each word in `<span class="w"><i>word</i></span>` with
  `.w{overflow:hidden;padding-bottom:.1em;margin-bottom:-.1em}`, tween `yPercent:112 → 0`,
  `expo.out`, stagger 0.07. The title is on screen at frame 0 (SKILL §33 `first_frame_empty`) and
  still animates.
- **Bar settle** — `scaleX 0→1` (`expo.out`, ~1.15 s), then a 1.8 % overshoot for 0.45 s, then back
  to 1 over 0.6 s. Growth alone reads mechanical; the settle reads expensive.
- **Counter lands with its bar** — same start, duration −0.2 s (SKILL §35.2).
- **Chrome enters after the data** — source / tag / lockup / page fade in at ~0.9 s, after the
  header, so the read order is title → data → credit.

**Unit-suffix legibility.** `B`, `%`, `h`, `min` at 0.42em in silver *with a margin*
(`margin:0 .22em 0 .1em`) so `18h 36min` never reads as `18.36min`. Every value group gets its own
visible gap; a value that can be misread as a decimal is a data error in the viewer's eyes.

## 5. The direction-fork workflow (after an aesthetic rejection)

1. Fix the objective errors first — and read a mixed rejection as a SYSTEMIC revision, not per-value
   tweaks. The complaint→action map: "too small / unreadable" → type scale ×~2 (reading text ≥42 px
   at 4K, titles 132–168 px); "too much blank space / bad space use" → charts fill a tinted panel in
   an exclusive zone instead of floating on white; "elements too close / overlapping" → explicit zone
   geometry with real gutters (§3); "too simple / not premium" → a real identity layer (index numeral
   + gold rule, panel/frame or spine/monogram, series lockup, page number) plus the four-move motion
   language. A fork that only changes type size does not close the rejection.
2. Author the layout engine once, parameterised by a direction object (title size, panel treatment,
   frame / spine / monogram / grid switches, hero scale). CSS custom properties carry the whole theme.
3. Render **hold frames at t = 8 s** of 2–3 named directions × 2 representative charts (one
   typographic, one data-dense) — never the full library.
4. Hand over the board with the strengths and limits of each name stated; the user picks.
5. Roll the chosen direction across all charts, then the 10-frame board, then render.

Naming pattern that travels: **Editorial Grid** (Bloomberg discipline, tinted panel, hairline frame,
densest) · **Monumental** (keynote scale, hero numerals, minimal chrome) · **Studio Signature**
(brand spine, monogram, framed card, series lockup).

## 6. Contact sheets and boards with ffmpeg (no ImageMagick, no PIL)

Stills are 3840×2160 PNGs. Scale each tile, tile them, then chain `drawtext` layers for labels.

```bash
# the font must sit in the CWD and its path must contain no colon
cp "/c/Users/<u>/AppData/Local/Microsoft/Windows/Fonts/Barlow-SemiBold.ttf" ./barlow.ttf
```

Filter-graph shape (build it in Python and pass the graph inline — `-filter_complex_script` does not
exist in ffmpeg 9):

```
[0:v]scale=1080:608,setsar=1[t0]; … color=c=white:s=WxH:d=1[bg];
[bg][t0]overlay=x:y:shortest=1[o0]; … [o9]drawtext=fontfile=barlow.ttf:text='LABEL':x=..:y=..:fontsize=38:fontcolor=0x0B1F3A[d0];
[d0]drawtext=…[d1]; … [dN]drawtext=…[vout]
```

**Pitfalls, each of which cost a full debugging round:**

- **No colon anywhere in `fontfile` or `text`.** `fontfile=C\\:/…` still splits the option — copy the
  TTF into the working directory and write `fontfile=barlow.ttf`. The parser also splits on `:`
  *inside* the quoted text: write `16-9` not `16:9`, `t 8 s` not `t=8s`, `AI software market` not
  `AI: software`.
- **Chain the text layers.** A `drawtext` appended after the last `overlay` without input/output
  labels fails with `Cannot find an unused video input stream` / `output … unconnected`. Every layer
  takes `[prev]` and writes `[dN]`; the last writes `[vout]` and is mapped with `-map [vout]`.
- **Verify the sheet, not just the command.** `vision_analyze` the sheet asking specifically about
  caption-vs-tile overlap and column-header alignment — a too-small HEAD constant silently puts the
  column headers on top of the tiles.
- **Reserve a footer band on the sheet itself.** The board's own approval line at `H-M-56` lands on
  the last tile row's caption; add `+ FOOT` (~110 px) to the sheet height so the last row, its
  caption and the footer line each own a band.
- Fontconfig warnings (`Cannot load default config file`) on Windows are noise; the render succeeds.
- `snapshot` output is a DIRECTORY (`qa/x.png/at-8s.png`) — flatten before `-i`, and flatten SAFELY:
  `cp` the frame to a temp name first, then `mv`. Never `mv <dir>/at-8s.png <dir>.png` (the
  destination already exists as a directory → `FileExistsError`), and never `rm -rf` the frame
  directory before the copy has landed — a lost still costs a full re-render of that chart.

Board sizes that read well: single-library board 1080×608 tiles, 2 columns × 5 rows; direction fork
1280×720 tiles, 3 columns × 2 rows (≈ 2300×4000 and 4120×2170 respectively).

## 7. QC gate before any render

1. `hyperframes check` per project → 0 errors (contract, contrast, craft).
2. One hold frame per chart (`snapshot --at 8 --no-end --keep -o qa/<id>.png`), flattened.
3. `vision_analyze` EVERY frame, asking for overlaps/clipping, label-vs-number agreement (bar tip vs
   value, dash length vs percent), type size, dead space. A passing `check` plus an unreviewed frame is
   how the all-equal-bars bug ships.
4. **Re-crop any suspect region at full resolution before editing.** `ffmpeg -i <still> -vf
   "crop=w:h:x:y" region.png` and re-read it — downscaled tiles mislead (a correct `$208.1B` reads as
   `$203.1B`; `18h 36min` reads as `18.36min`). Confirm at 3840×2160, then fix the legibility (unit
   spacing, unit size, contrast), never the data.
4. Board → human approval → only then `render`. Measure one pilot (`render --quality draft`, 3 s at
   4K ≈ 28 s capture) to quote the batch cost honestly.

## 8. Batch render + QC + catalogue (the library delivery step)

For N independent compositions, one loop script beats N manual invocations — it never loses a chart
and never chains a delivery step behind a pipe:

```bash
for d in out-v2/library/*/; do
  n=$(basename "$d")
  ( cd "$d" && npx hyperframes render --quality high \
      -o "…/delivery/$n.mp4" ) > "delivery/logs/$n.log" 2>&1
  echo "EXIT=$?" >> "delivery/logs/$n.log"; tail -4 "delivery/logs/$n.log"
done
```

- **A fresh output name per chart** (§17 EPERM); the loop writes each exactly once.
- **The exit code goes into the log, never into a pipe** — `tail` exits 0 even when the render failed.
- **Run it `background=true` + `notify`** — 4K high costs ~25–160 s per 10 s chart (line/area and
  KPI pieces are the expensive ones), so a 10-chart library is ~25 min, past the 600 s foreground cap.
- **QC every file, not a sample.** `ffprobe -show_entries
  stream=codec_name,profile,width,height,r_frame_rate,pix_fmt,nb_frames -show_entries
  format=duration` and assert width/height, `r_frame_rate`, codec, duration ±0.05 s and
  `nb_frames == round(dur*30)`. Ten identical spec lines is the delivery evidence.
- **Prove the motion from the MP4, not the previewer:** extract two frames from the delivered file
  (`ffmpeg -ss 2.5` / `-ss 5.0`) and compare with `psnr` — a real difference proves the animation is
  inside the file (a frozen render compares as ∞), and reading a counter mid-flight against its rest
  value proves counters animate.
- **Ship an HTML catalogue** (user's standing preference for reports over .md): one card per asset
  with a thumbnail frame (`ffmpeg -ss 8 -frames:v 1`), title, chart kind, source credit, technical
  line and the editable project path. It doubles as the handover document.

