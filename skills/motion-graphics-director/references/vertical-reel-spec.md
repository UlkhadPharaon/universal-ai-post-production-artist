# Vertical reel spec (9:16, 1080×1920)

Reference for list/explainer reels cut for Reels, TikTok and Shorts.

## Frame and safe area

| Item | Value |
|---|---|
| Canvas | 1080 × 1920, 30 fps |
| Left/right text margin | ≥ 132 px (keeps clear of both sprocket strips) |
| Lowest reading line | bottom edge above y ≈ 1120 — the bottom ~40% is caption/UI |
| Type floor | 28 px minimum for anything meant to be read |
| Display leading | `line-height ≥ 1.08` |
| Accent colour | used at most twice per piece |

`hyperframes check` reports safe-area breaches as **warnings**, so a run can print "passed" while text sits under the Instagram caption zone. Read the warning list, do not trust the exit line.

Measured boundary, not a guess: a footer line whose **bottom edge** sits at y=1270 is flagged, the same line at y=1120 passes. So `bottom: 800px` on a 1920 canvas is safe and `bottom: 650px` is not. Do not iterate this by re-rendering — set reading text at `bottom ≥ 800px` first time. The audit measures the element's box, so a 49 px line at `bottom: 650px` fails on its bottom edge at 1270, not its top.

## Depth stack (minimum 4 moving planes)

```
bgfar    radial gradient            yPercent -3   full duration, ease none
bgmid    accent glows               yPercent +4   + slow opacity breathe (yoyo)
grain    repeating-linear-gradient  yPercent +6
sprockets far pair                   yPercent -14
sprockets near pair                  yPercent +10
flecks   12–20 absolutely-positioned dots, seeded, yPercent -22
```

Every layer is `position:absolute; inset:0` and animated on the single root timeline at position 0 with the root duration, so the parallax is deterministic and seekable. The vignette that sits above the text must carry `data-layout-ignore="true"` or the layout audit reports `canvas_covered` + `text_occluded` on every line.

## Per-scene detail layer

One supporting idea per point, each with its own entrance and its own payoff:

| Beat | Element | Motion |
|---|---|---|
| list item | number chip | punch-in scale 1.3, then slow yoyo breathe |
| contrast pair | two chips | slide from left, second snaps with `elastic.out` |
| count / measure | N blocks in a flex row | stagger rise, one block flashes the accent |
| cut / remove | word chips | drop in from above, then fall away rotating |
| repeat | same chip ×3 | re-enter with escalating scale |
| record / meter | 8 segments | fill in sequence to the accent colour |

## Audio

- Bed: ACE-Step cloud, tagged prompt so duration is honoured, WAV 48 kHz stereo.
- Mix target: −18 LUFS integrated, true peak ≤ −1.2 dBFS.
- No voiceover unless asked; text + music only by default for this user.

## Verification

1. `npx hyperframes check <project-dir>` → 0 errors, then read warnings.
2. Pilot render 3–6 s of the hero moment: `npx hyperframes render <dir> --output pilot.mp4 --start <s> --end <e> --fps 30 --workers 1`.
3. `ffprobe` the pilot: 1080×1920, 30/1, h264 + aac, expected frame count.
4. Contact sheet → `vision_analyze` → classify P0–P3 → fix P0/P1 only.
5. Full render in `background=true` with `--workers 1` (mandatory on 4 GB VRAM), then ffprobe + loudness + a fresh contact sheet.
