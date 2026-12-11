# CRS × OCADES Caritas Burkina — carte 3D (détail session sept 2026)

Contexte : deux livrables HyperFrames pour CRS Burkina (projet DEWRAL 2023–2025) : long **40 s** (maillage 15 SED) + boucle courte **8 s** (v3 : points → arcs persistants, aucun titre).
Projets : `C:\Users\ulric\HERMES\projects\crs-carte-3d` et `crs-carte-3d-short` · livraisons : `C:\Users\ulric\HERMES_Outputs\CRS_Carte3D_Zones\`.

## Charte (BrandBook 2020 — prime pour la vidéo)

- Logo CRS : bleu `#00468B` / blanc / noir uniquement (flamme + « CRS » + « faith. action. results. »).
- **CRS Blue `#00468B`** (logo + titres), **Bold Blue `#00A2C7`** (obligatoire en vidéo, sur aplats), texte blanc Gotham sur aplats.
- Typo : Gotham (≈ **Montserrat** local) ; Baskerville (≈ **Playfair Display** local) pour les citations italiques (« Faith Knows No Bounds »).
- Panneaux à **coins 45° opposés** (clip-path polygon).
- Couleurs secondaires charte (réutilisées pour grouper les 3 provinces) : **Bold Green `#79A02C`**, **Bold Blue `#00A2C7`**, **Bold Orange `#EF6E0B`**.

## Réseau partenaire OCADES Caritas (confirmation Brand Image, sept 2026)

15 SED (Secrétariats Exécutifs Diocésains) sur les 15 diocèses, répartis en **3 provinces ecclésiastiques** :

| Province | SED | Villes |
|---|---|---|
| Bobo-Dioulasso (6) | 1–6 | Banfora, Bobo-Dioulasso, Dédougou, Diébougou, Gaoua, Nouna |
| Koupéla (5) | 7–11 | Koupéla, Fada N'Gourma, Kaya, Dori, Tenkodogo |
| Ouagadougou (4) | 12–15 | **Ouagadougou (n°12, Secrétariat Général national → ✦)**, Koudougou, Manga, Ouahigouya |

Règle graphique : les **pastilles SED = implantation partenaire** ; les **anneaux radar + callouts = projets documentés**. Distinguer les deux sur la même carte.

## Données projets (DEWRAL)

- 198 197 bénéficiaires directs · 6 zones de projets · 4 régions.
- Mention affichée : **« Données CRS 2023–2025 »** — NE PAS mentionner les partenaires financiers (Concern Worldwide) dans le badge de données.
- Bénéficiaires par ville : Kaya 42 300 · Dédougou 58 200 · Toma 21 400 · Fada N'Gourma 37 800 · Piéla 19 800 · Tibga 18 697.

## Coordonnées villes (Nominatim, BF)

| Ville | Lat | Lng | | Ville | Lat | Lng |
|---|---|---|---|---|---|---|
| Banfora | 10.6427 | -4.7526 | | Kaya | 13.0856 | -1.0839 |
| Bobo-Dioulasso | 11.1766 | -4.2961 | | Koudougou | 12.2515 | -2.3652 |
| Dédougou | 12.4629 | -3.4601 | | Koupéla | 12.1789 | -0.3539 |
| Diébougou | 10.9648 | -3.2674 | | Manga | 11.6674 | -1.0724 |
| Dori | 14.0328 | -0.0348 | | Nouna | 12.7430 | -3.8613 |
| Fada N'Gourma | 12.0608 | 0.3592 | | Ouagadougou | 12.3682 | -1.5271 |
| Gaoua | 10.3303 | -3.1796 | | Ouahigouya | 13.5810 | -2.4177 |
| | | | | Tenkodogo | 11.7828 | -0.3651 |

## Valeurs thème clair validées (TH Three.js)

`bg 0xF7F9FC · topFocus 0x00B6D8 (rend #00A2C7 sous ACES) · sideFocus 0x0E7FA8 · topRegion 0xDCE4F0 · sideRegion 0xAFC2D8 · contourFocus 0x00468B · contourRegion 0x9FB2C6 · gridA 0x9FB2C6 · ground 0xE8EEF6 · bloom [0.10,0.20,0.96] · exposure 0.88 · lights [2.8,2.5,0.8] · fog Fog(bg, 240, 560)`. Matériaux régions = **MeshBasicMaterial** (pas Standard+emissive).

## Itérations / retours utilisateur (chronologie)

1. **v1** (zones CRS fond clair, 45 s) → corrections : pas de carton d'intro, extruder d'abord les zones de focus, caméra qui plonge PENDANT l'extrusion, crédits réduits à « Données CRS 2023–2025 ».
2. **v2** (maillage 15 SED, provinces colorées, arcs siège→SED, callouts projets, 40 s) → approuvée.
3. **boucle courte 8 s** → corrections : supprimer le titre d'outro COMPLÈTEMENT ; points d'abord (15 posés avant le premier arc) ; points + arcs PERSISTENT jusqu'au fade-out. → v3 finalisée.

## Rebranchement rapide (nouveau client / dataset)

Cloner le projet fork (`crs-carte-3d`), remplacer `assets/crs-data.json` + `regions.geojson`, ajuster `REGIONS_FOCUS` / `CALLS` / `LIASONS` / `PROV_COLORS`, retuner `TH` (theme clair) — le moteur (extrusion, overlay projection, arcs, timeline) ne change pas.
