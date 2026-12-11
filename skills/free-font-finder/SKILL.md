---
name: free-font-finder
description: Use when a project needs a font or lettering style.
version: 1.1.0
author: jordan
license: MIT
metadata:
  hermes:
    tags: [fonts, typography, assets, creative]
    related_skills: [hyperframes-core, hyperframes-creative]
---

# Free Font Finder

Find, download, verify and activate any style of free font from five libraries.

## When to Use

- A brief names a typeface, or a style of lettering (condensed, serif, mono, display, futuristic, handwritten).
- A composition needs type and the installed set does not fit.
- A delivered file must be checked for a real, fully-licensed font before it ships.

## Sources (all tested 2026-11-24)

| key | library | fonts | access |
|---|---|---|---|
| `fontshare` | fontshare.com | 100 | Public API, direct TTF/WOFF2, no key |
| `uncut` | uncut.wtf | 163 | `fonts.json` — **UA must be `curl/8.0`** (browser UA gets HTTP 454) |
| `fontesk` | fontesk.com | 131 | **Needs a cookie jar** (`-c/-b`); `/download/<id>/` returns a zip |
| `openfoundry` | open-foundry.com | 25 | Curated; "Get Font" links out to GitHub/designer sites |
| `freefaces` | freefaces.gallery | 12 | Hub only — every entry redirects to Google Fonts |

Total index: **431 fonts**.

## The script

`scripts/find_font.py` — stdlib + `curl` + `fontTools` only.

```bash
S="C:/Users/ulric/AppData/Local/hermes/profiles/jordan/skills/creative/free-font-finder/scripts/find_font.py"

python3 "$S" sources                                  # what each source is
python3 "$S" search "condensed sans" --limit 8        # ranked across all 5
python3 "$S" search "mono" --source fontshare --json  # one source, machine-readable
python3 "$S" get fontshare:technor --dest ./fonts    # 8 real weights
python3 "$S" get fontshare:clash-display --dest ./fonts --variable   # clean variable TTF only
python3 "$S" get "https://fontesk.com/download/168076/" --dest ./fonts
python3 "$S" inspect ./fonts/technor-Variable.ttf     # name table, axes, license
```

On Windows pass the script path with **forward slashes** (`C:/Users/...`). `$HOME/...` becomes `/c/Users/...` and native Python cannot open it.

## Choosing a font for a job

1. `search` with the *style words that matter* — `condensed`, `serif display`, `mono`, `techno`, `handwritten`. Stop words like "font" are ignored.
2. Read `category`, `styles` count and `tags` (Poster / Logos / Magazines / Books) to judge fit.
3. `get` the winner, then `inspect` it. Never trust a filename.
4. Check the license before the font reaches a deliverable — see `references/activation-and-licensing.md`. "Free for personal use" is not cleared for client work.
5. Activate it for the target tool (system install for Resolve/AE, `@font-face` for HyperFrames) and confirm with a rendered specimen, not the name table. Recipe in the same reference.
6. Only then wire it into the composition.

**Always pass `--variable` for fontshare.** Its static weights ship a malformed name table (`family` reads as `"false"`); the variable TTF of the same family is clean and covers the full weight range. Verified on Technor, Clash Display and Space Grotesk.

## Choosing for a poster (specimen-sheet method)
For a hero/poster word the name table tells you nothing — rank the letterforms instead:
1. Render a **specimen sheet** at poster scale: the actual word (not a pangram), the
   actual target width, an extruded shadow copy behind each so the fill reads, and each
   cell labelled with family + file name. One grid, one `vision_analyze` call to rank
   by character (aggressive / elegant / techy / generic / unreadable) against the brief.
2. Resolve each candidate's file first — match the normalised filename against the
   installed family, and say so when a family is only present as a demo.
3. Measure `textlength()` at several sizes and solve for the size that hits the target
   fraction of canvas width. Never eyeball it.
4. Pass family + `weight` to the renderer (`"Barlow Condensed"` + `weight:"bold"`); the
   combined name warns and falls back.

## Pitfalls (all hit and fixed)

- **uncut.wtf 454s browser user-agents.** `curl/8.0` returns 200. Do not "fix" this by adding a browser UA.
- **fontesk returns HTML, not a zip, without a cookie jar.** Always pass `-c jar -b jar` on the *same* invocation.
- **Fontshare's detail endpoint is `/v2/fonts/{uuid}`, not the slug**, and the payload is `{"font": {...}}` — not a bare object.
- **Fontshare's free API caps at 100 fonts.** `offset` is the real pagination param; `page`, `skip` and `sort` are ignored.
- **`fontesk.com/fonts/` is paginated** (`/page/2/`). Page 1 alone gives 23; six pages give 131.
- **`freefaces` and `open-foundry` host no files.** They are indexes — expect an external link, not a download.
- **`fontTools` `getDebugName(1)` returns `None`** on some variable fonts; fall back to name ID 16 (typographic family).
- **fontshare static instances often ship a broken name table** — `family`/`full`/PostScript name read as the literal string `"false"`, which fontTools returns for an absent name ID. The **variable** TTF of the same family is usually clean. `inspect` sets `usable: false` and names the cause; check `usable`, not just the glyph count.
- **fontesk "free" fonts are frequently demos.** Acthirey ships 106 glyphs. `inspect` flags `only N glyphs - demo/subset`.
- Verify with `inspect`: `usable`, `family`, `glyphs`, `variable_axes`, `license`. A file is usable only when `usable` is `true`.

## Verify before delivery

```bash
python3 "$S" inspect <file>   # usable + family + glyph count + variable axes + license
```

A file is usable only if `usable` is `true` (real family name, real PostScript name, 200+ glyphs). Prefer the **variable** TTF when the static weights come back malformed.

Activation (system install, `@font-face`, ffmpeg `fontfile`) and the license gate are in `references/activation-and-licensing.md`.