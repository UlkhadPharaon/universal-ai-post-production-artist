# HyperFrames Batch Render — N variants, one design

When you need N lower-thirds in the same design (one per person / role / chapter), treat it as a **batch production problem**, not N separate tasks. The design system is locked; only the text and IDs change. Cloning + parallel rendering is the entire workflow.

## The 4 substitutions per variant

When cloning a reference composition (e.g. `v10_synth_03_kamfanta.html`), only these tokens change:

| Token | Where | Example |
|---|---|---|
| `<title>` | `<title>` tag | `ACP_ITC_SYNTH_FR v10 — Ouedraogo Minata` |
| `data-composition-id` | `#root` attribute | `acp-itc-v10-synth-minata` (must be globally unique) |
| `window.__timelines["..."]` | script block | matches composition-id |
| Name text | `<div class="clip name">` | `Ouedraogo Minata` |
| Role text | `<div class="clip role">` | `Étudiante` |

Everything else (CSS, GSAP timeline, position values, color tokens, timing) is **bit-identical** across variants. Do not "improve" one variant's animation timing — the visual consistency is the brand.

## Production sequence (verified this session)

```bash
# 1. Clone the reference HTML, edit ONLY the 5 tokens above.
#    Save as compositions/v10_synth_{NN}_{slug}.html (NN = next sequential index)

# 2. Render with the alpha-preserving flag (MANDATORY — see SKILL.md gotchas).
cd "C:/Users/ulric/hyperframes-social"
npx --yes hyperframes@0.7.63 render \
     --composition compositions/v10_synth_07_minata.html \
     --output v10_synth_07_minata.mov \
     --format mov \
     --no-page-side-compositing     # ← without this, alpha is silently stripped
```

## Parallelization

For 3+ variants, run the renders in **parallel terminal calls** (independent processes, ~25-35s each). Each `npx hyperframes render` is self-contained and uses 3 Chrome workers internally, so launching 2-3 renders concurrently is safe on a 128 GB / RTX 5090 box. Expect ~3-4× CPU saturation briefly during capture.

## Verification — single command per file

Always verify alpha is preserved. The fastest check:

```bash
ffprobe -v error -select_streams v:0 \
        -show_entries stream=codec_name,pix_fmt,width,height,nb_frames \
        -of default=nw=1 \
        "C:/Users/ulric/hyperframes-social/v10_synth_07_minata.mov"
```

Expected output for an alpha-correct EFI pack lower-third:

```
codec_name=prores
width=1920
height=1080
pix_fmt=yuva444p12le   ← alpha present
nb_frames=117
```

Failure mode to catch immediately:

```
codec_name=h264
pix_fmt=yuv420p        ← NO alpha, re-run with --no-page-side-compositing
```

File size is a quick secondary signal: an alpha-correct ProRes render is **~10-13 MB**, while an alpha-stripped h264 render is **~60-90 KB**. If a "MOV" lands under 100 KB, it's almost certainly been silently transcoded to h264 by the page-side compositor.

## Common batch mistakes

- **Re-deriving the design from scratch per variant** → produces subtle drift (font weight, bracket offset, animation timing). Always clone + sed-replace.
- **Same `data-composition-id` for two variants** → HyperFrames player gets confused (the second render overwrites the first in `window.__timelines`). Use slug like `minata` / `momo` / `rodrigue` (lowercase, no accents).
- **Sequential rendering when batch could parallelize** → 3× 30s = 90s wasted. Use parallel terminal calls.
- **Re-using the reference's slug** → if `v10_synth_03_kamfanta.mov` is the reference, your new variants should be `v10_synth_07_minata.mov`, `v10_synth_08_momo.mov`, etc. — leave gaps for missing indices you might still add later.

## Output pattern (3-file batch from this session)

| Source HTML | Output MOV | Codec | Size |
|---|---|---|---|
| `compositions/v10_synth_07_minata.html` | `v10_synth_07_minata.mov` | prores / yuva444p12le | 12.8 MB |
| `compositions/v10_synth_08_momo.html` | `v10_synth_08_momo.mov` | prores / yuva444p12le | 10.6 MB |
| `compositions/v10_synth_09_rodrigue.html` | `v10_synth_09_rodrigue.mov` | prores / yuva444p12le | 10.0 MB |

Render time: 20-35s each (parallelizable). Verify each with `ffprobe` immediately after.