# Activating a downloaded font, and clearing it for use

## License gate — check BEFORE the font reaches a deliverable

Read the license at download time and record it next to the file; do not reconstruct it later from the website.

| signal | meaning | cleared for client work? |
|---|---|---|
| `license_type` = `itf_ffl`, OFL, Apache, MIT | commercial reuse permitted | yes |
| fontesk page says "Free for personal use" | personal only | **no** — not for Studio Voix d'Or / CRS / any paid delivery |
| no license field at all (`inspect` → `license: null`) | unknown | no, until confirmed on the source page |
| file is a demo (`usable: false`, low glyph count) | trial cut | no — a poster set in a demo face is a re-render waiting to happen |

`find_font.py inspect` surfaces `license` and `usable`; treat `usable: false` as a hard stop, not a warning.

## Activation per tool

**System-wide (Resolve, Premiere, After Effects, Photoshop, Word)** — these read only installed fonts, never a project folder. Per-user install, no admin:

```bash
# 1. copy
mkdir -p "$LOCALAPPDATA/Microsoft/Windows/Fonts"
cp ./fonts/MyFont-Variable.ttf "$LOCALAPPDATA/Microsoft/Windows/Fonts/"
# 2. register (name must be the family name as the app expects it)
reg add "HKCU\Software\Microsoft\Windows NT\CurrentVersion\Fonts" /v "MyFont (TrueType)" /t REG_SZ /d "MyFont-Variable.ttf" /f
```

Then **restart the host app** — Resolve and AE cache the font list at launch and will not see a font added while running.

**HyperFrames / Chrome** — no install needed. Copy the file into the composition's assets and declare it:

```css
@font-face { font-family: 'MyFont'; src: url('assets/MyFont-Variable.ttf') format('truetype'); font-weight: 200 700; }
```

For variable fonts declare the weight range (`200 700`), otherwise Chrome clamps to the default instance and every weight renders identical. A `file://` page must be opened with local file access allowed, or served over `http://localhost`.

**ffmpeg drawtext** — point at the file directly, no install: `fontfile=C\:/path/MyFont-Variable.ttf`.

## Verify activation with pixels, not with the name table

A correct name table proves the file is a font; it does not prove the renderer used it. Render one specimen and look at it:

- HyperFrames: render a single frame with the text, capture PNG, inspect it. Confirm `document.fonts.ready` reports `loaded` **and** that the glyphs are visibly the intended face — a lazy Chrome reports `loaded` for a face no visible text has claimed yet.
- Resolve/AE: export a still and check the type is the intended face, not a fallback.

If the specimen shows a fallback face, the cause is almost always one of: wrong family name in the `reg` key, app not restarted, or a `font-weight` outside the declared variable range.
