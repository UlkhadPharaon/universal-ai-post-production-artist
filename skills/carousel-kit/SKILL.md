---
name: carousel-kit
description: Make finished Instagram carousels (1080×1350, 4:5) for Studio Voix d'Or or client accounts — static, free/local path. Asks a few questions, then either lays the user's own photos into editorial layouts, or builds the carousel in one of 6 bundled style sheets (Midnight, Archival, Celestial, Chalk, Sun-Faded, Sky-Blue). Text is always code-rendered, facts verified, logos real. Free ($0, rendered locally) or paid AI (only with explicit approval). Use when the user says "carousel", "static carousel", "Instagram carousel", or wants slide PNGs for a post.
---

# Carousel Kit (Studio Voix d'Or install)

Kit lives at **`F:\Jordan Targeted work\premium carrouselle\Carousel Kit`** (call it `$KIT`).
Run all commands from `$KIT`. Use `python` (3.14, has Pillow/requests/dotenv/playwright + Chromium — doctor says READY). On this Windows machine `python3` is the Store stub — do NOT use it.

Upstream docs: `$KIT/.claude/skills/carousel/SKILL.md` (full reference) and `$KIT/carousel/knowledge/*.md` (per-style rules). Read those for detail; this file is the Hermes operating manual.

## 0 · Sanity check (once per machine)
`python carousel/scripts/doctor.py` → must print READY. (Already fixed once: playwright + chromium installed into the Hermes venv.)

