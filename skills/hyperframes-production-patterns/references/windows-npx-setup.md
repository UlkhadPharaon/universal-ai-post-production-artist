# HyperFrames Windows + npx Setup Guide for Jordan

## The Core Problem

`@hyperframes/cli` is **not published to npm** as a standalone package. It's part of a monorepo (`heygen-com/hyperframes`) that uses **Bun workspaces** — which npm/pnpm/yarn cannot install directly due to `workspace:*` protocol dependencies.

## What Works on Windows (Current State)

### Option 1: Use `npx --yes hyperframes@0.7.63` (What We Verified Works)

```bash
# From any project directory with a valid composition
cd /c/Users/ulric/hyperframes-social
npx --yes hyperframes@0.7.63 render
```

**Verified behavior:**
- Downloads and runs `@hyperframes/cli@0.7.63` + its transitive deps
- Works on Node 22.11.0 (shows engine warnings for >=22.12.0 but executes)
- Requires `package.json` with `"type": "module"` in project root
- Uses project's `hyperframes.config.json` if present

**Limitations:**
- Pinned to whatever version exists on npm (0.7.63 as of 2025-07-23)
- Engine warnings for Node < 22.12.0
- No access to latest main-branch features/fixes

### Option 2: Build from Source (Requires Bun)

```bash
# Prerequisite: Install Bun on Windows (currently fails on Windows native)
# curl -fsSL https://bun.sh/install | bash

# Then:
git clone https://github.com/heygen-com/hyperframes.git
cd hyperframes
bun install
bun run build
# CLI binary at packages/cli/bin/hyperframes.mjs
```

**Status:** Bun Windows installer fails with download errors (observed 2025-07-23). Use WSL2 instead.

### Option 3: WSL2 + Bun (Recommended for Latest)

```bash
# In WSL2 Ubuntu:
curl -fsSL https://bun.sh/install | bash
git clone https://github.com/heygen-com/hyperframes.git
cd hyperframes
bun install
bun run build
# Symlink or alias the CLI
```

Then from Windows PowerShell:
```powershell
wsl --cd ~/hyperframes ./packages/cli/bin/hyperframes.mjs render /mnt/c/Users/ulric/project/composition.html -o /mnt/c/Users/ulric/project/output.mp4
```

## Project Setup for npx hyperframes

**Required files in project root:**

```
my-video/
├── package.json              ← REQUIRED: "type": "module"
├── hyperframes.config.json   ← Optional but recommended
├── composition.html          ← Or index.html
└── assets/
    ├── music.mp3
    └── bg.png
```

**Minimal `package.json`:**
```json
{
  "name": "my-video",
  "private": true,
  "type": "module",
  "scripts": {
    "render": "npx --yes hyperframes@0.7.63 render",
    "preview": "npx --yes hyperframes@0.7.63 preview",
    "lint": "npx --yes hyperframes@0.7.63 lint"
  }
}
```

Then: `npm run render` (or `npx --yes hyperframes@0.7.63 render` directly)

## RTX 5090 / NVENC Config (hyperframes.config.json)

```json
{
  "output": {
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "format": "mp4"
  },
  "encoding": {
    "codec": "hevc_nvenc",
    "preset": "p7",
    "cq": 20,
    "pix_fmt": "yuv420p",
    "audioCodec": "aac",
    "audioBitrate": "192k"
  },
  "renderer": {
    "chromeFlags": [
      "--disable-gpu",
      "--disable-software-rasterizer",
      "--no-sandbox",
      "--disable-dev-shm-usage",
      "--memory-pressure-off",
      "--max_old_space_size=8192",
      "--disable-background-timer-throttling",
      "--disable-backgrounding-occluded-windows",
      "--disable-renderer-backgrounding"
    ],
    "puppeteer": { "headless": "new" }
  }
}
```

## Verified Working Command (from this session)

```bash
cd /c/Users/ulric/hyperframes-social
npx --yes hyperframes@0.7.63 render composition.html -o output.mp4
```

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `npx: command not found` | Add `C:\Program Files\nodejs` to PATH |
| `hyperframes not found` | Run from project root with `package.json` present |
| `ENOENT composition.html` | Check file path; use absolute path on Windows |
| Chrome OOM / crash | Increase `--max_old_space_size`; close other Chrome instances |
| FFmpeg `hevc_nvenc` not found | Verify `ffmpeg -encoders | grep nvenc`; update NVIDIA drivers |
| Audio out of sync | Ensure audio sample rate matches (48kHz); use WAV for VO |
| Engine warning Node < 22.12.0 | Upgrade Node via nvm: `nvm install 22.12.0 && nvm use 22.12.0` |

## Quick Test Composition

```html
<!-- test.html -->
<div id="root" data-composition-id="test" data-start="0" data-duration="5" data-width="1080" data-height="1920" data-fps="30" data-background="#0a0a0a">
  <div class="clip" data-start="0.5" data-duration="4" data-track-index="1" style="font-size:72px;color:#00ffc8;text-align:center;position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);">Test</div>
  <audio data-start="0" data-duration="5" data-track-index="10" data-volume="0.3" src="assets/music.mp3"></audio>
  <script type="module">
    import { gsap } from "https://cdn.jsdelivr.net/npm/gsap@3.12.5/+esm";
    window.__timelines = { test: gsap.timeline({paused:true}) };
    gsap.from(".clip", {opacity:0, y:50, duration:1, ease:"power3.out"});
  </script>
</div>
```

Run: `npx --yes hyperframes@0.7.63 render test.html -o test.mp4`