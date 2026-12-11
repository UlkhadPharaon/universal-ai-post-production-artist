# Asset Swap in Standalone Composition — Quick Iteration Pattern

## Context

During a standalone composition render session (no project root, `hyperframes render -c compositions/x.html`), the user requested:
1. Remove one logo (US flag) from a 7-logo conveyor
2. Replace another logo (IRUSA) with a new source file

Both completed in < 2 min each via direct file swap + re-render.

## Pattern: Remove an Element

**Composition change:**
- Delete the `<div class="clip slot" id="slot-usflag">...</div>` from the HTML
- Update conveyor math: `ROW_LEFT` recentered for N-1 logos, `startXOf` uses `(N-1 - i)` instead of `(N - i)`

**Code change (2 lines in GSAP config):
```javascript
const ROW_LEFT    = 229;  // was 105 for 7 logos → (1920 - 5*248)/2 = 229 for 6
const startXOf = (i) => 1920 + 150 + (5 - i) * SLOT_W;  // was (6 - i)
```

**Re-render:** Same command, same output filename (overwrites)

## Pattern: Replace an Asset

**Asset swap:**
```bash
# Source: JPG from client folder
cp "D:/PROJET CRS 2026/document/Logos divers/New logo IRUSA.jpg" \
   "D:/PROJET CRS 2026/HABILLAGE_HYPERFRAMES/assets/logos/final/irusa.png"
```

**Note:** The composition references `irusa.png` — the new JPG was converted to PNG (same filename) so no HTML change needed. The composition's CSS `max-width:170px; max-height:118px` handles the new aspect ratio automatically.

**Re-render:** Same command, same output filename

## Why This Works Fast

1. **No project root** = no lint, no sub-comp mounting, no audio mixing
2. **Self-contained HTML** = single file to edit
3. **Relative asset paths** = assets sit next to composition, no path rewiring
4. **Hot-reload friendly** = HyperFrames compiles fresh each render
5. **Deterministic** = same compile → same capture → identical timing

## Verification Checklist (each iteration)

- [ ] `ffprobe` confirms: duration, frame count, resolution, codec
- [ ] File size plausible (1.3–1.4 MB for this comp)
- [ ] Self-verify PSNR ≥ 44 dB in render log
- [ ] Visual spot-check: extract mid-frame, confirm logo row correct

## Time Budget

| Step | Time |
|------|------|
| Edit HTML (remove element) | ~30s |
| Swap asset file | ~15s |
| Re-render | ~16s |
| Verify | ~15s |
| **Total per iteration** | **~1 min** |

## When to Use This Pattern

- Client review cycles on a single card/end-card
- Asset updates (logo refresh, typo fix in rasterized text)
- A/B comparisons (render v1, v2, v3 to different filenames)
- No timeline/motion changes needed

## When NOT to Use

- Timeline/motion changes → edit GSAP, verify with `check --snapshots`
- New audio track → need project root with audio at root level
- Multi-scene sequence → need project structure

---

*Added 2026-09-17 from CRS BF4318 session: US flag removed, IRUSA logo replaced, 3 renders in 5 min.*