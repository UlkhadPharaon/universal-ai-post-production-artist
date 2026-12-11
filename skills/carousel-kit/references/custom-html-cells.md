# Cellules HTML sur mesure → PNG (Playwright) — recette

Pour un carrousel statique hors des 6 feuilles du kit : direction des boards de charte, collage éditorial,
ou tout look que les templates ne couvrent pas. Le kit (`carousel_run.py`) reste la voie par défaut ; ce fichier
couvre la voie custom, validée sur un rendu 5 cellules 1080 × 1350.

## Portée
- Statique, pas de vidéo : social Instagram/TikTok photo mode. Pour de l'animé → HyperFrames/Remotion.
- Un seul HTML, N `<section class="cell">` de 1080 × 1350 empilés ; chaque cellule autonome en CSS
  (`.c1 … .cN`) pour éviter les fuites de styles d'une cellule à l'autre.

## Script de rendu (Playwright, Python 3.14, venv Hermes)

```python
from playwright.sync_api import sync_playwright
import pathlib, sys

HERE = pathlib.Path(__file__).parent
OUT = HERE / "cells"; OUT.mkdir(exist_ok=True)
html = (HERE / "cells.html").resolve().as_uri()

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 800}, device_scale_factor=1)
    page.goto(html)
    # 1. polices : attendre le chargement RÉEL, pas un timeout
    page.wait_for_function("document.fonts.status === 'loaded'")
    # 2. images : attendre chaque image non complète
    page.evaluate("Promise.all(Array.from(document.images).filter(i=>!i.complete)"
                  ".map(i=>new Promise(r=>{i.onload=r;i.onerror=r;})))")
    page.wait_for_timeout(1200)
    # 3. un screenshot par élément
    for i, el in enumerate(page.query_selector_all(".cell"), start=1):
        el.screenshot(path=str(OUT / f"{i:02d}.png"))
    browser.close()
```

### Pièges vérifiés sur ce rendu
- **Charger les polices avant de photographier.** `document.fonts.ready` ne suffit pas : exiger
  `status === 'loaded'`, sinon Chrome rend une fallback silencieuse si la police est encore en fetch.
- **API sync :** `query_selector_all` rend une **liste** — `len(cells)`, pas `cells.count()` (un `.count()`
  sur liste lève `TypeError` et le script meurt avant tout screenshot).
- `element.screenshot(path=...)` ne capture que l'élément : pas besoin de scroller ni de recadrer.
- Vérifier après rendu : PIL `Image.open(...).size == (1080, 1350)` sur chaque fichier. Un décalage d'un
  pixel casse le ratio Instagram.
- Fond sombre + photo : overlay dégradé sur la photo pour garantir le contraste du texte ; tester au rendu,
 pas en théorie.

## Boucle QC (obligatoire, itérative)
1. `vision_analyze` sur chaque cellule : collisions texte/élément flottant (polaroid sous un paragraphe —
   le défaut le plus courant), queues de mots coupées, mot de fond qui heurte le titre, pagination lisible.
2. Corriger, **re-rendre**, re-QC la cellule touchée — ne jamais livrer un correctif non re-vérifié.
3. Planche-contact de revue : PIL, cellules réduites à 540 px de large + gouttière 24 px sur fond sombre,
   un seul PNG nommé `planche_contact_01-05.png`.

## Photo réelle depuis Wikimedia Commons

L'URL d'un fichier Commons **ne se devine pas** depuis son nom (les chemins contiennent un hash de dossier).
Passer par l'API :

```bash
curl -sL "https://commons.wikimedia.org/w/api.php?action=query\
&titles=File:NOM_DU_FICHIER.jpg\
&prop=imageinfo&iiprop=url|extmetadata&format=json"
```

Lire `imageinfo[0].url` (retirer les paramètres `utm_*`) et télécharger ce lien. Relever
`extmetadata` → `Artist` + `LicenseShortName` : obligatoires pour le crédit (ex. CC BY-SA 2.0).
Si `extmetadata` montre `AttributionRequired: true`, imprimer le crédit sur l'asset **et** dans la légende.

## Grille type d'une cellule (mode éditorial cinématographique)

- Pagination `XX / YY` en haut à gauche *(les boards SVO la placent en haut, pas en bas — respecter)*.
- Hiérarchie : kicker (Source Sans 3, lettres espacées, capitales) → titre Bodoni Moda massif avec un mot
  accent en script or → sous-titre/corps → filet or → bande de rayures « Faso » (dégradé répété
  terracotta/noir/ivoire/or/terre/olive) → logo réservé à la cellule finale.
- Fond grain : `feTurbulence` SVG en `data:` URI, opacité ~0.10, `mix-blend-mode: overlay`.
- Bord déchiré : `clip-path` polygonal sur les panneaux papier.

## Sortie attendue

```
<projet>/cells/01.png … 05.png        (1080 × 1350, RGB)
<projet>/planche_contact_01-05.png    (revue)
<projet>/LEGENDE.txt                  (caption FR + hashtags + crédits + sources des faits)
<projet>/cells.html, assets/          (sources éditables — garder)
```