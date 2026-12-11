---
name: delivery-qc
description: "QC objectif d'un master vidéo avant livraison : loudness EBU R128, VMAF, niveaux, matrices couleur, frames mortes."
version: 1.0.0
author: Jordan (profil jordan)
license: MIT
metadata:
  hermes:
    tags: [qc, livraison, ffmpeg, vmaf, loudness, couleur, mastering]
    related_skills: [hyperframes-core, av-production-spec, davinci-resolve-mcp, openfilm]
    category: creative
---

# Delivery QC — contrôle objectif d'un master avant livraison

## When to Use

Avant **chaque** livraison client (CRS, Cellab, Yennenga, Cinematic Launch) et après chaque
rendu final HyperFrames/Remotion/Resolve. Un master ne se livre pas sur une impression (« ça
rend bien ») : il se livre sur des nombres.

- Livrable web (YouTube / Telegram / client) → vérifier loudness, true peak, matrice couleur.
- Livrable transcode (master 1080p → 720p web) → vérifier VMAF vs master.
- Audit de fichiers déjà livrés (retrouver pourquoi un client dit « les couleurs sont
  différentes »).

## Commande unique

```bash
python scripts/qc_delivery.py <fichier.mp4> --ref <master.mp4> \
  --vmaf-model scripts/vmaf_v1.0.16_3d0h.json --vmaf-min 80 --target-lufs -14
```

Sans `--ref`/`--vmaf-model` : QC conteneur + loudness + niveaux + détection frame morte.
Sortie : un gate par ligne, verdict final, rapport JSON à côté (`--json-out` pour le déplacer).

## Ce que chaque gate mesure (et pourquoi il compte)

| Gate | Seuil | Pourquoi |
|---|---|---|
| matrice HD = bt709 | color_space bt709 | `bt470bg` = matrice BT.601 **SD**. Sur du HD non retaggé, chaque lecteur choisit sa matrice → couches de teinte différentes d'une plateforme à l'autre. Mesuré : 46,9 dB PSNR entre les deux décodages d'une même frame. |
| range limited (tv) | color_range tv | `pc` (full-range) se lit mal hors navigateur ; à confirmer plateforme par plateforme. |
| loudness cible | ±1 LU | YouTube/Spotify −14 LUFS, Apple Podcasts −16, EBU R128 −23, ATSC A/85 −24. Mauvais seuil = son trop faible/fort vs le reste du flux. |
| true peak ≤ −1,0 dBTP | −1,0 | Les codecs lossy (AAC/Opus) créent des sommets inter-échantillons ; −1 dBTP évite la distorsion après ré-encodage plateforme. |
| noirs et gels involontaires | 0 événement non justifié | `blackdetect` et `freezedetect` signalent des candidats. Examiner les images avant, pendant et après ; documenter une pause de lecture ou une occultation voulue sans l’assimiler à une panne ni masquer une transition défectueuse. |
| VMAF ≥ 80 | 80 (modèle v1 1080p 3H) | 80+ = bonne qualité perçue ; <70 = artefact visible. Mesurer le transcode contre le master, jamais contre lui-même. |

## Pièges résolus (coûtent chacun un cycle si on les ignore)

1. **ffmpeg coupe les valeurs d'option sur `:`.** `libvmaf=model=path=C:/x.json` échoue
   (« No option name near '/Users/...' ») parce que le `C:` termine la valeur.
   → Toujours passer le modèle en **chemin relatif** (`cwd` = dossier du modèle) et le
   fichier de log en nom relatif lui aussi.
2. **Résolutions différentes → « Error reinitializing filters! ».** libvmaf exige deux
   entrées de même taille. → ramener les deux entrées à la résolution d'affichage du master
   (`scale=WxH:flags=lanczos` des deux côtés) avant `[d][r]libvmaf`.
3. **`metadata=print … file=-` écrit sur STDOUT**, pas sur stderr. Parser `stdout` (ou les deux).
4. **Modèle VMAF v0.6.1 = valeur par défaut du filtre**, modèle v1 = fichier JSON à télécharger
   depuis `Netflix/vmaf` (`model/vmaf_v1.0.16/vmaf_v1.0.16_3d0h.json`). v1 mesure la bande et la
   couleur (CAMBI) — ne pas mélanger un score v1 avec un score v0 dans un tableau comparatif.
