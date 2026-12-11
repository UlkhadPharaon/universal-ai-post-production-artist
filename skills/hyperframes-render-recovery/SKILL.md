---
name: hyperframes-render-recovery
description: Recover stalled or failed HyperFrames renders on Windows.
category: creative
tags: [hyperframes, render, windows, ram, recovery]
---

# HyperFrames render stalls — diagnose and recover

## Symptom
`hyperframes render` dies mid-capture with:
- `Capture failed: Worker 0: ENOENT ... frame_XXXXXX.jpg`
- `Sequential drawElement capture stalled: no frame progress for 60000ms`
- `page.goto failed ... Navigation timeout of 60000 ms exceeded`
- `page.screenshot: Protocol error (Page.captureScreenshot): Unable to capture screenshot`
- `RangeError: Failed to execute 'getImageData' ... Out of memory at ImageData creation`

Separate RAM or GPU pressure, capture-surface buildup, and timeline-specific faults. Check live resource use, the last written frame, and whether a clean browser can seek and capture that exact frame. A timeout alone does not diagnose the cause.

## The page's own buffer size is the other cause
A page that allocates one big canvas per layer (e.g. 2400x1980 world units at `S = 2.0` -> 4800x3960 px per buffer, several buffers) will OOM Chrome's screenshot surface after a few hundred frames **even with RAM free**. Symptoms: dies at a consistent frame number, or `getImageData` OOM. Two levers, in order:
1. **Render in short slices** using the page's own `?from=&to=` (deterministic), then concat with `-c copy`. 4 s / 96 frames per slice is a safe unit on a 15 GB laptop; 12-16 s slices will still die.
2. **Drop the buffer scale `S` for the tail only** (2.0 -> 1.5 -> 1.0). Invisible on a static end card, and it is the only way through the last few seconds where the page is fully drawn.

Stale `.mp4.lock` files from a crashed slice block the next run: `rm -f` the lock before each attempt, and give the slice loop 3 tries.

## Recover from resource pressure

1. **Kill leftover `chrome-headless-shell` processes first** — a failed render leaves its
   workers alive (observed: 2 zombies holding 5 GB of 15.7 GB total).
2. Kill other render jobs and npx-based MCP servers eating RAM
   (`python` + `ffmpeg` children of `core/render/video.mjs` jobs, stray `npx-cli.js` servers).
   **A tool timeout leaves orphans**: a foreground `uv run` / long-inference job killed by
   the 10-minute tool limit kept a uv-cache `python.exe` holding ~2.7 GB after the failure
   was reported. Sweep for orphan `python` / `uv` / `chrome-headless-shell` processes after
   EVERY timeout, not only after a crashed render — and verify by free-RAM readout, not by
   assuming the kill worked.
3. Delete stale `hf-render-*` dirs in `%LOCALAPPDATA%\Temp`.
4. Free RAM should read **≥ 5 GB** before relaunching.
5. Re-run the **same** command — the render is deterministic; with RAM free it completes
   (102.73 s / 2569 frames / 4 workers took 4 min 30 s after cleanup vs two crashes at
   1.7 GB free).

Do NOT switch to `--docker`, do NOT reduce the composition, do NOT re-author — the
composition is fine; only the machine was exhausted. Two crashes under starvation are
still not a signal to change approach: one crash = retry, crash again = clean RAM, then retry.

## Second failure mode: the capture surface has a frame ceiling

A render can die at the **same frame count** on every retry with RAM free and no
zombies — `page.screenshot: Protocol error (Page.captureScreenshot): Unable to
capture screenshot`, `Timeout 30000ms exceeded`, or `getImageData: Out of memory`
on the same frame. That is not starvation: the headless capture surface gives out
on a page with large canvases (a 2400×1980 world at S=2.0 allocates ~4800×3960
buffers). The ceiling is memory pressure, not a fixed frame number, so it moves
with the page and the slice size has to be found, not assumed. Retrying the same
range will fail at the same place forever.

