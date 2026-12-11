# Standalone Composition Rendering (No Project Root)

## Pattern

When you have a **single self-contained composition HTML file** (not a full HyperFrames project with `index.html` + sub-compositions), you can render it directly without the project structure.

**File requirements:**
- Complete `<!DOCTYPE html>` wrapper with `<html>`, `<head>`, `<body>`
- Root element with `data-composition-id`, `data-start`, `data-duration`, `data-width`, `data-height`, `data-fps`
- All assets referenced with **relative paths from the file's directory** (not project root)
- `window.__timelines["comp-id"] = master` registration
- `class="clip"` on all timed elements

## CLI Command

```bash
# From the composition's directory (or any directory - paths are relative to the comp file)
npx hyperframes render --composition ./compositions/carte_fin_logos_partenaires.html \
  --quality high \
  --output carte_fin_logos_partenaires.mp4
```

**Key flags:**
- `--composition` / `-c`: Path to the composition file (relative to CWD)
- No project root `index.html` required
- No `hyperframes lint` needed (works but warns about missing project structure)

## Asset Path Resolution

**Critical:** In a standalone composition, asset paths (`src="assets/..."`, `url(assets/fonts/...)`) are resolved **relative to the composition file's location**, not the current working directory.

Example:
```
HABILLAGE_HYPERFRAMES/
├── compositions/
│   └── carte_fin_logos_partenaires.html  ← references "assets/fonts/..."
├── assets/
│   └── fonts/
│       └── Gotham-Bold.otf
```

Run from `HABILLAGE_HYPERFRAMES/`:
```bash
npx hyperframes render --composition compositions/carte_fin_logos_partenaires.html -o out.mp4
```

The compiler correctly resolves `assets/fonts/Gotham-Bold.otf` from the composition's directory.

## Verified Working (This Session)

- Composition: `compositions/carte_fin_logos_partenaires.html`
- Assets: `assets/fonts/*.otf`, `assets/logos/final/*.png`
- 3 successful renders with asset swaps (US flag removed, IRUSA logo replaced)
- All renders: 11.8s @ 25fps, 1920×1080, H.264 High, ~1.4 MB
- Self-verify PSNR: 44+ dB

## Pitfalls

| Issue | Fix |
|-------|-----|
| `Not a directory` when passing file to `render` | Use `--composition` flag, not positional arg |
| Assets not found (404 in compile log) | Check paths are relative to comp file, not CWD |
| Font not embedding | Ensure `@font-face` `src:url()` paths are correct from comp file |
| Lint fails | Expected - lint requires project root. Skip lint, render directly |

## When to Use

- Quick iteration on a single scene/composition
- Client deliverable that's a single card/end-card/lower-third
- No need for sub-composition mounting or root-level audio mixing
- Assets already organized alongside the composition

## When NOT to Use

- Multiple scenes that need sequencing
- Root-level audio tracks (music bed, voiceover)
- Shared assets across compositions (use project structure instead)
- Complex projects needing `hyperframes check` / `preview` / `beats`

---

*Added 2026-09-17 from CRS BF4318 carte_fin_logos_partenaires session (3 renders, asset swaps, no project root).*