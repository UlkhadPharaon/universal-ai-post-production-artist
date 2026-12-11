# Building a brand world3d carousel from scratch (type-as-hero)

Validated procedure for a world where ONE extruded brand word/phrase is the hero across 6 slides
(used for Studio Voix d'Or "Le Mot d'Or"). Forking an example keeps the harness; the world, lights
and slides are yours.

## 1 · Fork + strip
```bash
bash engines/world3d/scripts/new_carousel.sh <closest-example> "<project-dir>"
cd "<project-dir>"
```
Keep `src/core.js`, `src/gl.js` (bgQuad factory + seamBlend), `tools/` untouched. Delete the example's
product slides and `particles.js`. Rewrite `build.mjs` to bundle only what you use (drop the
product assets/board GLB/audio); keep the `/*FONTS*/` + `/*APP*/` slots and the Cinzel/JBM font list.

## 2 · Brand config module
`src/brand.js` exports `{ word, kicker, tagline, s: [[kicker, sub] x6], ctaDot }`. Each carousel in a
series = one copy of the project with a different `brand.js` word — same rig, new phrase. Main.js
fills `.k1/.sub/.swipe span` from it at boot.

## 3 · Shared world module (`svoworld.js`) — the pattern that works
- `stageBg(ctx, i)`: one `bgQuad` per slide. Uniforms `uKick` (beat env), `uFlash`, `uHalo`, `uWordX`,
  and an array of beam angles for cone lights. Floor line at ~74% height with a gold reflection pool
  under the word; a soft top scrim (`col *= mix(0.62,1.0,smoothstep(0,250,p.y))`) keeps captions
  readable over the glow; a mild vignette. Seam colours identical on both sides so blends are invisible.
- `buildWord(ctx, i, text, opts)`: `TextGeometry` (Cinzel-Black or client display font), gold
  `MeshStandardMaterial` (color 0xD4AF37, metalness 1, roughness ~0.24, envMapIntensity ~1.6),
  **auto-fit by geometry bbox**: `fit = min(880/w, 520/h)` so any phrase length fits the frame.
  Store `mesh.userData.base = scale*fit`; slide modules multiply THAT, never a magic pixel scale.
  Position: `mesh.position.set(xLocal - W/2, H/2 - yScreen*H, 0)`; main scene y-up, slide-centred.
- `lights(scene,...)`: dim warm ambient + a key directional + two gold point rims (chrome/env reads
  need a bright env map — keep `RoomEnvironment` PMREM in main.js).
- `embers(n)`: instanced-quad gold motes rising across the whole strip (seam-crossing), additive,
  positions computed from `t` alone so loops are exact.

## 4 · Six slides, one job each (all `update(t)` pure functions of t in [0,8))
1. hook: word flies in with `eOutBack`, slam flash at ~2.0, breath afterwards
2. macro glide: x sweep + slight z dip, rim flash when the word passes at 4.0
3. matter: word + floor-reflection clone (scale y -1, opacity ~0.3), molten additive wave sweeping
4. rhythm: word pumps on `kick` (beats 1+3), DOM meter bars on the 120 BPM grid, side lamps trading
5. lights: additive cones swinging, word turning broadside through the beams
6. CTA: settled turn + glow sprite + DOM CTA/tagline

## 5 · Build, render, QC
```bash
node build.mjs && node tools/render.mjs all && node tools/mux.mjs
node tools/sheet.mjs qa/sheet.jpg "0,2,4.15,6,7.95" "1-6"
node tools/seams.mjs qa/seams.jpg "4.15"
node tools/shots.mjs qa "1:4.15"     # any single frame, full size
```
ffprobe each final: expect `h264,1080,1350,240`, duration 8.000000. Silent is fine when the user's
rule is muted-by-default. Verify chroma/level specs with the delivery-qc skill before handover.

## Pitfalls (each cost a render cycle)
- Do not redeclare `col` inside a `bgQuad` body — the wrapper already declares it; GLSL errors print
  in the render log but do not stop it.
- Both `scene.add(mesh)` and any reflection mesh share the geometry — translate the geometry once,
  never per-mesh.
- Ember sprites rising past the top edge: kill alpha with `sin(ph*PI)` envelope, not a hard clip.
- Keep 72px clear of the top-right/bottom-right corners for platform overlays on every slide.
