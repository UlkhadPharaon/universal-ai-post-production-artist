---
name: video-overlay-design
description: "PIL lower thirds and overlays from reference images."
tags: [video, graphics, overlay, lower-third, pil, pillow]
---

# Video Overlay Design

Generate pixel-perfect video overlay graphics (lower thirds, title cards, end screens) using **HyperFrames HTML compositions as the primary method**. PIL/Pillow is a legacy fallback only — never the default when a HyperFrames project is detected. NEVER use `image_generate` — user rejects as "grossières" with overflow/border artifacts.

## Method Priority — User-Verified Rule

If the project contains an existing `compositions/` folder, `index.html` with HyperFrames conventions, and prior `v*_synth_*.html` or `v*_lowerthird_*.html` files, **the project is HyperFrames-based — use HyperFrames end-to-end**. Do not fall back to PIL scripts even if the project also has a `lowerthird_gen.py` file from earlier experiments. User said verbatim: *"sert toi plutot de hyperframes parce que je pense que c'est avec lui que tu l'avais fait"* after I initially opened the PIL script. Always run `ls compositions/` first and look for prior `v*_synth_*.html` variants — if they exist, the convention is settled: clone the most recent variant and edit `name` / `role` / `data-composition-id` only.

## Trigger

Needs video overlays, lower thirds, broadcast graphics, title cards. User provides a **reference image** showing desired style. User wants consistent styling across multiple portrait entries. Output at **1920x1080** (or match target resolution).

## Preferred Method — HyperFrames Compositions

**Primary approach**: author as HTML `<div>` with `data-composition-src` using GSAP animations. This matches the project's existing HyperFrames stack and handles timing, data-binding, and animation natively.

### Workflow — Static Frame First, Animation Second

**CRITICAL user preference: never render the full MOV before getting visual approval on a static frame.** This applies to every iteration cycle (initial design + each revision).

The full validation cycle for any new lower third / title card:

```
1. Vision-analyze reference image → extract colors, layout, hierarchy, proportions
2. Build first-cut composition in compositions/<name>.html
3. Create companion static HTML at compositions/<name>_STATIC.html with all elements
   in their FINAL state (opacity:1, no GSAP transforms) — used for previews only
4. Render static frame via Chrome headless with transparent background:
     chrome --headless=new --no-sandbox --disable-gpu
            --window-size=1920,1080 --force-device-scale-factor=1
            --default-background-color=00000000   ← MUST be 00000000 for true alpha
            --screenshot=<out.png>
            file:///.../<name>_STATIC.html
5. Open the PNG with vision_analyze → user approves or requests changes
6. ONLY AFTER approval: npx hyperframes render . --composition compositions/<name>.html
                          --output <name>.mov --format mov --no-best-effort
7. Extract mid-frame PNG from rendered MOV for final validation
```

### Why this order matters

- The user has explicitly required frame-by-frame approval ("Montre-moi une nouvelle frame statique avant l'animation", "Montre-moi d'abord un aperçu vidéo"). Saving a 30s render cycle per iteration saves hours.
- Chrome's default screenshot mode writes an opaque white background even on truly transparent HTML — you MUST pass `--default-background-color=00000000` to get a real alpha PNG.
- The static HTML keeps the same CSS as the animated composition, so approval transfers 1:1 to the rendered MOV.

### HyperFrames render gotchas (learned the hard way)

- `npx hyperframes lint <file.html>` → returns "Not a directory". **Lint takes a directory**, not a file. Run from project root on the project dir or via `npm run check` (full check).
- `npx hyperframes render <file.html>` → same issue. Render takes a PROJECT DIRECTORY. Correct form:
  `npx hyperframes render . --composition compositions/<name>.html --output <name>.mov --format mov --no-best-effort`
