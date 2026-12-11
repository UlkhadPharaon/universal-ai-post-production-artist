# HyperFrames Error Codes — Session Reference

Documenting the exact error messages encountered during the Studio Voix d'Or promo session (2025-07-23) with root causes and fixes.

---

## Error Catalog

### `Not a directory: C:\Users\ulric\StudioVoixdOr\video\composition.html`
**Command:** `hyperframes lint composition.html`
**Root cause:** `lint` expects a project directory, not a file path. The tool looks for `index.html` at the directory root.
**Fix:** Run `hyperframes lint .` from project root, or `hyperframes lint ./project-dir`

---

### `No composition found in C:\Users\ulric\StudioVoixdOr\video`
**Command:** `hyperframes lint .` (before index.html existed)
**Root cause:** No `index.html` with `data-composition-id` at project root.
**Fix:** Create `index.html` with root composition element, or run `hyperframes init` first.

---

### `missing_timeline_registry: Missing window.__timelines registration`
**Lint output** on index.html
**Root cause:** GSAP timeline created but never registered to `window.__timelines["comp-id"]`.
**Fix:** Add after timeline creation:
```javascript
window.__timelines = window.__timelines || {};
window.__timelines["studiovoixdor-promo"] = master;
```

---

### `overlapping_clips_same_track: Track 4: clip ending at 6.5s overlaps with clip starting at 1.5s`
**Lint output** on index.html
**Root cause:** Two elements with same `data-track-index` have overlapping `[data-start, data-start+data-duration]` ranges.
**Fix:** Assign unique `data-track-index` per concurrent visual element, or stagger so ranges don't overlap.

---

### `media_in_subcomposition [music]: <audio id="music"> is inside a sub-composition`
**Lint output** on compositions/index.html
**Root cause:** `<audio>`/`<video>` source elements placed inside a file mounted via `data-composition-src`. The runtime only drives media that are direct children of the root `#root` in index.html.
**Fix:** Move all `<audio>` and `<video src="...">` to root index.html as direct children of `#root`. Sub-compositions are visual-only.

---

### `gsap_infinite_repeat: GSAP tween uses repeat: -1 (infinite)`
**Lint output** on index.html
**Root cause:** `repeat: -1` breaks deterministic frame capture — engine seeks to exact frame times.
**Fix:** Calculate finite repeats:
```javascript
const repeats = Math.max(0, Math.floor(DURATION / CYCLE) - 1);
master.to("#orb", { repeat: repeats, ... });
```

---

### `gsap_css_transform_conflict: "#progress" has CSS transform: scaleX(0) and a GSAP tween animates scaleX`
**Lint output** on index.html
**Root cause:** CSS `transform` + GSAP animating same property → GSAP overwrites full transform matrix, losing CSS-origin centering.
**Fix:** Remove CSS transform. Use `transform-origin` in CSS, let GSAP own transform via `fromTo`:
```css
#progress { transform-origin: left center; }  /* NO transform: scaleX() */
```
```javascript
master.fromTo("#progress", { scaleX: 0 }, { scaleX: 1, ease: "none" }, 0);
```

---

### `timed_element_missing_clip_class: <div> has timing attributes but no class="clip"`
**Lint output** on index.html
**Root cause:** Elements with `data-start`/`data-duration` need `class="clip"` for HyperFrames runtime visibility control.
**Fix:** Add `class="clip"` to every timed element.

---

### `multiple_root_compositions: Multiple root-level HTML files with data-composition-id: composition.html, index.html`
**Lint output** on project root
**Root cause:** Two files at project root have `data-composition-id` — runtime may discover both, causing duplicate audio.
**Fix:** Keep exactly one root `index.html` with `data-composition-id`. Delete or rename others (e.g., `composition.html` → move to `compositions/` or delete).

---

### `host_missing_composition_id: Composition host for "compositions/index.html" is missing data-composition-id`
**Lint output** on index.html mounting sub-comp
**Root cause:** `<div data-composition-src="...">` host element lacks `data-composition-id`.
**Fix:** Add `data-composition-id` to host:
```html
<div data-composition-src="compositions/scene-1.html" data-composition-id="scene-1" ...></div>
```

---

### `google_fonts_import: Composition loads fonts from fonts.googleapis.com`
**Lint warning** (not blocking)
**Root cause:** External font requests add latency and can fail during render compilation.
**Fix:** For production, download woff2 to `assets/fonts/` and use local `@font-face`. Dev: Google Fonts is fine.

---

## Session Notes

**Project:** Studio Voix d'Or promo — 25s vertical (1080×1920) Reels/Shorts/TikTok
**Date:** 2025-07-23
**Agent:** Jordan (Hermes profile: jordan)
**Hardware:** i9-14900K / RTX 5090 / 128GB DDR5 / Windows 10
**Node:** v22.11.0 (npm 10.9.0)
**HyperFrames:** 0.7.68
**FFmpeg:** 8.1.1 (NVENC available)

**Final render:** `renders/studio_voix_dor_promo.mp4` — 1.4 MB, 25.002s, h264 1080×1920@30fps, AAC audio
**Verification:** `ffprobe` confirms specs ✅

**Next step:** Replace `assets/silence_25s.mp3` placeholders with real audio from:
- `qwen3-tts` (ComfyUI) → French + African accent voiceover
- `ace-step` (ComfyUI) → Afrobeats/talking drum instrumental bed