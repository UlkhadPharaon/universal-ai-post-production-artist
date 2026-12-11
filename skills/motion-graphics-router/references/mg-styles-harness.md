# mg-styles harness — render + debug recipe

The deterministic HTML→MP4 renderer vendored at `libs/mg-styles/harness/render.mjs`.
Contract: the demo page defines `window.DEMO = {width,height,fps,duration}` (optional) and
`window.renderAt(t)`; the harness seeks `t` per frame, so CSS animations are also seeked.

## Render

```bash
cd <repo-with-demos>          # must contain harness/ + demos/<slug>/
node harness/render.mjs demos/<slug> --out "C:/.../out.mp4" \
     --duration 4 --fps 30 --w 1920 --h 1080 --crf 16
```

Stills for a storyboard sheet — **all sample times in one call**:

```bash
node harness/render.mjs demos/<slug> --stills 1.6,4.6,7.8,14.4,18.2,23.0 --scale 0.6
```

Useful flags: `--from N --to N` (frame range), `--scale 0.5` (half-res proxy), `--mb N`
(motion-blur sub-frames), `--noaudio`, `--tmap map.json` (re-time into a reel slot).

## Getting a demo without cloning 1.2 GB

`libs/mg-styles/` ships `harness/`, `audio/`, `prompts/` — **not** `demos/`. Sparse-clone one:

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/Vincentwei1021/mg-styles-15.git mgsparse
cd mgsparse && git sparse-checkout set demos/<slug> harness lib
```

Then `npm i puppeteer-core` in that repo (the harness imports it) and copy the Windows-patched
`render.mjs` over the clone's copy if the clone predates the patch.

## Silent failure: `waitForFunction` timeout, no real error

Symptom: the render dies at `waitForFunction('window.__ready === true')` with a stack trace and
**no page error printed**. Cause is almost always a **SyntaxError in the inline module** — the
browser refuses to run the script, so `__ready` is never set and nothing else reports it.

Parse-check before rendering, and bisect to the line when it fails:

```bash
node -e "const fs=require('fs');
const h=fs.readFileSync('demos/<slug>/index.html','utf8');
const m=h.match(/<script>([\s\S]*)<\/script>/)[1];
try{ new Function(m); console.log('PARSE OK'); }catch(e){ console.log('ERR',e.message); }"
```

Bisect:

```bash
node -e "const fs=require('fs');
const L=fs.readFileSync('demos/<slug>/index.html','utf8').match(/<script>([\s\S]*)<\/script>/)[1].split('\n');
for(let i=1;i<=L.length;i++){ try{ new Function(L.slice(0,i).join('\n')); }
  catch(e){ if(e.message.includes('Invalid shorthand')) console.log('LINE',i,':',L[i-1].trim()); } }"
```

A `pageerror` listener in a throwaway puppeteer probe also prints the message directly — cheaper
than bisecting when the page has a `window.onerror` of its own.

## The typo class that causes it

`{size:27, c:INK, weight='bold'}` — assignment inside an object literal. `Invalid shorthand
property initializer`. Grep for `='` inside `\{[^}]*\}` before rendering any hand-written scene.

## Windows specifics

- `MG_CHROME` must be a native `C:/...` path to `chrome.exe`; the patched harness auto-detects
  `C:/Program Files/Google/Chrome/Application/chrome.exe`.
- GPU flags default to `--use-angle=d3d11` on Windows; if ANGLE fails the harness retries with
  SwiftShader software WebGL. Force either with `MG_GPU_ARGS`.
- Native binaries (node, ffmpeg, python) do **not** accept MSYS `/c/...` paths — pass `C:/...`.