- `--resolution 1080p` flag is **incompatible with MOV alpha output** ("Output resolution incompatible"). Render alpha at composition native 1920x1080; upscale separately if needed.
- Default output is **ProRes 4444 (yuva444p12le)**, not qtrle. Both have alpha — ProRes is the higher-quality equivalent and acceptable for broadcast pack V2 spec.
- Default fps is **30**, not 25. The pack V2 master is 25 fps. If strict 25 fps is required, add `--fps 25` (passed as integer).
- Default duration rounds to 3.9 s for 4.0 s source at 30 fps — acceptable, but note in delivery manifest.
- **Page-side compositing silently strips alpha** → by default HyperFrames enables `--page-side-compositing` which fast-paths through a WebGL canvas but **cannot carry a transparency channel**. The renderer then downgrades the encode from `qtrle`/`prores` to **h264 / yuv420p** with NO warning. Symptom: `ffprobe` shows `codec_name=h264 pix_fmt=yuv420p` on a `.mov` file that should be alpha. Fix: pass `--no-page-side-compositing` on every render that needs transparency. Verified this session: file went from 85 KB h264 to 12 MB `yuva444p12le` ProRes after the flag flip. Always verify with `ffprobe -select_streams v:0 -show_entries stream=codec_name,pix_fmt` after the render and re-run with the flag if alpha is missing.
- **The `--output` filename extension does NOT determine the container codec** — `.mov` does not imply alpha. The codec comes from the renderer's alpha-vs-page-side decision, controlled by `--no-page-side-compositing`.

### Chrome headless transparent PNG verification (pixel-level)

After every preview capture, sanity-check alpha with PIL:

```python
from PIL import Image
im = Image.open("preview.png")
assert im.mode == "RGBA", "PNG must have alpha channel"
transp = sum(1 for p in im.split()[-1].getdata() if p == 0)
print(f"transparency: {100*transp/(im.width*im.height):.1f}%")
# Expected: 90%+ for compact overlays, 75-80% for full-width title cards
```

