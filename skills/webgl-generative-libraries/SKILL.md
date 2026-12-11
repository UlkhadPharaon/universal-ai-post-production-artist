---
name: webgl-generative-libraries
description: "Use when adding Three.js, p5.js or canvas to video."
version: 1.0.0
author: "Jordan (Hermes Agent)"
license: MIT
platforms: [macos, linux, windows]
prerequisites:
  commands: ["node", "npm", "ffmpeg"]
  node_version: ">=20"
metadata:
  hermes:
    tags:
      - hyperframes
      - openfilm
      - threejs
      - p5js
      - webgl
      - generative
      - canvas
      - video-production
    related_skills: [hyperframes-animation, hyperframes-core, hyperframes-production-patterns, openfilm]
    category: creative
---

# WebGL & Generative Libraries for Video Compositions

## When to Use

- Adding **Three.js, p5.js, raw Canvas 2D, WebGPU or a shader/generative layer** to a HyperFrames or OpenFilm composition.
- A canvas/render renderer comes out **black, empty or tiny** (34 KB for a full-frame scene = flat colour).
- Debugging `sub_timeline_script_failure` or a `TypeError` from a drawing library's own API.
- Deciding whether a library can be driven deterministically by a seek-based capture engine at all.

## What this covers

Three.js, p5.js, raw Canvas, WebGPU and other drawing libraries work in agent-rendered video, but only under one
rule: **the host drives the clock, never the library.** Verified on Windows (MSI GL66, RTX 3050 4GB, Node 24.18)
against HyperFrames 0.8.224 and OpenFilm 0.2.7.

---

## 1. The one rule — the host owns the clock

Both engines capture by seeking to an exact time `t`, calling your draw function, and photographing the result.
The library must therefore never run its own loop.

| Library | Own clock | How you disable it |
|---|---|---|
| **p5.js** | `draw()` rAF loop | instance mode + `noLoop()` + draw from `frame(t)`/`hf-seek` |
| **Three.js** | none by default | call `renderer.render()` inside your draw function — never `setAnimationLoop()` |
| **anime.js** | rAF autoplay | `autoplay:false` + `seek(t*1000)` |
| **Lottie** | rAF autoplay | `loop:false`, `autoplay:false` + `goToAndStop()` |

Determinism checklist (both engines):

- No `requestAnimationFrame`, `setInterval`, or `Date.now()` as the clock.
- Every visual state derives from `t` alone — **recompute, never accumulate** (`x += v` breaks seek-replay).
- Seed randomness with a PRNG keyed on `t` (`mulberry32`); never bare `Math.random()`.
- Render **last** in your draw function so the capture sees the final frame.

---

## 2. Vendoring — vendor, never CDN

A network fetch at render time is a failure mode (offline renders, CI, rate limits). Download once, verify size,
reference by relative path.

```bash
mkdir -p assets/vendor && cd assets/vendor
curl -sL "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js" -o three.module.js
curl -sL "https://cdn.jsdelivr.net/npm/p5@1.9.4/lib/p5.min.js"               -o p5.min.js
curl -sL "https://cdn.jsdelivr.net/npm/d3@7.9.0/dist/d3.min.js"              -o d3.min.js
curl -sL "https://cdn.jsdelivr.net/npm/animejs@3.2.2/lib/anime.min.js"       -o anime.min.js

# REJECT STUBS: a failed download is a 14-byte error page, not a 1MB library
for f in *.js; do s=$(stat -c %s "$f"); [ "$s" -lt 5000 ] && echo "SUSPECT $f ($s bytes)"; done
```

**Always size-check.** A silent 404 stub imports fine and renders nothing.

---

## 3. HyperFrames integration

