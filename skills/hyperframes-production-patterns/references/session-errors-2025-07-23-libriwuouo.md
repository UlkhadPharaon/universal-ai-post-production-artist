# Session Error Transcripts — 2025-07-23 (Libriwuouo Promo)

## Context
Jordan session: Create 30s vertical (1080×1920) promo video for "Libriwuouo" AI accounting tool using HyperFrames only, with royalty-free background music, no voiceover.

## Environment
- Windows 10, Git Bash (MSYS2)
- Node.js 22.11.0, npm 10.9.0
- FFmpeg 8.1.1 with NVENC (RTX 5090)
- HyperFrames repo cloned to `/c/Users/ulric/hyperframes-repo`

---

## Error 1: @hyperframes/cli not on npm

```bash
npm install -g @hermes-project/hyperframes
# → npm error 404 Not Found - GET https://registry.npmjs.org/@hermes-project/hyperframes
npm install -g @heygen/hyperframes
# → npm error 404 Not Found - GET https://registry.npmjs.org/@heygen/hyperframes
```

**Root cause**: Package is not published to npm registry. It's a Bun monorepo workspace package.

---

## Error 2: Bun install fails on Windows native

```bash
curl -fsSL https://bun.sh/install | bash
# → Warning: Failed to open the file /c/Users/ulric/.bun/bin/bun.zip
# → curl: (23) client returned ERROR on write of 16384 bytes
# → error: Failed to download bun from "https://github.com/oven-sh/bun/releases/latest/download/bun-windows-x64.zip"
```

**Root cause**: Bun's Windows installer downloads a zip that fails in Git Bash/MSYS2 environment.

---

## Error 3: npm workspace protocol unsupported

```bash
cd /c/Users/ulric/hyperframes-repo && npm install
# → npm error code EUNSUPPORTEDPROTOCOL
# → npm error Unsupported URL Type "workspace:": workspace:*
```

```bash
cd /c/Users/ulric/hyperframes-repo/packages/cli && npm install
# → Same error
```

```bash
cd /c/Users/ulric/hyperframes-repo && npm install --workspaces=false
# → Same error (workspace: deps in root package.json)
```

**Root cause**: Monorepo uses `workspace:*` protocol which only Bun/pnpm/Yarn understand. npm does not support it.

---

## Error 4: npx pnpm broken

```bash
npx pnpm install
# → node:internal/modules/cjs/loader:1252 throw err; Error: Cannot find module 'C:\Users\ulric\hyperframes-repo\pnpm install'
```

**Root cause**: `npx pnpm` tries to execute `pnpm` as a Node script, not as a binary.

---

## Error 5: CLI entry point needs build

```bash
node /c/Users/ulric/hyperframes-repo/packages/cli/bin/hyperframes.mjs --help
# → Error [ERR_MODULE_NOT_FOUND]: Cannot find module '.../dist/runtimeVersion.js'
```

**Root cause**: Source uses `../dist/` imports but `dist/` doesn't exist until `bun run build` (which requires Bun).

---

## Error 6: npx hyperframes@0.7.63 works but with engine warnings

```bash
cd /c/Users/ulric/hyperframes-social && npx --yes hyperframes@0.7.63 --help
# → npm warn EBADENGINE Unsupported engine: package '@puppeteer/browsers@3.0.6' required { node: '>=22.12.0' }, current { node: 'v22.11.0' }
# → ...similar for puppeteer-core, yargs, chromium-bidi, yargs-parser
```

**But**: Command actually executes and shows help. This is the **only working path on Windows native** as of 2025-07-23.

---

## Error 7: npx from wrong directory

```bash
cd /c/Users/ulric && npx --yes hyperframes@0.7.63 render ...
# → ENOENT: no such file or directory, open 'C:\Users\ulric\composition.html'
```

**Root cause**: npx runs in cwd; must run from project root with `package.json` and `composition.html`.

---

## Working Solution Summary

| Goal | Command |
|------|---------|
| Preview | `cd /c/Users/ulric/my-video && npm run dev` (requires `package.json` + `type: module`) |
| Render | `cd /c/Users/ulric/my-video && npm run render -- --output out.mp4` |
| Lint | `cd /c/Users/ulric/my-video && npm run lint` |

With `package.json`:
```json
{
  "name": "my-video",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "npx --yes hyperframes@0.7.63 preview",
    "check": "npx --yes hyperframes@0.7.63 check",
    "render": "npx --yes hyperframes@0.7.63 render"
  }
}
```

---

## Files Created This Session

| File | Purpose |
|------|---------|
| `/c/Users/ulric/Libriwuouo_Promo/hyperframes.config.json` | RTX 5090 NVENC HEVC config, 1080×1920, 30fps |
| `/c/Users/ulric/Libriwuouo_Promo/compositions/libriwuouo_promo.json` | 30s composition: 18 blocks (bg, audio, 12 text, 2 dividers, pulse ring, outro) + GSAP master timeline |
| `/c/Users/ulric/Libriwuouo_Promo/assets/music.mp3` | 30s sine wave placeholder (ffmpeg lavfi) |
| `/c/Users/ulric/Libriwuouo_Promo/assets/bg_dark.png` | 1080×1920 dark background |

---

## Next Steps for Completion

1. **Upgrade Node** to ≥ 22.12.0: `nvm install 22.12.0 && nvm use 22.12.0`
2. **Run render** from project with package.json:
   ```bash
   cd /c/Users/ulric/Libriwuouo_Promo
   cat > package.json << 'EOF'
   {"name":"libriwuouo-promo","private":true,"type":"module","scripts":{"render":"npx --yes hyperframes@0.7.63 render"}}
   EOF
   npm run render -- --composition compositions/libriwuouo_promo.json --output output/libriwuouo_promo.mp4
   ```
3. **Verify output**: `ffprobe output/libriwuouo_promo.mp4`