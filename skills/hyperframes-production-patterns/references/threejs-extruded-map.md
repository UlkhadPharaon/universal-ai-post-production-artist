# Three.js Extruded Flat-Map — Axis Discipline & Deterministic Overlays

> Class rules for broadcast-style flat choropleth maps (extruded regions filmed by a
> 3D camera) rendered deterministically (HyperFrames seek, FFmpeg). Derived from a
> real fix where "floating neighbor borders" turned out to be a local-axis bug.

## 1. The axis map (group `rotation.x = -PI/2`)

With the region group rotated -90° about X, local coords map to world as:

| Local (shape space) | World |
|---|---|
| `(sx, sy, 0)` shape point | `(sx, 0, -sy)` |
| extrusion `z: 0 → height` | altitude `y: 0 → height` |
| outline at `(sx, sy, height+ε)` | sits flat ON TOP of the slab |
| `group.scale.z 0.01→1` | slab grows UP from the ground |

**Failure mode — the vertical curtain:** pushing outline points as `(sx, height, -sy)`
puts every region contour in a VERTICAL plane spanning ±tens of units of altitude:
a wiggly cyan line crossing the whole frame, flat-looking, matching no region.
It looks exactly like stray neighbor-country borders, but no data filter will fix it.
Same family: animating `group.scale.y` squashes regions north-south instead of
growing height — always scale the extrusion axis (`scale.z` local).

**Audit-first:** before blaming the GeoJSON, print per-feature bboxes and confirm
all rings sit inside the expected country bbox. If clean, suspect the axes.

## 2. Overlay anchoring — single pass, never tweened positions

World-anchored HTML/SVG labels (markers, leaders, arc labels, mini labels) must be
projected in ONE place: the per-frame render function, AFTER the camera is final:

```js
function renderAt(time){
  camera.position.set(...); camera.lookAt(...);
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld(true);   // matrices of THIS frame, not last frame's
  updateOverlays();                 // ALL world->screen projections here
  composer.render();
}
```

Rules:
- Tween engines (GSAP) own **opacity/scale/counters/gauges only** — never `left/top/x/y`
  of a world-anchored element. A tweened screen position can only match the true
  camera path if the camera is perfectly linear — it never is (easing, drift, DOF).
- Reposition labels **every frame they could be visible**, not just during a 1 s
  intro tween while the camera keeps moving for 15 s (classic frozen-then-drift).
- Fill label TEXT eagerly after data load; show/hide via opacity tweens. Never use
  timeline side-effect callbacks (`tl.add(fn)`) for content — they are not seek-safe.
- Keep `camera.updateMatrixWorld(true)` immediately before projecting: `Vec3.project()`
  reads the matrices as-is, and the renderer only refreshes them inside `render()`.

## 3. City-lights particle recipe (no white veil)

- `THREE.PointsMaterial` WITHOUT a `map` renders HARD SQUARES. Always assign a
  radial-gradient `CanvasTexture` (white core → transparent edge, 64px is enough).
- ONE additive layer, capped (~0.5 opacity, per-point intensity 0.5–0.75).
  A second "glow" layer sharing the geometry doubles accumulation → clipping.
- Bloom threshold ABOVE particle energy (`strength 0.45, radius 0.4, threshold 0.55`)
  so bloom reacts to neon contours/arcs only, never to the particle field.
- `toneMappingExposure <= 1.0`; `depthWrite:false` on ALL transparent layers
  (points, pulses, trails) — a depth-writing pulse occludes points behind it and
  punches a black disc in the field (the "trou noir").
- Density sanity: ~1200 points for a country-sized map; wide shots need FEWER
  on-screen points, not more.

## 4. Quantitative validation (do before any full render)

- `check` (or 5 stills) at representative times → run `scripts/frame-whiteclip.py`.
- Map scenes: clipped-white (`all channels > 235`) must be **≤ 0.3 %**
  (measured 0.00–0.09 % after the fix vs an unreadable corridors scene before).
  Higher = particle/bloom regression. Outro/title frames legitimately read higher.
- Visually scan the ASCII thumbnails for vertical structures (curtain regression)
  and confirm leaders connect callouts to markers, minis ring the country.

## 5. Light-theme lighting — physical units bite (verified Sept 2026, Ivory `#F4F1EA`)

Dark-first scenes hide under-lit Three.js lights because emissive materials +
bloom carry the look. Remove the dark (light background, low emissive) and the
true canvas renders ~0.6x albedo: sand floors read mid-taupe, region tops match
the floor, small text over canvas fails contrast.

Root cause: three r155+ defaults to physical light units (`useLegacyLights=false`);
Hemisphere 1.4 / Directional 1.2 intensities tuned for dark scenes are dim there.
Light themes need ~2-3x: here Hemisphere 1.4->3.2, Directional 1.2->2.8, rim->0.8
(ACES rolls the highlights off; no clipping observed).

Pattern: parameterize ALL light intensities per theme (`TH.lights=[hemi,dir,rim]`)
alongside colors/bloom — neon keeps `[1.4,1.2,0.35]`, ivory uses `[3.2,2.8,0.8]`.

Diagnostic that pointed here: the "washed-out white" frame the client complained
about was a white CSS vignette veil washing the canvas; removing the veil revealed
the dim canvas underneath. When a frame looks washed out, sample corner (CSS/DOM
zone) vs center (canvas zone) separately — a veil bug and a lighting bug need
opposite fixes.