Sample key pixels for color verification (panel = EFI Blue #003552 = (0,53,82,255)):
- Center of card panel → (0, 53, 82, 255)
- Cyan accent → (0, 158, 224, 255)
- Pink bracket → (222, 0, 89, 255)
- White text → (255, 255, 255, 255)
- Transparent area (above/below card) → (0, 0, 0, 0)

## Preferred Method — HyperFrames Compositions

```html
<div class="clip line-top" data-start="0.08" data-duration="0.35" data-track-index="N"></div>
<div class="clip bar-left" data-start="0.08" data-duration="0.35" data-track-index="N"></div>
<div class="clip banner"    data-start="0.06" data-duration="0.40" data-track-index="N"></div>
<div class="clip text-block" data-start="0.15" data-duration="4.30" data-track-index="N">
  <div class="role-label" data-start="0.28" data-duration="4.10"><span data-bind="role">Role</span></div>
  <div class="name-label" data-start="0.18" data-duration="4.25"><span data-bind="name">Name</span></div>
</div>
```

### Key Structural Rules

- **Role ABOVE name** (role is secondary subtitle, name is primary)
- **No header labels** (remove "PORTRAIT", "Rôle", etc.) unless reference explicitly shows them
- **Every clip needs** `data-start`, `data-duration`, `data-track-index` for HyperFrames scheduling
- **Register timeline** on `window.__timelines` for GSAP animation control
- **GSAP entrance**: banner scales X from 0→1 (0.4s), accents scale in (0.35s), text fades+slides (0.3-0.35s)
- **GSAP exit**: all elements fade to 0 (0.45s) at ~4.5s mark
- **Data binding**: parent passes `data-name="..."` and `data-role="..."` → JS injects into `[data-bind]` spans

### Template

See `templates/lowerthird-v3.html` for a complete working template.

## Fallback Method — PIL/Pillow

Use only when HyperFrames is unavailable or output must be static image frames.

## Precision Rules

- **Font sizing**: name 52-54px, role/title 20-22px for 1920x1080. name > role visually
- **Gradients**: per-pixel interpolation over 700-800px range, opaque left → transparent right
- **Colors**: brand constants, match reference hex exactly via vision_analyze
- **Layout**: left margin 135px, banner at H-140 area, orange line 24-30px above banner
- **Font fallback**: Playfair → merriweather → Georgia → Arial → default (Windows paths)
- **Python**: use `python` (3.11.x), NOT `python3` (not available on this Windows host)
- **Never assume background** — match reference exactly
- **Text clipping**: always leave 10-15px padding bottom of banner for role text

## Style Pattern

```json
{"portraits": [{"name":"Kam Fanta Odile","title":"Etudiante"}], "style":"dark_gradient"}
```

Single function, loop over config → **consistency non-negotiable**.

## Pitfalls

- **Text overflow** → measure `textbbox` before draw; reduce font 16-20px
- **Inconsistent styles** → single function/template, not per-portrait manual edits
- **`image_generate`** → user ALWAYS rejects; use PIL or HyperFrames
- **Font not found** → fallback chain: Playfair → merriweather → Georgia → Arial → default
- **Header labels (PORTRAIT, Rôle)** → omit unless reference explicitly shows them
- **Role text position** → role MUST be below name WITHIN banner, fully visible (not clipped at bottom edge) — this is the #1 rejection cause: "le rôle n'est pas visible"
- **Banner too low at bottom** → ensure text is fully within banner (keep ~10px bottom padding)
- **Wrong background color** → never assume; verify with vision compare
- **Missing `data-*` attributes** → every clip in HyperFrames needs `data-start`, `data-duration`, `data-track-index` or it won't be scheduled/rendered
- **`python3` missing** → use `python` (3.11.x) on Windows
- **Cyan/blue text on lower-third roles or titles** → user EXPLICITLY wants WHITE text only for name AND role. Cyan is reserved for decorative accents (liserés, badges, brackets). User said verbatim: "je veux pas de lettre en cyan que du blanc". If reference shows a colored role line, override it — the user's text-color preference overrides the reference.
- **Full-width band instead of compact card** → user wants the lower-third to read as a discrete graphic element with width tuned to the text length plus a fade-to-transparent right edge (~15% of card width). A band that spans the whole screen reads as "a strap", not a lower third.
- **Rendering without static approval** → user wants frame-by-frame sign-off; do not skip the static PNG step even if "it looks right in your head".
- **Single easing across all elements** → cascade entrance should mix easings (expo.out for panel deploy, power4.out for bracket stroke-draw, back.out for text overshoot, power2.out for underlines). Uniform easings read as "flat".
- **Stiff text** → name should slide-up 12-15px with back.out overshoot, role should fade in slightly later for a hierarchy of reading, never both simultaneously.
- **Rendered MOV loses transparency silently** → if `ffprobe` shows `codec_name=h264 pix_fmt=yuv420p` on a `.mov` that should be alpha, the renderer fell back to the page-side compositor fast-path. Add `--no-page-side-compositing` and re-run. Always verify codec immediately after render — file size under 100 KB is the give-away (alpha-correct ProRes is 10-13 MB).

## User Preferences

- **No verbose explanations** — deliver files + brief summary
- User hates `image_generate` for this class of work — "grossières, débordements, problèmes de taille"
- Quick iteration with visual verification, not analysis paralysis
- **Batch jobs: parallelize renders, skip narration** — user wants speed: *"vas y et fait vite s'il te plait"*. When 3+ variants are requested, render in parallel terminal calls and ship a 1-line-per-file summary, not a step-by-step narrative.
- Reference must match pixel-for-pixel for layout/style, but **text-color preferences override reference** (white > cyan for readable text)
- All outputs in batch must be **truly identical** in style (not just same palette)
- **When role text is not visible → it's the critical bug**, prioritize fixing position/clipping before anything else
- **Frame-by-frame approval is mandatory** — never render the full MOV before the static frame is signed off. The user said this verbatim three times in a row.
- **White text only** on lower-third roles and titles; cyan is reserved for accents (liserés, brackets, badges). Both name AND role in #ffffff.
- **Compact card with fade-to-transparent right edge**, not a full-width band — the lower-third must read as a graphic element resting on the image
- **Cascade entrance** with varied easings (expo.out / power4.out / back.out / power2.out) — never use the same easing twice in a row
- **Strict nomenclature** for pack V2 deliverables: `ACP_ITC_{CATEGORY}_{NN}_{LANG}_{FORMAT}_ALPHA_QTRLE.mov` under `MOV/{category_folder}/{lang}/` (lang ∈ `01_FR` / `02_EN`) + matching PNG under `PNG/{category_folder}/{lang}/`. Format = `PAYSAGE` or `VERTICAL`. Example: `MOV/02_SOUS_TITRES/01_FR/ACP_ITC_SYNTH_02_FR_PAYSAGE_ALPHA_QTRLE.mov`

## Support Files

- `templates/lowerthird-v3.html` → complete working HyperFrames lower third template (v3, data-driven, GSAP animations)
- `templates/lowerthird-v10-efi-synth.html` → EFI ACP-ITC pack V2 synth variant (pink bracket + cyan accent + EFI Blue card with fade). Clone-and-replace for batches where only name/role change. Substitution tokens: `{NAME}`, `{ROLE}`, `{SLUG}`.
- `scripts/lowerthird_generator.py` → PIL fallback generator (v8: dark gradient, JSON config, unified output)
- `references/precision-checklist.md` → pixel-level verification checklist (PIL era)
- `references/hyperframes-batch-render.md` → batch production workflow for N variants in one design (clone + sed-replace + parallel render + alpha verification). Read this when the task is "make N lower thirds for N people" not "design a new lower third".