**Fix: render in time slices and concatenate.** The page contract is `?from=&to=`
(`window.DUR = to - from`), so any range renders deterministically on its own:

```sh
# 4 s slices = 96 frames: the safe default on a page with large canvases
node core/render/video.mjs "<project>" --fps 24 --workers 1 --q "from=0&to=4"   --out out/slice_00.mp4
node core/render/video.mjs "<project>" --fps 24 --workers 1 --q "from=4&to=8"   --out out/slice_01.mp4
# … then join without re-encoding
printf "file '%s'\n" out/slice_*.mp4 > out/concat.txt
ffmpeg -f concat -safe 0 -i out/concat.txt -c copy out/picture.mp4
```

Rules that make this reliable:

- **Size the slice from the ceiling, not from the duration, and start small.**
The ceiling is not a fixed frame count — it is memory pressure, so it moves with
the page. Observed on one 112 s film: 16 s (384 frames) failed at frame 0 on a
2400×1980 page at S=2.0, 12 s (288) failed too, 4 s (96) ran clean, and the
densest 2 s of the tail still needed S=1.0. **Begin at 4 s; halve to 2 s where
the page is fully drawn** (everything on the sheet, camera at the pull-back).
- **A lower `S` is the lever when the tail OOMs** (`getImageData`/`ImageData` out
of memory): drop the canvas scale 2.0 → 1.5 → 1.0 for that slice only. On a
static end card the softer buffer is invisible; restore `S` before the next
full-quality slice.
- **Delete the stale lock before each retry** (`out/<name>.mp4.lock`) and the
`.<name>_segs-*` directory; a crashed slice leaves both and the next run refuses or
reuses a half-written segment. Bake `rm -f "$f.lock"` into the loop, not into
your fingers.
- **Do not reach for `bc` in the slice loop** — it is absent on this host and the
script silently renders zero slices. Use shell integer arithmetic on milliseconds.
- **`-filter_complex_script` is not in every ffmpeg build**; a filtergraph with
hundreds of inputs also blows the Windows command-line limit (WinError 206). Render
one stem per batch and amix the stems, or keep the graph under ~3 inputs.
- Verify the join: `ffprobe` each slice's duration, then the concatenated file's
`nb_frames` and `duration` must equal slices × fps.

## Resumable lossless capture for deterministic browser compositions

If whole-film CLI screenshot capture times out but a clean Chrome/Puppeteer session can render the same composition, smoke-test the alternate capture at the target raster with consecutive frames and one seam. Use this route only if the project's explicit seek function draws the full composition, including nested scenes, before capture. Keep the original renderer and timeline unchanged.

1. Await the composition's readiness promise, including child compositions, fonts, and image decoding. Set the viewport to delivery pixels with device scale 1. Drive the existing seek function with `frame / fps` from the absolute timeline. Do not use playback or elapsed wall time.
2. Capture lossless PNGs in bounded batches: restart Chrome every 72 frames as a starting point, and retry an incomplete range in 18-frame batches if needed. Write temporary frames first, then rename each finished PNG to a unique zero-padded frame number. Resume only complete frames from the same source revision and raster; restart affected ranges when inputs change.
3. Assert a contiguous frame index with no gaps or extras and verify dimensions. Encode the sequence once with FFmpeg (`-framerate <fps> -start_number 0 -i frame_%06d.png`), then mux the existing timed mix. Re-probe and decode the result, inspect consecutive seam frames, and report that the recovery used direct browser capture of the same composition. Keep capture and encoding independently rerunnable.

## Guard
Never kill the Hermes processes (`Hermes`) or an MCP bridge you are actively using
(the Resolve/Adobe MCP node processes). Kill only render workers and other tasks' renders —
and tell the user you are doing it.

Killing `chrome-headless-shell` can leave the Playwright browser unusable
("install chromium-headless-shell"). Repair with, from the library root:
`node node_modules/playwright-core/cli.js install chromium-headless-shell`
(never `npx playwright install`, which fetches another version's browser).
