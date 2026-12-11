# CRS BF4318 Project Reference

Project-specific configuration for the CRS Burkina Faso BF4318 video habillage.

---

## Project Structure

```
HABILLAGE_HYPERFRAMES/
├── compositions/
│   ├── carte_fin_logos_partenaires.html    # End card with partner logos
│   ├── carte_fin_01_personnes.html         # Chapter card: People
│   ├── carte_fin_02_impact.html            # Chapter card: Impact
│   └── chapitre_01..05_*.html              # Chapter cards
├── assets/
│   ├── fonts/                              # Gotham family (client kit)
│   ├── logos/final/                        # All partner logos (PNG, RGBA)
│   │   ├── armoiries.png
│   │   ├── crs.png
│   │   ├── srf.png
│   │   ├── luxdev.png
│   │   ├── us_flag.png
│   │   ├── ocades.png
│   │   ├── irusa.png
│   │   └── irusa_new.png                   # New IRUSA logo (replacement)
│   └── transitions/
│       └── Path Left to Right.mov          # Official transition (QTRLE ARGB)
├── MOVS/                                   # Rendered outputs
└── index.html                              # Project root (copied from active composition)
```

---

## Brand Specifications

| Property | Value |
|----------|-------|
| **Bold Blue** | `#00A2C7` (mandatory for video) |
| **Teal** | `#2EA4AC` (official transition color) |
| **Navy** | `#003087` (CRS Livre v3 2015) |
| **Font** | Gotham (Bold/Medium/Book from client kit) |
| **Transition** | Official asset: `Path Left to Right.mov` (QTRLE ARGB, 23.976fps, 5.005s) |
| **Transition wipe** | Left→Right, center at 2.88s, wipe 2.50-3.25s |

---

## Compositions

### `carte_fin_logos_partenaires.html`
- **Purpose**: End card with partner logos conveyor
- **Duration**: 11.8s @ 25fps
- **Resolution**: 1920×1080
- **Logos (7 slots)**: Armoiries, CRS, SRF, LuxDev, US Flag, OCADES, IRUSA
- **Animation**: Conveyor motion — logos enter from right, slide into centered row, staggered fade-in, gentle pulse at 5.3-5.77s
- **Track layout**: Track 0=rule bar, 1=card bg, 2=headline, 3=partner text, 4=accent line, 6-12=logo slots

### Chapter Cards (`chapitre_01..05_*.html`)
- Santé & Nutrition
- Abris (Tibga)
- Moyens d'Existence
- WASH
- Localisation

---

## Render Pipeline

```bash
# 1. Copy active composition to project root
cp compositions/carte_fin_logos_partenaires.html index.html

# 2. Lint
npx hyperframes lint .

# 3. Check (full gate)
npx hyperframes check --snapshots

# 4. Preview for review
npx hyperframes preview --background

# 5. Render (only after approval)
npx hyperframes render . --output MOVS/carte_fin_logos_partenaires_v{N}.mov --quality high
```

---

## Known Issues & Fixes

### IRUSA Logo Replacement (Sept 2026)
- **Old**: `assets/logos/final/irusa.png` (520×260 RGBA PNG)
- **New**: `assets/logos/final/irusa_new.png` (517×229 RGB PNG) — from `document/Logos divers/New logo IRUSA.jpg`
- **Issue**: JPEG→PNG conversion + decode race → `media_load_failed` warning
- **Fix**: Inline as base64 data URI + explicit decode Promise before GSAP timeline

### US Flag Removal (Sept 2026)
- **Client feedback**: Remove US flag from partner logos
- **Fix**: Delete `#slot-usflag` div from composition HTML

### Official Transition Asset
- **Path**: `assets/transitions/Path Left to Right.mov`
- **Spec**: QTRLE ARGB, 23.976fps, 5.005s, teal `#006982` semi-transparent
- **Usage**: Overlay centered on cuts (replaces custom transitions)

---

## Quality Gates

```bash
# Full validation before delivery
npx hyperframes check --snapshots
npx hyperframes render . --output MOVS/carte_fin_logos_partenaires_v{N}.mov --quality high
ffprobe -v error -show_format -show_streams MOVS/carte_fin_logos_partenaires_v{N}.mov
```

---

*Last updated: Sept 17, 2026 — Session with Ulkhad Pharaon (Studio Voix d'Or)*