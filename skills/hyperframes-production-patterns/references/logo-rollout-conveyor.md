# Partner Logo Rollout — Animated End-Card Recipe (CRS BF4318 session, 2026-08-26)

Concrete, working recipe for a 7-logo credits animation in HyperFrames, rendered to ProRes 4444 with alpha.

## Deliverables produced
- `MOVS/carte_fin_logos_partenaires_v4.mov` — **FINAL** client-approved: ProRes 4444 (yuva444p12le), 1920×1080, 25 fps, 11.8 s (~137 MB, alpha).
- `MOVS/carte_fin_logos_partenaires_v4_preview.mp4` — H.264 preview for WhatsApp/client.
- Predecessor MOVs (v1 static fades, v2 conveyor with "Merci", v3 with extra copy) kept for comparison; version-bump the output name instead of fighting a locked file (see §16).
- `compositions/carte_fin_logos_partenaires.html` — editable source
- `assets/logos/final/` — 7 normalized logos (RGBA, contain on transparent canvas)

## Composition timing (client order, exactly)
| # | Logo | Arrival |
|---|------|---------|
| 1 | Armoiries du Burkina Faso | 1.10 s |
| 2 | CRS (Catholic Relief Services) | 1.70 s |
| 3 | SRF (Sahel Regional Fund) | 2.30 s |
| 4 | LuxDev | 2.90 s |
| 5 | US State Department → US flag 🇺🇸 | 3.50 s |
| 6 | OCADES / Caritas Burkina | 4.10 s |
| 7 | Islamic Relief USA (IRUSA) | 4.70 s |

Header (FINAL, V4, 2026-08-26): headline **"CRS BURKINA FASO"** + accent line + **"Avec ses partenaires de mise en œuvre, aux côtés des communautés"**. Everything else was cut by the client — the "Remerciements" pill, "Merci", "Avec le soutien de nos partenaires", and footer "Projet CRS BF4318 — Burkina Faso" were all removed ("ça fait too much"). **Client preference for end cards: LESS text — brand line + ONE tagline, nothing else.** Removing the footer/sub-line means rebalancing vertical rhythm: raise the logo rail (`#logos top:478` → `430`), re-anchor the hold pulse (5.30/5.77), keep exit ~11.2–11.4 s. All type in brand blue #003087, accent #00B388 (fresh palette — see charte memory). Motion: conveyor (section 15 of SKILL.md).

## Asset sourcing (find on disk first, else fetch)
1. **Machine d'abord**: search `*logo*`, `[Aa]rmoir*`, org names on project drives. CRS had `RUSH ARCHIVES CRS 29 07 2026/logos/` + `document/Logos divers/`.
2. **Wikimedia Commons API** (never guess URLs): `File:` prefix is REQUIRED — without it the API returns pages with `"missing": ""`. Get a raster thumb at width W:
   `https://commons.wikimedia.org/w/api.php?action=query&format=json&prop=imageinfo&iiprop=url&iiurlwidth=1920&titles=File:Flag%20of%20the%20United%20States.svg`
   Take `imageinfo[0].thumburl`, strip `?utm_source=…` trackers before downloading. Worked for: US flag, Burkina Faso coat of arms (both public-domain SVGs → PNG).
