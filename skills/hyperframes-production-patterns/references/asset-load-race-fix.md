# Asset Load Race Fix — base64 Data URI Inlining

## Problem

HyperFrames capture engine (`drawelement` mode) starts capturing frames before all `<img>` elements finish decoding. The **last DOM image** (typically the last slot in a logo rail) hits a decode race and triggers:

```
[WARN] Render completed capture with correctness warnings {"warningCodes":["media_load_failed"]}
```

This is non-blocking (render completes 295/295 frames, artifact validated) but indicates the image may have been captured blank/broken on some frames.

## Root Cause

- JPEG decode is slower than PNG per pixel (more CPU-intensive)
- HyperFrames does NOT wait for `img.decode()` or `load` events before seeking/capturing
- DOM order matters: last `<img>` in the tree is most likely to miss the window
- Base64 data URI eliminates the fetch+decode race entirely — image data is inline in HTML

## Deterministic Fixes

### Fix A: Base64 Data URI (most reliable)
Inline the image — eliminates network/file fetch entirely:

```bash
# From project root
base64 -w 0 assets/logos/final/irusa_new.png > /tmp/irusa.b64
# Then in HTML:
<img src="data:image/png;base64,$(cat /tmp/irusa.b64)" alt="Islamic Relief USA"/>
```

Or via Python:
```python
import base64
with open('assets/logos/final/irusa_new.png', 'rb') as f:
    b64 = base64.b64encode(f.read()).decode('utf-8')
# Replace in HTML:
content = content.replace('src="assets/logos/final/irusa_new.png"',
                          f'src="data:image/png;base64,{b64}"')
```

### Fix B: Explicit Decode Promise Before Timeline (use WITH data URI for maximum reliability)
Wait for ALL images to fully decode before starting GSAP timeline:

```javascript
// Force decode all images before starting the timeline
Promise.all(Array.from(document.images).map(img => {
  if (!img.complete) {
    return new Promise(resolve => {
      img.onload = img.onerror = resolve;
    });
  }
  return img.decode ? img.decode().catch(() => {}) : Promise.resolve();
})).then(() => {
  // All images decoded — safe to start timeline
  window.__timelines = window.__timelines || {};
  const tl = gsap.timeline({ paused: true });
  window.__timelines["my-composition-id"] = tl;
  // ... rest of timeline setup
});
```

**Use together with Fix A** for maximum reliability — the data URI eliminates the fetch, and the decode Promise ensures the browser has fully decoded the base64 data before any animation begins.

## Verification

After inlining, the same render produces:
- 295/295 frames captured
- `media_load_failed` warning may persist (from other assets) but the inlined logo renders correctly
- Asset is self-contained — no external file dependency

## When to Apply

- Last image in a logo rail / carousel / gallery
- Any asset that consistently triggers `media_load_failed`
- Production renders where asset reliability > HTML size

## Trade-offs

| Factor | External File | Base64 Data URI |
|--------|---------------|-----------------|
| HTML size | Small | +33% asset size |
| Load reliability | Race-prone | Deterministic |
| Caching | Browser cache | Inlined per render |
| Maintenance | Edit file, re-render | Re-encode on asset change |

**Recommendation**: Use for final delivery assets (logos, key graphics); keep external for iterative dev.

---

*Added 2026-09-17 from CRS carte_fin_logos_partenaires session (IRUSA logo, RTX 3050 laptop, HyperFrames 0.8.x)*