5. **Une matrice mal taguée n'est PAS un problème de métadonnées.** Le choix de matrice change
   les pixels (46,9 dB PSNR mesuré). Correctif = re-encodé avec conversion bt709
   (`-vf scale=out_color_matrix=bt709` + `-colorspace bt709`), **pas** un relabeling post-rendu.
6. **Un master plein range ne se « retague » pas en tv** : le contenu atteint réellement 255
   (vérifié par signalstats YMAX=255). Retaguer en tv sans conversion aplatit l'image.
7. Loudnorm mesure à la vitesse ~10× temps réel ; VMAF complet 112 s/1080p = **46 s** sur
   i5-11400H avec `n_threads=6` (2,4× temps réel). Budget réaliste pour un cron.
8. **Parser la loudness dans le bloc `Summary:` d’ebur128, pas à la première ligne
   correspondante.** Le même stderr porte des lignes de seuil et de LRA ; une regex sur la
   première occurrence de `I:` peut renvoyer un seuil (ex. −70) à la place de la valeur
   intégrée (ex. −19,0). Découper sur `Summary:`, puis extraire — mesuré sur un même WAV
   où les deux lectures diffèrent de 50 LU selon la ligne capturée.

## Vérifications complémentaires

- **Contrôler les raccords et titres sur le MP4 livré.** Lire le montage complet à vitesse normale, puis les entrées, sorties et raccords au ralenti. Extraire des groupes d’images consécutives et vérifier aussi le cadre entier : la limite d’un recadrage de contrôle n’est pas celle du film. La lecture technique et les planches ne remplacent pas le jugement sur la fluidité en mouvement.
- **Compacter les sélections FFmpeg.** Grouper les indices consécutifs en `between(n\,a\,b)` plutôt qu’en longues additions `eq(...)`; les expressions profondes peuvent échouer côté parseur même si le master est sain. Pour une suite PNG, mapper `0:v:0`, utiliser `-fps_mode passthrough` et compter les fichiers avant de les légender. Si seule l’extraction échoue, corriger et relancer le QC sans réencoder le master.
- **Prouver qu’une piste n’a pas été réencodée.** Pour une révision son seule, remuxer vers un nouveau MP4 avec `ffmpeg -i IMAGE.mp4 -i MIX.m4a -map 0:v:0 -map 1:a:0 -c copy -movflags +faststart REVISION.mp4`. Comparer `ffmpeg -v error -i FICHIER -map 0:v:0 -c copy -f hash -hash sha256 -` avant et après pour la vidéo ; utiliser `0:a:0` pour comparer la piste AAC livrée à son prémix encodé ou à la piste audio censée être conservée. Vérifier séparément les départs A/V, la durée, le nombre d’images, les niveaux et le décodage complet. Un hash identique ne démontre pas la synchronisation.

- **Vérifier les quatre champs couleur sur le MP4 final** avec `ffprobe -show_streams` : `color_range`, `color_space`, `color_primaries`, `color_transfer`. Une matrice correcte ne prouve pas que les primaires et le transfert sont présents. Si les pixels sont déjà vérifiés Rec.709 SDR en plage vidéo et que seuls les tags manquent, remuxer le H.264 sans réencodage dans un fichier temporaire avec `-map 0 -c copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart+write_colr`. Recontrôler les quatre champs, le nombre d’images et les départs A/V avant de remplacer l’export. Si le signal lui-même n’est pas conforme, convertir les pixels plutôt que les réétiqueter.
- `signalstats` : YAVG / YMAX (preuve qu'un full-range est réel).
- `ebur128=peak=true` : integrated, LRA, true peak (confirme les valeurs de loudnorm).
- Per-frame VMAF JSON : les pires secondes sont plus utiles que la moyenne (un master à
  VMAF moyen 85 peut avoir un carton final à 78).

## Intégration projet

À intégrer comme **étape obligatoire** du cahier des charges de livraison (`av-production-spec` :
« chaque gate est une commande avec une valeur attendue »). Ordre de production :
rendu → `qc_delivery.py` → correction (re-encodage avec matrices/peaks corrects) → re-QC →
livraison. Le verdict « A CORRIGER AVANT LIVRAISON » est blocant.

## Sources

Netflix/vmaf `models_v1.md` (modèles v1 + HDR-VMAF v1.1.8, conversions colorimétriques) ;
doc filtre `libvmaf` d'ffmpeg ; guide loudness EBU R128 (cibles par plateforme).