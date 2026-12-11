# Logo Size Parity on Partner Cards — padded-canvas gotcha (session CRS BF4318, 2026-09-16)

Project: `D:\PROJET CRS 2026\HABILLAGE_HYPERFRAMES\` — HyperFrames project with NO root index.html; single comps in `compositions/`, render via
`npx hyperframes render -c compositions/<file>.html --output MOVS/<name>.mov --format mov --quality high`. Deliverable spec: ProRes 4444 alpha, 1920×1080, 25 fps.

## The bug the client saw
`compositions/carte_fin_logos_partenaires.html` → `MOVS/carte_fin_logos_partenaires_v5.mov`. Client: "CRS logo seems much smaller than others."

Measured visible artwork at rest (t=7):

| logo | visible on screen (v5) |
|---|---|
| armoiries / SRF / OCADES (squares) | 176×176 |
| US flag | 214×113 |
| LuxDev / IRUSA | ~75 tall |
| **CRS** | **108×71** ← smallest |

## Why caps ≠ visible size
`_work/prep_final.py` pads every source with `contain` onto a fixed transparent canvas:
- crs.png = 460×220 canvas, real artwork 230×152 (fill 0.35)
- luxdev.png = 480×260 canvas, artwork 315×169
- us_flag.png = 500×270 canvas, artwork 500×263

`.slot img{max-width:214px;max-height:176px;object-fit:contain}` bounds the CANVAS box. Visible = canvas-box-scaled × artwork-fraction:
- CRS box = 214×102 (width-capped, canvas AR 2.09) → scale 214/460 = 0.465 → visible 230×0.465 = 107 × 152×0.465 = 70.7 ✓ matches measured 108×71
- squares: box 176×176 (height-capped) → visible 176×176

## The fix
One CSS override, timeline untouched:
```css
#slot-crs img{max-width:272px;max-height:130px;}
```
Box 272×130 (AR 2.09), scale = 130/220 = 0.591 → visible = 230×0.591 = 136 × 90. Measured v6 final: **136×90** (was 108×71 → +27 % height, +60 % area, now the largest wordmark).

## Rail corridor ceiling (why not bigger)
Row: SLOT_W=248, ROW_LEFT=105, 7 slots 222 wide, neighbor artwork capped 214 wide. Slot centers: 216, 464, 712, 960, 1208, 1456, 1704.

Free corridor around slot i = `2×SLOT_W − neighbor_cap_width` = 2×248 − 214 = **282 px** (for CRS at center 464: [323, 605] = between armoiries right edge 323 and SRF left edge 605).

CRS box ≤ ~282 wide → ~135 px tall box → ~93 px visible — nothing more without collision. Also check the pulse: at 1.05 scale a 272 box → 285.6 wide ≈ 2 px momentary, invisible; 280+ boxes overlap ~6 px into the neighbors mid-pulse. So a wide lockup CANNOT match 176 px squares in a 7-in-a-row rail.

If the client demands parity with the squares (options, offer explicitly):
1. Shrink the 3 square logos ~10 % (176 → ~160 cap): corridor → ~349 px, CRS box ~335×160 → ~112 px visible, near-parity. Subtle partner-hierarchy change.
2. Reflow the rail: wider pitch / fewer per row / multi-row.

## Measurement recipe (per-slot bbox, pitfalls included)
1. Extract a REST frame: `ffmpeg -y -v error -ss 7 -i OUT.mov -frames:v 1 f.png` (t=7 clears the travel end 2.9 s AND the 5.3–6.6 s pulse; t=6 is still mid-pulse).
2. Window each slot center; EXCLUDE the neighbors' artwork: CRS center 464 → x[330, 598] (armoiries ends 323, SRF starts 605), y band 430..660.
3. mask = not near-white (>240 all channels); bbox of non-white = visible artwork.
4. Pitfall: global column-run detection SPLITS multi-part logos (LuxDev dots vs text, CRS flame vs wordmark, flag stripes) — always one bbox per slot window.
5. Compare v5 vs v6 with IDENTICAL windows and frame time; report height/width/area deltas.
Reusable probe: `scripts/measure-logo-row.py`.

## Client-facing proof
Side-by-side crop of the band (V5 | V6, labeled) saved as PNG; cite both the pixel numbers and the vision-model read.

## Follow-up — client chose "reduce the other logos" (v7, same session)

After v6 (CRS 272px), the user said: "réduis les autres logos". Key insight: the corridor ceiling is NOT fixed — shrinking neighbors widens the hero's room (corridor 282 → ~390 px), so the hero could be grown again. Two CSS rules, timeline untouched:

```css
#slot-crs img{max-width:340px;max-height:163px;}                    /* hero to the grown corridor */
#logos .slot:not(#slot-crs) img{max-width:170px;max-height:118px;}  /* all other logos, one rule */
```

Measured v7 final (`MOVS/carte_fin_logos_partenaires_v7.mov`), t=7 rest frame:

| logo | v5 | v7 | area Δ |
|---|---|---|---|
| **CRS** | 108×71 | **171×112** | **×2.50 (dominant)** |
| SRF | 177×177 | 120×119 | ×0.46 |
| armoiries | 148×176 | 100×118 | ×0.45 |
| OCADES | 163×162 | 110×109 | ×0.45 |
| US flag | 200×115 | 171×91 | ×0.68 |
| LuxDev | 141×76 | 112×60 | ×0.63 |
| IRUSA | 164×76 | 130×61 | ×0.64 |

Iteration path: v6(272px only) → v7a(squares→100px) → v7b(=118px floor, final). **Pitfall discovered mid-path:** at max-height:100 the coat-of-arms linework and OCADES seal ring-text became illegible (vision model flagged it) → raised floor to 118. Dominance vs legibility trade-off: a higher floor pushes the squares back toward the hero's size.

Pulse check at final sizes: rest gaps ≥57 px, 1.05-pulse margin ≥50 px — no collisions. Re-verify BOTH after any size change.

## Project state (2026-09-16)
- Current render: `MOVS/carte_fin_logos_partenaires_v7.mov` (CRS dominant + others reduced); v6 = CRS enlarged only; v5 = original; drafts in `_work/`.
- Composition: `compositions/carte_fin_logos_partenaires.html` — final CSS block has THREE versioned rules: base `.slot img`, `#slot-crs img`, `#logos .slot:not(#slot-crs) img`; sibling cards `carte_fin_01_personnes.html`, `carte_fin_02_impact.html`.
- Logo sources: `assets/logos/final/*.png` (generated by `_work/prep_final.py` — padded `contain` canvases).
- HyperFrames CLI 0.8.42: draft ~19–42 s, high ProRes ~42–51 s (RTX 3050 laptop, i5-11400H).
- Other logos untouched — only `#slot-crs img` was overridden.