3. **Official site logo discovery** (when a logo isn't on Commons): fetch the org homepage HTML, regex for uploads:
   `re.findall(r'src="(/wp-content/uploads/[^"]+\.(?:png|svg|jpg|jpeg))"', html)` plus a `logo|Logo` URL filter. IRUSA example yielded the official stacked PNG + SVG. The first `re.findall(r'logo[^"]*\.(png|svg|jpg)')` hit can be a hero image, NOT the logo — check each candidate with vision_analyze before committing.
4. **SVG → PNG**: headless Chrome screenshots an HTML wrapper: `<img src="x.svg">` centered on 1200×1200 white, `chrome --headless=new --screenshot=out.png --window-size=1200,1200 file:///…`.
5. **Normalize**: PIL convert RGBA; `contain`-fit onto a transparent canvas of fixed slot size; save to `assets/logos/final/`. Build a contact sheet (numbered cells) and QC it with vision before animating.

## Gotchas hit this session
- **Blocked `web_extract` with keyless Firecrawl (403)**: fell back to plain `urllib` + regex on the homepage — fine for asset discovery.
- **`wp-content` "logo" candidate can be a hero photo**: ALWAYS vision-check the downloaded file; the good one is the stacked PNG / official SVG (blue block + white ISLAMIC RELIEF USA).
- **Rendering into an open/locked filename → EPERM**: -bump output name (`_v2.mov`), verify with ffprobe, swap when the user closes the player.
- **Track discipline**: one unique `data-track-index` per slot (6–12); header rows 2–5; footer 13. Root cid `data-start="0" data-duration="11.8"`.
- Header children got their own `.hrbase` containers (top offsets 150/236/382/416) because animating parents to `opacity:0` hides children even when the child tweens target opacity 1 — animate the LEAF elements, not the wrapper.
- **Removing a text block = 4 edits in one pass**: CSS rule, HTML element, GSAP `set` line, AND the GSAP `to` + exit-group selector — plus vertical rebalancing (raise `#logos`, re-anchor pulse). A stale tween referencing a deleted element silently no-ops, so the QC (vision_analyze on a draft frame) must confirm BOTH absence of the removed strings AND presence of the kept ones.

## 2026-09-23 Fix — Sequential logo appearance (no overlap, proper text-to-logo gap)

**Problem reported by user (Ulkhad):** original conveyor pattern had two defects:
1. **Logos overlapped at start** — all 6 logos began at 0.60s with only 0.04s stagger (1 frame @ 25fps), making them appear simultaneously.
2. **Text-to-logo gap was negative** — text animation ended at ~1.19s, but logos started at 0.85s (logos entered *before* text finished).

**Fix applied to `compositions/carte_fin_logos_partenaires.html`:**

```diff
- const TRAVEL_START = 0.85;   // début du glissement global
- const TRAVEL_END   = 2.90;   // fin du glissement global
- const TRAVELLING   = TRAVEL_END - TRAVEL_START;
+ const LOGOS_START  = 1.20;   // démarrage APRÈS la fin du texte (~1.19s)
+ const STAGGER_GAP  = 0.25;   // écart entre le DÉBUT de chaque logo (250ms = 6 frames @ 25fps)
+ const SLIDE_DUR    = 0.70;   // durée du slide par logo
+ const FADE_DUR     = 0.50;   // durée du fade-in par logo

- gsap.set(logoEls, { y: 0, opacity: 0, scale: 0.72 });
+ gsap.set(logoEls, { x: START_X, y: 0, opacity: 0, scale: 0.85 });

logoEls.forEach(function (el, i) {
-   const startX = startXOf(i);        // staggered start positions
-   const endX   = slotLeft(i);
-   gsap.set(el, { x: startX });
+   const endX = slotLeft(i);
+   const logoStart = LOGOS_START + i * STAGGER_GAP;

-   tl.to(el, { x: endX, duration: TRAVELLING, ease: "power1.inOut" }, TRAVEL_START);
-   tl.to(el, { opacity: 1, scale: 1, duration: 0.65, ease: "power1.out" }, TRAVEL_START + 0.04 * i);
+   tl.to(el, { x: endX, duration: SLIDE_DUR, ease: "power2.out" }, logoStart);
+   tl.to(el, { opacity: 1, scale: 1, duration: FADE_DUR, ease: "power1.out" }, logoStart + 0.10);
});
```

**Resulting timeline:**
| Logo | Start | Action |
|------|-------|--------|
| Armoiries | 1.20s | Slide + fade |
| CRS | 1.45s | Slide + fade |
| SRF | 1.70s | Slide + fade |
| LuxDev | 1.95s | Slide + fade |
| OCADES | 2.20s | Slide + fade |
| IRUSA | 2.45s | Slide + fade |

All logos settled by ~3.15s. Pulse at 5.30s / 5.77s and exit at 11.20s unchanged.

**Pattern distinction:** Use **conveyor** (§15) when logos should feel like a continuous train sliding together. Use **sequential** (this fix) when each logo must be clearly perceived as an individual arrival — client preference for end-cards is usually sequential.

## Re-render commands (project-relative, Windows bash)
```bash
export PATH="$PATH:/c/Users/ulric/AppData/Roaming/npm"   # global CLI 0.7.94 lives here
# draft QC
hyperframes render . -c compositions/carte_fin_logos_partenaires.html -o _work/draft.mp4 -q draft --strict --no-page-side-compositing --workers 2
# final broadcast (alpha)
hyperframes render . -c compositions/carte_fin_logos_partenaires.html -o MOVS/out_v2.mov --format mov --quality high --strict --no-page-side-compositing --workers 4
ffprobe -v error -show_entries stream=codec_name,pix_fmt,width,height,avg_frame_rate -show_entries format=duration -of default=noprint_wrappers=1 out_v2.mov
```
`--no-page-side-compositing` kept alpha renders deterministic/stable.