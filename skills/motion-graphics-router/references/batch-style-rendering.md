# Batch-rendering a style library

Depth for Step 7. One film per style, driven by a loop over the library's `styles/<slug>/demo/`.

## Layout that survives a long run

```
<lab>/lib/                 the library clone (read-only)
<lab>/build/<slug>/        per-style working copy (safe to patch)
<lab>/out/<slug>.mp4       deliverables
<lab>/out/_progress.jsonl  one JSON line per style
<lab>/content/<slug>.json  per-style script pack, _default.json as fallback
<lab>/make_film.py         one style
<lab>/run_all.py           the loop
```

Copy the demo, never patch the library: the duration clamp and font fixes are destructive.

## Per-style steps

1. `copytree styles/<slug>/demo -> build/<slug>`
2. fetch fonts (see below) — a style with no fonts renders a page error and zero frames
3. write `lines.json` from the script pack
4. clamp duration in `timeline.json` **and** every `*.js` (see Step 7)
5. `node core/render/video.mjs build/<slug> --fps 24 --workers 3 --out …/picture.mp4`
6. mux H.264 + silent track, `-movflags +faststart`
7. `ffprobe` and require `duration=` before recording `ok`

## Fonts: the four rules that matter

Fonts are **not in git**. Each demo carries its own fetcher and each fails differently on Windows.
Fetch in Python — the demos' own `fonts.sh` assumes a POSIX filesystem and hardcodes paths that
break once the lab is not at the library root.

1. **Percent-encode the brackets in raw GitHub URLs.** `Jost[wght].ttf` must be requested as
   `Jost%5Bwght%5D.ttf`; curl on Windows otherwise fails with `client returned ERROR on write`
   and the file lands truncated or absent.
2. **Google Fonts CSS API: keep `family=` literal, encode only its value.**
   `?family=Archivo%3Awght%40800` works; encoding the whole parameter (`family%3D…`) returns 400.
   Split on the **first** `=` only — family values contain `&text=…`, so `split("=")` unpacking
   raises.
3. **Strip `&text=$ZH` before requesting.** The subset hint is a shell variable the fetcher never
   expands; left in, the API rejects the request and no `url()` is found.
4. **Take the LAST `url()` in the CSS, not the first.** Google returns vietnamese, latin-ext then
   latin; the first is a subset without the glyphs the film needs.

Loop-variable filenames (`for w in 900 700; do font "…sanssc$w.woff2"`) need the weight recovered
from the **loop values**, not the filename — the filename carries a prefix (`arc800.woff2` → `800`,
not `arc800`). Match the produced name against each candidate value to recover it.

A modern User-Agent is required or the API serves `.ttf` where `.woff2` is expected.

## Verification

- One style first, timed, probed. Multiply for the batch estimate.
- `run_all.py` skips any output that already probes clean, so a re-run resumes.
- Report `ok / fail / skipped` counts from `_progress.jsonl`, never from the loop's exit code.
- A style whose fonts failed is a **failed style**, not a style to deliver with a warning.