HyperFrames seeks each frame itself and dispatches a **generic `hf-seek` event** with `detail.time` for any
custom canvas work (documented upstream in `references/runtimes.md`: *"Three.js, WebGPU, p5, canvas — draw from
`e.detail.time` in an `hf-seek` listener; set `data-duration` on the root"*).

**Required composition skeleton:**

```html
<div id="root" data-composition-id="my-comp" data-start="0" data-duration="3"
     data-width="1080" data-height="1920" data-fps="30">
  <div id="p5host" class="clip" data-start="0" data-duration="3" data-track-index="0"></div>
</div>
```

- **`data-duration` on the root is mandatory** for Three.js/p5/canvas adapters — unlike CSS/WAAPI/Lottie there
  is no duration auto-inference. Without it: *"Composition has zero duration"*.
- The canvas **must live inside the clipped root div**, not `document.body`.

### p5.js in HyperFrames

```html
<script src="./assets/vendor/p5.min.js"></script>
<script>
const DURATION = 3;
let P = null;
new p5((s) => {
  s.setup = () => {
    // CRITICAL: parent the canvas INTO the composition root, else p5 appends
    // it to document.body, outside the clip -> renders black
    s.createCanvas(1080, 1920).parent('p5host');
    s.noLoop();          // CRITICAL: disable p5's own draw loop
    s.pixelDensity(1);
  };
  s.draw = () => {};     // real drawing happens in the hf-seek handler
  P = s;
});

function paint(t) {
  const p = Math.min(1, t / DURATION);
  P.clear(); P.background(11, 18, 32);
  for (let i = 0; i < 40; i++) {
    const seed = i * 127.1;                     // seeded, not random
    P.noStroke(); P.fill(127, 212, 255, 220);
    P.circle(540 + Math.sin(seed + t*1.6)*420,
             900 + Math.cos(seed*1.7 + t*1.1)*520,
             14 + 26*Math.abs(Math.sin(seed + t*2.2)));
  }
}

window.addEventListener('hf-seek', (e) => paint(e.detail.time));
paint(0);                                       // required initial frame
</script>
```

**The p5 parenting API (verified against p5 1.9.4 source):**

| Call | Result |
|---|---|
| `s.parent('p5host')` | ✗ `TypeError: s.parent is not a function` — `parent()` is not on the sketch instance |
| `s.canvas.parent('p5host')` | ✗ `TypeError: s.canvas.parent is not a function` — `s.canvas` is the raw DOM node |
| `s.createCanvas(w,h).parent('p5host')` | ✓ **correct** — `createCanvas()` returns a `p5.Element`, which has `parent()` |

All three failure modes are caught at render time by `sub_timeline_script_failure` — the linter names the exact
line, so you find out in seconds, not after a black render.

### Three.js in HyperFrames

See the `hyperframes-animation` skill's `adapters/three.md` for the full contract (`preserveDrawingBuffer`, `setPixelRatio(1)`, `hf-seek` timing, `__hf.buildReady` for heavy setup, camera-cut constants). For a composition driven entirely by `hf-seek`, declare `data-no-timeline` alongside the explicit root duration; do not invent an empty GSAP timeline to satisfy the readiness poll. Register `window.__hf.buildReady.<key>` synchronously to the local scene module's readiness promise, which should resolve only after textures, fonts used by canvas, and the initial draw are ready. Summary:

```js
const renderer = new THREE.WebGLRenderer({ antialias:true, preserveDrawingBuffer:true });
renderer.setPixelRatio(1);                      // PIN — DPR-dependent output is not deterministic
window.addEventListener('hf-seek', (e) => {
  mesh.rotation.y = e.detail.time * 0.7;
  renderer.render(scene, camera);               // last, so capture sees the final frame
});
```

### Charts / d3 overlays

Drive them from a **GSAP tween's `onUpdate`**, not the library's own transitions — the upstream docs say so and
it keeps chart state on the single paused timeline the engine seeks. Precompute per-frame values into the
tween (`tl.set(sel, {textContent}, t)`) so seek-replay is exact; do not compute inside `onUpdate`. Full GSAP
rules: `npx hyperframes docs gsap`.

---

## 4. OpenFilm integration

OpenFilm's page contract is a single `window.film` object:

```js
window.film = {
  duration: 4,                    // optional, finite, > 0
  frame(t) { /* draw the whole picture at t */ },   // may return a Promise
  ready: loadEverything(),        // optional Promise — assets/fonts loaded before first frame
  width: 480, height: 320,        // optional; a page that is part of the picture
};
```

**One rule: the picture depends only on `t`.** Recompute everything each call; never accumulate. The host
freezes `performance.now()`, `Date`, CSS animations and `Math.random` at `t`, but drive the library explicitly
from `t` — clearer and safer.

p5.js in OpenFilm (verified):

```js
let P;
new p5((s) => {
  s.setup = () => { s.createCanvas(1080,1920); s.noLoop(); s.frameRate(30); };
  s.draw = () => {};
  P = s;
});
window.film = {
  duration: 3,
  frame(t) { if (!P) return; P.clear(); P.background(11,18,32); /* draw from t */ }
};
```

Three.js in OpenFilm (verified) — identical rules plus `preserveDrawingBuffer:true`, `setPixelRatio(1)`, and
`renderer.render()` as the last statement in `frame(t)`.

---

## 5. Verification recipe — never trust a silent render

```bash
# HyperFrames
npx hyperframes render --composition index.html -o out.mp4 --quality high --gpu

# OpenFilm
npx -y openfilm@latest look        # determinism gate + page errors + cut-off text (run as a BACKGROUND job)
npx -y openfilm@latest render

# Both: extract frames and prove the pixels moved
ffmpeg -i out.mp4 -vf "select='eq(n\,10)+eq(n\,45)+eq(n\,80)'" -frames:v 1 strip.png
```

**The render completing is not proof it worked.** Evidence to demand:

| Signal | Healthy | Broken (caught here) |
|---|---|---|
| File size | MBs for a full-frame canvas | ~30 KB = flat colour |
| Mean luma | varies, non-trivial | ~18/255 = black |
| Bright-pixel count | grows/changes monotonically | constant = frozen |
| Frame-to-frame diff | >1% of pixels | ~0.5% = static |

A pathological but real case: the **broken** render still passed the determinism gate (`same t, same picture`)
because blackness is perfectly deterministic. `look`/HC proof only that `t` determines the output — **not** that
the output is correct. Pixels are the final authority.

---

## 6. Verified results (this machine, 2026-10-31)

| Engine | Library | Result | Evidence |
|---|---|---|---|
| OpenFilm | Three.js | PASS | lit/shaded torus-knot rotating + scaling + camera dolly, 61% frame diff, 120 frames, h264_nvenc 11.0s |
| OpenFilm | GSAP | PASS | count-up rendered `10` → `2,100` → `4,199` (not frozen at 0) |
| OpenFilm | d3 + anime.js | PASS | progress bar grew monotonically across 12 sampled frames; labels changed |
| OpenFilm | p5.js | PASS | 40-particle field animated, 90 frames in 9.7s |
| HyperFrames | p5.js | PASS (after fix) | 1.2 MB, bright pixels 2.04%→2.77%→3.54% across frames |
| HyperFrames | d3.js | PASS | label + progress bar driven from GSAP tween |

Note: HyperFrames p5 first failed at 34.6 KB / near-black because `createCanvas()` had no parent and p5 appended
the canvas to `document.body`, outside the clipped composition root.

---

## 7. Software WebGL note (RTX 3050 laptop)

OpenFilm warns `! WebGL runs in software (ANGLE ... SwiftShader): slow, and pictures may differ from a GPU`.
Renders stay **correct** but Three.js-heavy scenes crawl — reduce geometry segments and particle counts on
4GB laptops. HyperFrames with `--gpu` uses hardware NVENC for encoding; capture itself is CPU/screenshot-based.

---

## See Also

- `hyperframes-animation` → `adapters/three.md` (full Three.js contract), `adapters/lottie.md`, `adapters/animejs.md`
- `hyperframes-core` — composition contract, `data-*` attributes, deterministic render
- `hyperframes-production-patterns` — the GSAP pitfalls (§23 `onUpdate` under seek, §16/§17 render output)
- `openfilm` — the OpenFilm format, Studio, `look` QC gate, NLE export, `references/libraries.md`