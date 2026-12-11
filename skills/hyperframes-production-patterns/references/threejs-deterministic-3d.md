# Three.js inside a HyperFrames composition — deterministic 3D that actually renders

Applies to any composition where the picture is a Three.js scene (product film, object study,
procedural 3D) rather than DOM. Companion to `references/threejs-extruded-map.md`, which covers
geographic extruded maps; this file covers object/product work.

---

## 1. The determinism contract

The capture engine seeks the registered timeline frame by frame. **`requestAnimationFrame` never
runs during capture**, and any animation driven by wall-clock time will render as a still.

The working pattern: tween a plain object, render from it in `onUpdate`.

```html
<div id="stage" data-composition-id="d2" data-start="0"
     data-width="1920" data-height="1080" data-fps="30" data-duration="9.0">
  <canvas id="c" class="clip" data-start="0" data-duration="9.0" data-track-index="0"></canvas>
  <!-- HTML typography overlays sit above the canvas as normal clips -->
</div>

<script type="importmap">
{"imports":{
  "three":"https://cdn.jsdelivr.net/npm/three@0.169.0/build/three.module.js",
  "three/addons/":"https://cdn.jsdelivr.net/npm/three@0.169.0/examples/jsm/"
}}
</script>
<script type="module">
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const W = 1920, H = 1080;
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);                 // never let DPR change the output size
renderer.setSize(W, H, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0a0b0d);

// environment is the single biggest realism lever for metal
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

const cam = new THREE.PerspectiveCamera(34, W / H, 0.1, 100);

/* ---- one state object is the only source of truth ---- */
const st = { camZ: 7.4, camY: 1.15, rot: -0.5, rotX: 0.0, exp: 1.15 };

function render() {
  cam.position.set(0, st.camY, st.camZ);
  cam.lookAt(0, 0.18, 0);
  group.rotation.y = st.rot;
  group.rotation.x = st.rotX;
  renderer.toneMappingExposure = st.exp;
  renderer.render(scene, cam);
}
render();                                    // frame 0 must exist before the first seek

const tl = gsap.timeline({ paused: true, onUpdate: render });
tl.to(st, { camZ: 4.9, camY: 1.42, duration: 3.4, ease: 'power2.out' }, 0.0);
tl.to(st, { rot: 1.25, rotX: 0.10, duration: 2.6, ease: 'sine.inOut' }, 5.4);
tl.to(st, { exp: 0.55, duration: 0.9, ease: 'power2.inOut' }, 7.15);

window.__timelines = window.__timelines || {};
window.__timelines.d2 = tl;
</script>
```

**Rules.**
- Call `render()` once before registering the timeline, so frame 0 is not whatever the default camera saw.
- Everything the camera sees must be a pure function of `st`. No `Date.now()`, no unseeded `Math.random()` (use a `mulberry32`-style PRNG with a fixed seed, and record the seed on screen if the piece is procedural).
- Importmaps + `type="module"` work in headless Chrome, but the script is deferred: register `window.__timelines` inside the module and let the producer's readiness poll find it. If the timeline is slow to appear, the log shows `sub_timeline_readiness_timeout` before `pollSubCompositionTimelines complete (ready)` — a warning, not a failure.

---

## 2. Capture cost — WebGL takes the slow path

Observed log line:

```
[engine] fast capture: falling back to screenshot capture — webgl-context detected
         (drawElementImage cannot reproduce it; see fast-capture-limitations.md)
[initSession:screenshot] static-frame dedup: disabled (canvas/webgl)
```

Consequences: every frame is a real screenshot, and repeated frames are not deduplicated.
Measured on an RTX 3050 laptop, 1080p, 1 worker:

| Piece | Frames | Time |
|---|---|---|
| 2D DOM + GSAP, 8.4 s | 252 | ~40 s |
| Canvas 2D generative, 9.0 s | 270 | ~60 s |
| Three.js 3D, 9.0 s | 270 | ~93 s |

Budget accordingly, and prefer one 3D hero piece over several in a single deliverable.

---

## 3. Lighting — physical units since r155

`SpotLight` / `PointLight` intensity is in candela and falls off with `decay`. Values that look
reasonable on a `0–1` mental model produce a nearly black frame. The failure mode is nasty because
**the render succeeds**: the MP4 is simply ~20× smaller than a correct one and a glance at a
thumbnail shows "a dark background with text", not "a missing object".

Working set for a single object at ~5 scene units:

