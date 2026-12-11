---
name: ace-step-cloud
description: "Use when generating music via ACE-Step on cloud, not local."
version: 1.0.0
author: Jordan
license: MIT
metadata:
  hermes:
    tags: [music, ace-step, cloud, api, audio, generation, royalty-free, no-gpu]
    related_skills: [ace-step, qwen3-tts, hyperframes-audio, media-use]
---

# ACE-Step Cloud — utiliser ACE Music MCP

**Route actuelle :** charger `ace-music-mcp`. Dans l’application, ajouter le serveur distant **Streamable HTTP**, nom **ACE Music**, URL **`https://acemusic.ai/mcp`**, puis se connecter via OAuth si demandé. Dans Hermes, vérifier la connexion `acemusic` existante avant de la modifier. **Ne pas appeler l’ancienne API REST** (`/v1/chat/completions` renvoie `410 Gone`). Les commandes et performances REST ci-dessous sont uniquement de la documentation historique ; elles ne constituent pas un fallback.

## When to Use

- Ulkhad demande une **musique, une bande-son, un BGM ou un score** (vidéo, film, pub).
- La machine locale est **chargée** (Resolve ouvert, ComfyUI qui tourne) ou le flow local
  est trop lent / impossible (XL 4B exige ≥12 GB VRAM, le laptop RTX 3050 n'en a que 4).
- Besoin d'un **modèle XL** (meilleure qualité) sans toucher au GPU local.
- Tests/livrables rapides : 30 s d'audio en ~9 s, laptop libre.

Ne PAS l'utiliser pour : de la génération **hors ligne** (pas d'internet) ou quand il faut
un rendu **bit-identique reproductible** (le seed cloud n'est pas reproductible) — dans
ce cas, rester sur le flux local (skill `ace-step`).

Remplace le flux local ComfyUI (skill `ace-step`) quand la machine est chargée :
**aucun VRAM local consommé**, génération 9–11 s pour 30–60 s d'audio.

## Pourquoi cloud plutôt que local

| | Local (RTX 3050 4 GB) | Cloud ACE Music |
|---|---|---|
| Modèle | turbo 2B SEUL (XL 4B impossible : ≥12 GB VRAM) | **XL 4B + XL turbo + base** |
| 30 s d'audio | ~30 s (RTF ~1×), charge le laptop | **~9 s**, laptop libre |
| Risque | OOM si Resolve/Chrome ouverts, deadlock ComfyUI | aucun |

Le skill `ace-step` reste valable pour le local (hors ligne, gratis, 0 quota).
**Cloud prioritaire pour tout travail de production sur cette machine.**

## Setup (déjà fait)

Clé dans le `.env` DU PROFIL HERMES (pas le `.env` global) :
`C:\Users\ulric\AppData\Local\hermes\profiles\jordan\.env`

```
ACESTEP_API_KEY=<clé 32 hex>
ACE_MUSIC_API_KEY=<même valeur>
ACE_MUSIC_BASE_URL=https://api.acemusic.ai
```

Le script relit ce `.env` si les variables ne sont pas dans l'environnement.
`read_file` sur ce `.env` est **bloqué par Hermes** (credential store) — c'est normal,
passer par `terminal` (`set -a; . ./.env`) pour vérifier.

## API REST — RETIRÉE (410 confirmé)

**`POST https://api.acemusic.ai/v1/chat/completions` renvoie `410 Gone` (« This ACE-Step API endpoint has been retired »)** — la route OpenAI-compatible est coupée en amont. Les bodies, balises et performances ci-dessous ne restent valables que si l'endpoint revient ; la route supportée est le MCP (section suivante).

Tout ce qui suit est **FAUX** (renvoie 404) : `/v1/music/generate`, `/release_task`,
`/v1/jobs/{id}`, `/v1/audio/generations`, `/v1/tasks`. La doc officielle ACE-Step
décrit `/release_task` (c'est l'API **locale** auto-hébergée, pas le cloud).

Endpoints qui existent réellement :
- `POST /v1/chat/completions` → génération (retourne l'audio en base64)
- `GET  /v1/models` → `{"data":[{"id":"acemusic/acestep-v1.5-turbo",...}]}`
- `GET  /health` → `health check`

Le backend du site studio est `https://acem-api.acemusic.ai/api/acem/...` avec un
`ai_token` de session — **ne pas l'utiliser** : 420 « Invalid token » avec une clé API.

### 403 Forbidden — cause n°1 d'échec

Le serveur **exige un User-Agent explicite**. Sans, curl et urllib lèvent 403.
```
Authorization: Bearer <clé>
Content-Type: application/json
User-Agent: AceMusic-ComfyUI/2.0      # OBLIGATOIRE
```

## MODE BALISÉ = OBLIGATOIRE pour maîtriser la durée

C'est le piège principal. Le prompt doit être encapsulé :

```
<prompt>cinematic documentary underscore, warm strings and soft piano, instrumental</prompt><lyrics>[inst]</lyrics>
```

- **Avec balises** → `audio_config.duration` est **autoritaire** : 30 s demandés = 30,000 s
  mesurés au ffprobe. Idem `bpm`, `key_scale`, `time_signature`.
- **Sans balises** (texte libre) → le LM planner réécrit tout : 30 s demandés → **125 s**
  reçus, BPM/key ignorés. Comportement « gacha ».

Alternative : `sample_mode: true` → le LM invente caption+lyrics/durée (durée indicative,
mesurée 50 s demandées → 18 s).

## Paramètres du body

```jsonc
{
  "model": "acemusic/acestep-v15-xl-turbo",
  "messages": [{"role": "user", "content": "<prompt>…</prompt><lyrics>[inst]</lyrics>"}],
  "stream": false,
  "modalities": ["audio"],
  "thinking": true,              // LM 5Hz : meilleure qualité
  "use_format": false,
  "use_cot_caption": false,      // false = respecte la durée
  "use_cot_language": false,
  "temperature": 0.85,
  "guidance_scale": 7.0,
  "batch_size": 1,
  "task_type": "text2music",
  "audio_config": {
    "format": "mp3",             // ou "wav" (pcm_s16le 48 kHz stéréo)
    "vocal_language": "en",      // fr, en, ja, ko...
    "instrumental": true,
    "duration": 30,              // 10-540 s, autoritaire si mode balisé
    "bpm": 92,
    "key_scale": "A minor",
    "time_signature": "4"
  }
}
```

Réponse : `choices[0].message.audio[0].audio_url.url` = data-URI `data:audio/mpeg;base64,…`
→ décoder en binaire. `choices[0].message.content` = métadonnées (caption, BPM, key).

### Modèles

| id | Type | Note |
|---|---|---|
| `acemusic/acestep-v15-xl-turbo` | XL 4B turbo | **défaut recommandé** — vitesse + qualité XL |
| `acemusic/acestep-v1.5-xl` | XL 4B base | qualité max, plus lent |
| `acemusic/acestep-v15-turbo` | 1.5 turbo | standard |
| `acemusic/acestep-v1.5-turbo` | 1.5 turbo | alias (seul listé par `/v1/models`) |

Le routing est réel : durées, captions et octets diffèrent par modèle. L'id listé par
`/v1/models` n'est pas le seul accepté — les alias ci-dessus fonctionnent tous.

## Utilisation (script prêt)

`scripts/acemusic.py` — stdlib seule, aucune dépendance.
Chemin absolu : `C:\Users\ulric\AppData\Local\hermes\profiles\jordan\skills\creative\ace-step-cloud\scripts\acemusic.py`
(Note : le skill est dans le sous-dossier `creative/` — vérifier le chemin exact avec
`skills_list` / `skill_view` avant de l'appeler.)

```bash
S="C:/Users/ulric/AppData/Local/hermes/profiles/jordan/skills/creative/ace-step-cloud/scripts/acemusic.py"

python3 "$S" --health
python3 "$S" --models
python3 "$S" "cinematic underscore, warm strings and piano" \
  --duration 30 --bpm 92 --key "A minor" --instrumental --out cue.mp3
python3 "$S" "warm soul ballad" --duration 40 \
  --lyrics "[Verse]
City lights are fading slow" --out song.mp3
python3 "$S" "lo-fi beat" --duration 45 --format wav --out lofi.wav
```

## MCP server (preferred path when the REST endpoint is retired)

The REST route above can be switched off upstream (`410 Gone`, "endpoint has been
retired"). The supported path is the **remote MCP server**, which exposes the same
generation as tools:

```sh
# register (Streamable HTTP + OAuth); config set works non-interactively
hermes config set mcp_servers.acemusic.url "https://acemusic.ai/mcp"
hermes config set mcp_servers.acemusic.auth oauth
hermes config set mcp_servers.acemusic.enabled true
hermes mcp login acemusic      # PTY: open the printed URL, sign in, Authorize
hermes mcp test acemusic       # expect "Connected" + "Tools discovered: 10"
```

`hermes mcp add` **aborts at the OAuth prompt in a non-interactive shell and does not
save the block** — set the keys with `hermes config set`, then log in. `auth` must be
`oauth` before `login`, or it exits with "not configured for OAuth".

Tools: `create_song` (style + lyrics + `duration_sec`, returns 2 versions),
`get_song` (poll 20–30 s: writing → rendering → ready), `download_song`,
`get_account`, `get_skill` (`lyrics`, `cover`, `score-format`), `list_songs`.

**Read `get_skill lyrics` before the first `create_song`** — the field contract is
strict: `style` is the model caption (genre, instruments, vocal type, mood, tempo,
production, English), `lyrics` is sung verbatim with `[Section - concrete change]`
tags, and an instrumental is tags-only. Too few lines makes the model ramble or end
early; `duration_sec` (30–600) aims the length. The style caption stays English even
for a French or Japanese vocal.

**Free-plan downloads and commercial use are model-specific.** The live MCP schema exposes ACE Music v1/v1.1, not ACE-Step v1.5 XL. Use `download_song` and an authorized download only. A playback URL is not a download entitlement or commercial permission. If Free commercial scoring is required, see the official website’s ACE-Step v1.5 XL path in `ace-music-mcp`; do not branch to it without agreement when MCP was explicitly requested.

MCP tools are injected at agent start, so a server added mid-session is callable from the **next** session; within the current one, call the endpoint directly (a small JSON-RPC client over Streamable HTTP: `initialize`, then `tools/call` with `Accept: application/json, text/event-stream` and a Bearer token).

### Route decision on a headless agent run
Test the cloud route before planning any generation:
```sh
hermes mcp test acemusic      # "Connected" + tools discovered → MCP usable
```
If the test answers *OAuth requires browser authorization / no interactive session*, the agent cannot authorize itself: either ask the user to run `hermes mcp login acemusic` (browser sign-in, Authorize) and rerun, or take the **local route** (skill `ace-step` — ComfyUI venv, zero VRAM consumed when the machine is free). Do not keep probing the REST endpoint: `410 Gone / endpoint has been retired` is permanent upstream, not a transient outage, and the old script will keep failing cleanly.

## Envoi des tests sur Telegram (depuis cette session CLI)

La session CLI n'a pas de canal média, mais le bot Telegram du profil est opérationnel
et permet d'envoyer les MP3 pour écoute directe.

- Bot : `@hermes_mdx6nn325vyevvr6_bot` (nom « Jordan »), token dans le `.env` du profil
  (`TELEGRAM_BOT_TOKEN`), chat privé `TELEGRAM_HOME_CHANNEL` = `TELEGRAM_ALLOWED_USERS`.
- `GET /getUpdates` confirme `chat_id` + `username` du destinataire (ne pas deviner).
- Endpoint : `POST /sendAudio` avec `-F audio=@<chemin>`.
- **Chemins Windows natifs obligatoires** dans `-F file=@...` : curl est un binaire natif,
  MSYS ne traduit pas les chemins (`C:/Users/...` oui, `/c/Users/...` non).
- Vérif d'intégrité : `getFile` → download → **sha256 doit correspondre** à l'original.
- Les messages envoyés par le bot n'apparaissent PAS dans `getUpdates` (bot→user) :
  pour vérifier, garder le `file_id` renvoyé par l'envoi.
- `sendDocument` sur un .mp3 est reclassé en audio (document vide) → utiliser `sendAudio`.
- Supprimer un doublon : `POST /deleteMessage {chat_id, message_id}`.
- Le gateway peut afficher `telegram_connect_error` (DNS) alors que l'API répond :
  retenter, ce n'est pas bloquant.

Exemple :
```bash
curl -s -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendAudio" \\
  -F "chat_id=8861732347" \\
  -F "audio=@C:/Users/ulric/Music/ACE-Cloud/vocals/v1.mp3" \\
  -F "title=Test 1 - Afro-soul FR" \\
  -F "caption=description"
```

## Limites mesurées

- **Durée max pratique : 540 s (9 min)** — 600 s déclenche un **504 Cloudflare**
  (timeout gateway 60 s, cf. issue upstream ACE-Step #1332). Le script rejoue
  2× automatiquement, puis échoue proprement. **Découper en 2 passes + crossfade**
  pour au-delà de 9 min.
- **`seed` NON reproductible** : deux requêtes identiques avec `seed: 1234` donnent
  des MP3 différents (le serveur re-tire en amont). Ne pas compter sur le seed cloud.
- Délai : 30 s → ~9 s, 120 s → ~15 s, 300 s → ~41 s, 540 s → ~63 s. Budget large
  (timeout terminal 180 s par défaut → passer en 600 s pour les longues pistes).
- Sortie : MP3 48 kHz stéréo 128 kbps (ou WAV pcm_s16le 48 kHz stéréo).
- Métadonnées vides (« Music generated successfully. ») quand `use_cot_caption: false` ;
  repasser `true` pour obtenir caption/BPM/key dans `content`.

## Intégration vidéo (HyperFrames / Resolve)

WAV 48 kHz stéréo → sous la parole **−22 à −26 LUFS**, pics hors VO uniquement.
Nommage avec le seed **local** (`TRACK_seed2000.wav`) puisque le seed cloud est muet.

Balise HyperFrames (chemin d'exemple à adapter au projet) :
```html
<audio class="clip" data-start data-duration data-track-index data-volume src="assets/music.wav">
```
Intégration HyperFrames : voir skill `hyperframes-audio`.

## Pièges

| Symptôme | Cause / correctif |
|---|---|
| 403 Forbidden | User-Agent manquant → `AceMusic-ComfyUI/2.0` |
| 404 sur l'endpoint | mauvais chemin : seul `/v1/chat/completions` existe |
| Durée ignorée | prompt non balisé → `<prompt>…</prompt><lyrics>…</lyrics>` |
| 504 | durée > 540 s ou gateway saturé → retry auto, sinon découper |
| Audio vide | `audio` absent dans la réponse → lire `message.content` pour le motif |
| Seed non reproductible | comportement serveur → garder le seed local pour le nommage |
| 420 Invalid token | endpoint studio `acem-api` → ne pas l'utiliser |
| 410 Gone sur `/v1/chat/completions` | endpoint retiré en amont → MCP si login dispo, sinon local |

## Validation effectuée (2026-10-27)

Durée exacte au ffprobe pour 30/40/45/60/120/180/240/300/360/420/480/540 s.
Modèles XL turbo / XL base / v15 turbo testés. WAV 48 kHz stéréo OK. Vocals FR et EN OK.
`sample_mode` OK. Retry 504 OK. 4 requêtes rapprochées sans rate-limit.