## 1 · Questions to ask (one round, then wait)
1. Handle + optional tagline/footer line
2. Niche / business + who it's for
3. Topic (or propose 3 from the niche)
4. Own photos? → own-photos mode (§3 of upstream) — **on Windows `cutout.py` (Apple Vision) does NOT run; use rembg instead** (`python -c "from rembg import remove..."`, model isnet-general-use, user's preferred) or ask for pre-cut PNGs.
5. Facts: research or user-provided?
6. Slides: 5–7 (default 6)
7. Logo if a company/product is named (their own logo file, or `fetch_logo.py` for third parties)

Save answers to `$KIT/carousel/profile.json` so the next run is faster.

## 2 · Style-sheet mode (no own photos) — the default for SVO social
1. `python carousel/scripts/gallery.py` opens STYLES.html; recommend 1–2 styles for the niche. The SVO default is `svo` ("Noir d'Or"): `template-svo.html` + theme `svo`, added in the 5b build session — gold Fraunces caps on warm near-black with a Pinyon-script hero word.
2. Free path (default, $0): imagery from `free_images` in styles.json / Wikimedia via `fetch_photos.py` (always credited), or the local painter (Midnight = `carousel_localbg.py`, ~1 s/slide, seeded).
3. Paid path (only on explicit "go"): kie.ai `KIE_API_KEY` in `$KIT/.env` — never spend before approval.
4. Plan → show full slide-by-slide plan → wait for approval → `carousel_run.py init "<topic>"` → write `plan.json` → `build`/`render`/`export`.

## 2b · Custom HTML cells mode — quand la direction demandée n'est pas une des 6 feuilles

Déclencheur : le brief cite une direction des boards de la charte (panoramique / éditorial cinématographique /
scrapbook), un collage papier-déchiré-archives, ou tout look que `template-<style>.html` ne couvre pas.

1. **Lire les boards d'abord.** `vision_analyze` sur les PNG de `VOIX D'OR Style Guide\` pour extraire les hex,
   rôles typo, placement de la pagination et la structure de cellules **avant d'écrire une ligne** — specs déjà
   consignées dans `svo-visual-identity` → `references/charte-et-references.md` § « Système carrousel social ».
2. **Choisir l'artiste / le sujet et vérifier les faits.** `web_search` puis sources primaires ; consigner chaque
   affirmation dans le fichier de légende livré. Aucune date, aucun prix, aucun chiffre inventé.
3. **Photo réelle.** Wikimedia Commons via l'API (voir `references/custom-html-cells.md`), téléchargée en local,
   créditée (auteur + licence) sur la cellule et dans la légende.
4. **Un seul fichier HTML** contenant N `<section class="cell">` de exactement 1080 × 1350, sections empilées
   verticalement pour l'inspection ; assets en chemins relatifs locaux. Texte = code, toujours.
5. **Rendre** avec Playwright, un screenshot par élément (recette dans `references/custom-html-cells.md`).
6. **QC visuel** : `vision_analyze` sur **chaque** cellule avant de montrer — chercher texte sous un élément
   flottant, queues de mot coupées, mot de fond qui heurte le titre, pagination illisible. Corriger, re-rendre,
   re-QC. Planche-contact PIL (5 vignettes + gouttières) pour la revue Ulkhad.
7. **Livrer** `cells/01..0N.png` + planche-contact + légende (caption FR + hashtags + crédits + sources).

Même en mode custom, les règles du kit restent : une seule feuille par carrousel, texte code, logos réels,
faits sourcés, aucune dépense payante sans accord.

## 3 · Rules (unchanged from upstream)
- Text is code, never AI-drawn. Verify every number from a primary source. Real logos only. ONE style sheet per carousel. 5–7 slides, one idea per slide, middle of every slide carries a visual.
- Look at every exported slide before showing it (overlaps, clipped text, faces covered, busy areas). Fix and re-render.
- Deliver: `$KIT/carousel/output/<slug>/01..N.png` + caption + hashtags.

## 4 · SVO specifics (Studio Voix d'Or)
- Brand: gold `#FFD700`/`#D4AF37` primary, black/white secondary, ambre/bronze accents; Faso Dan Fani-inspired geometry allowed as filigree; Afrofuturist, cinematic, premium. Logo: `E:\En rapport avec VO\voix d'or social media content by Jordan\logo studio voix d'or.png` (+ `logo_studio_voix_d_or-removebg-preview.png` cutout).
- Voice: ambitious, cinematic, French-first, Burkinabè/pan-African pride; "Réveiller le cinéma d'Afrique" territory. Content pillars from `Studio_Voix_dOr_Brand_Media_Strategy.html` (sound craft, creative team, process, outcomes).
- Reference style images: `E:\En rapport avec VO\voix d'or social media content by Jordan\references\` (16 african-design refs + luxury typography + scrapbook + poster) — bold type, warm earth + gold, geometric African motifs, editorial photography.
- Handle not yet confirmed by Ulkhad — ask before printing one on artwork, or use "STUDIO VOIX D'OR" wordmark only.
- Stock/photos: prefer `stock-media-library` skill (Pixabay/Unsplash/Coverr/Mixkit) or `fetch_photos.py` (Wikimedia, credited). Never hot-link; download locally.
- QC: open every PNG; check 1080×1350, text legibility at phone size, no invented facts (FESPACO dates, etc. must be verified).

## 5 · Windows / Hermes adaptations (vs upstream)
- `python3` → `python` (Hermes venv). `cutout.py` → rembg (isnet-general-use) for cutouts.
- Gallery/preview open via default browser; fine headless — just report the file path instead.
- Output paths contain spaces — always quote them.
- The kit's `.claude/` folder is inert here; this skill file replaces it.

## 5b · Pitfalls from the SVO builds (all verified on renders)
- `hero_word` only renders when it appears as a whole word INSIDE the headline (the gold re-write is
  matched with a word-boundary regex) — a hero word with trailing punctuation or absent from the
  headline silently never shows. Check every slide after render, not just the plan.
- The topline is `topic_tag || brand_label` on the left, `handle` on the right; an empty `handle` hides
  the divider but both spans still render — set both to control the line, and never print the same
  string twice (set handle to a city/secondary word instead).
- Photo backgrounds need a per-slide scrim raise (`"scrim":0.78, "scrim_mid":0.5, "scrim_bottom":0.6`)
  or headline/subtitle contrast fails on busy areas; on a very busy reference photo, switch the hook to
  the field layout instead of fighting the scrim.
- `logo_box` must be checked on the actual render — the top-centre spot collides with the kicker/headline
  block; a small mark bottom-right (beside the CTA row) is the safe default. Topline wordmark + Faso
  strips already carry the brand on body slides.
- Creating a new style: clone the closest `template-<closest>.html`, drop `themes/<id>.json` in
  `scripts/themes/` (auto-loaded — no code edit), write `knowledge/style-<id>.md`, add the entry to
  `styles.json` (id/name/template/theme/sheet/example/spec/look/best_for/free_images/paid_style). The
  style-sheet JPG can be composed locally with PIL from brand assets (logo + swatches + specimen) — no
  AI image needed. Renders fetch Google Fonts at render time, so the network must be up.
- `stats` items take `value`/`label`/`delta`: keep deltas short (long third columns crowd the panel)
  and avoid two adjacent identical values — they read as a layout error.
- `carousel_run.py export` renames only the run's slides; QC from `runs/<run>/slides/` (full plan),
  deliver from `carousel/output/<slug>/`.

## 6 · Related skills
`motion-carousels` (animated sibling — types A/B/C/D), `stock-media-library` (free photos/video), `svo-visual-identity` (SVO brand rules), `delivery-qc` (QC before delivery).