```javascript
const key  = new THREE.SpotLight(0xfff4e2, 90, 26, Math.PI/6, 0.75, 1.8);
key.position.set(4.2, 5.4, 3.4); key.target.position.set(0, 0.2, 0); scene.add(key, key.target);

const rim  = new THREE.SpotLight(0xa8ccff, 70, 26, Math.PI/5, 0.95, 1.7);
rim.position.set(-4.6, 2.4, -3.6); rim.target.position.set(0, 0.3, 0); scene.add(rim, rim.target);

const fill = new THREE.PointLight(0xffd9c0, 12, 12, 2);
fill.position.set(-2.2, 0.6, 4.2); scene.add(fill);

// REQUIRED: nothing from the side lights reaches a horizontal top face
const top  = new THREE.DirectionalLight(0xfff6ea, 2.8);
top.position.set(0.6, 9, 2.2); top.target.position.set(0, 0, 0); scene.add(top, top.target);

scene.add(new THREE.AmbientLight(0xffffff, 0.55));
renderer.toneMappingExposure = 1.15;
```

Diagnostic that costs 30 seconds: render one frame at 640×360 and read the mean luma. A near-black
frame with a visible silhouette is a lighting bug, not a composition problem.

---

## 4. Materials — the three levers that separate "premium" from "CG primitive"

**Environment map (mandatory for metal).** `metalness: 1.0` reflects; it does not diffuse. With no
`scene.environment` a metal object has almost nothing to reflect and reads as painted plastic.
`RoomEnvironment` + `PMREMGenerator` is a neutral studio stand-in; ship a real HDRI for client work.

**Roughness variation (mandatory for large flat faces).** A perfectly smooth horizontal disc under
directional light has no gradient and reads as untextured grey. Break it with a procedural map:

```javascript
const cv = document.createElement('canvas'); cv.width = cv.height = 512;
const cx = cv.getContext('2d');
cx.fillStyle = '#7a7a7a'; cx.fillRect(0, 0, 512, 512);
cx.strokeStyle = '#b8b8b8';
for (let r = 5; r < 300; r += 3) { cx.beginPath(); cx.arc(256, 256, r, 0, Math.PI*2); cx.lineWidth = 1.2; cx.stroke(); }
const brushed = new THREE.CanvasTexture(cv);

const mat = new THREE.MeshPhysicalMaterial({
  color: 0x9aa0a6, metalness: 0.88, roughness: 0.22,
  roughnessMap: brushed, clearcoat: 0.8, clearcoatRoughness: 0.14, envMapIntensity: 2.4
});
```

Concentric arcs read as bead-blasted / lathe-turned. Straight streaks read as brushed. Match the
map to the finish named in the copy — a "bead blast" spec on a mirror-glossy render is an
art-direction contradiction a reviewer will catch.

**Contact shadow (mandatory for grounding).** Without one the object floats. A radial-gradient
canvas on a plane is deterministic, cheap, and needs no shadow maps:

```javascript
const sc = document.createElement('canvas'); sc.width = sc.height = 256;
const sx = sc.getContext('2d');
const g = sx.createRadialGradient(128, 128, 4, 128, 128, 126);
g.addColorStop(0, 'rgba(0,0,0,0.98)');
g.addColorStop(0.42, 'rgba(0,0,0,0.72)');
g.addColorStop(1, 'rgba(0,0,0,0)');
sx.fillStyle = g; sx.fillRect(0, 0, 256, 256);
const shadow = new THREE.Mesh(
  new THREE.PlaneGeometry(3.4, 3.4),
  new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(sc), transparent: true, depthWrite: false })
);
shadow.rotation.x = -Math.PI/2; shadow.position.y = -0.828; scene.add(shadow);
```

---

## 5. Composition with HTML

Put type in the DOM, not in the 3D scene. A canvas clip plus absolutely-positioned HTML clips gives
crisp typography, real font loading, and it survives resolution changes:

```html
<canvas id="c" class="clip" data-start="0" data-duration="9" data-track-index="0"></canvas>
<div class="scrim"></div>
<div class="title clip" data-start="0" data-duration="9" data-track-index="1">…</div>
```

Offset the object rather than the text column (`group.position.x = 0.62`) so the type stays on the
grid and the camera move does not walk the object into the headline. Verify clearance on the CLOSEST
frame, not the establishing shot — a slow dolly-in closes the gap by 30–40 %.

---

## 6. Frame-verification pass

A 3D render can be structurally correct and visually dead. Check, in this order:

1. **File size sanity.** A 9 s 1080p product piece with a lit object is ~2–4 MB. Less than ~300 KB
   means the object is missing or unlit — before looking at anything else.
2. **Silhouette.** The object must separate from the background on every frame of the move, not just
   the hero frame.
3. **Top face.** If it is a flat uniform value, the roughness map or the top light is missing.
4. **Contact.** No frame may show the object floating.
5. **Highlights.** Check for clipping; ACES at exposure 1.15 will blow a specular peak.
6. **Banding.** Dark gradients band under H.264 — add grain or raise the background slightly.
