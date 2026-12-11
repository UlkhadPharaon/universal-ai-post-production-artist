# Motion measurement battery (frame-level, Windows, no GPU required)

Run this when layout/metrics exist but *how elements move* is unproven. Plugs into the Review stage; complements cut-boundary detection. Scripts inline (PIL + stdlib only); ffmpeg for frame extraction with `-fps_mode passthrough` (NOT `-vsync 0` — removed in ffmpeg 9).

## 1. Transition signature from frame-metrics.csv
Per camera move: cluster boundary candidates (gap<=4f), within +/-20f find contiguous frames with delta >= max(4.0, 3*median_baseline) around the peak. Span <=2f => hard-cut signature (1-frame RGB spike). 3-5f => fast ramp. >=6f => animated ramp (asymmetric in/out tells the direction of motion energy). Baseline delta matters: locked-canvas refs sit at ~0.1-1.5, global-motion refs at ~1.5-2. Read span, not peak height.

## 2. Blur is invisible to RGB delta — use sharpness instead
Motion blur preserves local means, so block-delta misses it. FIND_EDGES mean per frame tracks it: luxury whip = edge-energy drops ~34% over ~4f in, ~7f resolving (asymmetric). Blur pulses used to hide content swaps read as a slowly dipping curve with a 1f RGB spike at the trough — that's the hidden cut; do NOT promote it to a `cut` observation, mark it transition + uncertainty.

## 3. Ghost-overlay for camera vs element motion
Pair two hold-beat frames (start vs late). Two images: (a) 50% blend — doubled edges = motion happened; (b) abs-diff amplified x6 — where. Whole-frame doubling on background grid/marks = ambient camera drift/zoom/Ken Burns (luxury refs do 1-3% push-in over holds). Localized diff = element motion (camera locked). No diff = static canvas.

## 4. Iris / binary-flip / cut verification
Center-crop luma per frame resolves two-phase iris (cover ~2f, emerge ~6f). Binary flips and hard cuts: single 1-frame delta spike, mean frame diff > ~25. Iris phases also show as fast collapse then slow rise of center luma.

## 5. Strips for easing character
Extract every 1-4th frame of an entrance (ffmpeg `select='eq(n,f1)+eq(n,f2)...'`, label frames). Read: word stagger (4-8f typical), settle (4-6f), text = fade+slide monotonic (NEVER overshoots in this family) while props DO overshoot (back-out ~5%); prop entrances are slide-from-edge (no fade), scale-pop, or grow+rotate+blur-in.

## 6. Count-ups
Odometer roll with ease-out (big early jumps, tiny late), typically ~30f, lands by value FREEZE (no scale pulse). Verify by reading printed values, not deltas.

## 7. Pitfalls
- Vision models misread black gutters as black frames and single-column frames as "black screens" — verify with per-frame mean luma before trusting any such reading.
- Frozen-frame dumps: ffmpeg 9 needs `-fps_mode passthrough` with `-vf select=` or output has zero frames.
- Contact sheets: labels go in a 20px footer strip, not overlaying the image.
- One reference can change after pixel re-checks — re-run `review` after correcting a decision or the DNA's evidence pointers stale.
