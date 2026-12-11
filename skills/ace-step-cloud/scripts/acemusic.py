#!/usr/bin/env python3
"""
ACE Music cloud client (ACE-Step 1.5 / XL) — Studio Voix d'Or.

Endpoint officiel : POST https://api.acemusic.ai/v1/chat/completions
Auth               : Authorization: Bearer <ACESTEP_API_KEY>
User-Agent requis : le serveur renvoie 403 sans un UA explicite.

MODE TAGGÉ OBLIGATOIRE
----------------------
Pour que `audio_config.duration` / `bpm` / `key_scale` soient AUTORITATIFS,
le prompt doit être encapsulé dans des balises :

    <prompt>description musicale</prompt><lyrics>[inst]</lyrics>

Sans ces balises, le LM planner réécrit la requête et la durée demandée est
ignorée (comportement "gacha" observé : 30 s demandés -> 125 s reçus).

Réponse : JSON OpenAI-compatible. L'audio est un data-URI base64 dans
choices[0].message.audio[0].audio_url.url. Le texte de
choices[0].message.content contient les métadonnées (caption, bpm, key...).

Usage
-----
  python acemusic.py "cinematic underscore, warm strings" --duration 30 --out cue.mp3
  python acemusic.py "lo-fi beat" --duration 60 --bpm 85 --key "C major" --instrumental
  python acemusic.py "jazz" --sample-mode --duration 45 --out jazz.mp3
  python acemusic.py --models
  python acemusic.py --health
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request

DEFAULT_BASE_URL = "https://api.acemusic.ai"
DEFAULT_MODEL = "acemusic/acestep-v15-xl-turbo"
USER_AGENT = "AceMusic-ComfyUI/2.0"

# Modèles ACE-Step exposés par le cloud. XL = 4B DiT (qualité max, GPU distant).
KNOWN_MODELS = [
    "acemusic/acestep-v15-xl-turbo",  # XL turbo  — recommandé : vitesse + qualité XL
    "acemusic/acestep-v1.5-xl",       # XL base   — qualité max, plus lent
    "acemusic/acestep-v15-turbo",     # 1.5 turbo — standard
    "acemusic/acestep-v1.5-turbo",    # 1.5 turbo — alias
]


# --------------------------------------------------------------------------- #
# Config / auth
# --------------------------------------------------------------------------- #
def _load_key() -> str:
    """Clé API : env d'abord, puis le .env du profil Hermes jordan."""
    for var in ("ACESTEP_API_KEY", "ACE_MUSIC_API_KEY"):
        v = os.environ.get(var, "").strip()
        if v:
            return v
    home = os.environ.get("HERMES_HOME") or os.path.join(
        os.environ.get("LOCALAPPDATA", ""), "hermes", "profiles", "jordan"
    )
    candidates = [
        os.path.join(home, ".env"),
        os.path.join(os.path.expanduser("~"), ".hermes", "profiles", "jordan", ".env"),
    ]
    for env_path in candidates:
        try:
            with open(env_path, "r", encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if line.startswith(("ACESTEP_API_KEY=", "ACE_MUSIC_API_KEY=")):
                        val = line.split("=", 1)[1].strip().strip('"').strip("'")
                        if val:
                            return val
        except OSError:
            continue
    raise SystemExit(
        "ERREUR: clé API introuvable.\n"
        "Définissez ACESTEP_API_KEY (ou ACE_MUSIC_API_KEY) dans "
        "$LOCALAPPDATA/hermes/profiles/jordan/.env"
    )


def _base_url() -> str:
    return (os.environ.get("ACE_MUSIC_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")


def _headers(key: str) -> dict:
    # L'UA est obligatoire : sans lui l'API répond 403 Forbidden.
    return {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "User-Agent": USER_AGENT,
    }


def _post(path: str, body: dict, timeout: int = 900, retries: int = 2) -> dict:
    """POST JSON. Réessaie automatiquement les timeouts gateway (504/503/429).

    Le cloud ACE Music est derrière un proxy Cloudflare avec un timeout de 60 s :
    au-delà (~600 s d'audio) la requête est coupée en 504. C'est transitoire,
    donc on rejoue la requête au lieu d'abandonner.
    """
    last_err = ""
    for attempt in range(retries + 1):
        req = urllib.request.Request(
            f"{_base_url()}{path}",
            data=json.dumps(body).encode("utf-8"),
            headers=_headers(_load_key()),
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:400]
            last_err = f"ERREUR HTTP {e.code} sur {path}: {detail}"
            if e.code in (429, 502, 503, 504) and attempt < retries:
                wait = 8 * (attempt + 1)
                print(
                    f"[acemusic] {e.code} transitoire — nouvelle tentative "
                    f"dans {wait}s ({attempt + 1}/{retries})",
                    file=sys.stderr,
                )
                time.sleep(wait)
                continue
            raise SystemExit(last_err)
        except urllib.error.URLError as e:
            last_err = f"ERREUR réseau sur {path}: {e.reason}"
            if attempt < retries:
                wait = 8 * (attempt + 1)
                print(
                    f"[acemusic] erreur réseau ({e.reason}) — nouvelle tentative "
                    f"dans {wait}s ({attempt + 1}/{retries})",
                    file=sys.stderr,
                )
                time.sleep(wait)
                continue
            raise SystemExit(last_err)
    raise SystemExit(last_err)


def _get(path: str, timeout: int = 60) -> dict:
    req = urllib.request.Request(f"{_base_url()}{path}", headers=_headers(_load_key()))
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:400]
        raise SystemExit(f"ERREUR HTTP {e.code} sur {path}: {detail}")


# --------------------------------------------------------------------------- #
# Génération
# --------------------------------------------------------------------------- #
def _tagged(prompt: str, lyrics: str) -> str:
    """Encapsule en mode balisé — indispensable pour autorité sur la durée."""
    return f"<prompt>{prompt}</prompt><lyrics>{lyrics}</lyrics>"


def generate(
    prompt: str,
    *,
    duration: int = 30,
    lyrics: str = "[inst]",
    instrumental: bool = True,
    bpm: int | None = None,
    key_scale: str | None = None,
    time_signature: str | None = None,
    vocal_language: str = "en",
    model: str = DEFAULT_MODEL,
    fmt: str = "mp3",
    seed: int | None = None,
    temperature: float = 0.85,
    thinking: bool = True,
    use_cot_caption: bool = False,
    use_cot_language: bool = False,
    use_format: bool = False,
    sample_mode: bool = False,
    guidance_scale: float = 7.0,
) -> dict:
    """Retourne {audio_bytes, extension, metadata, model, duration_requested}."""
    if sample_mode:
        content = prompt
    else:
        content = _tagged(prompt, lyrics)

    body: dict = {
        "model": model,
        "messages": [{"role": "user", "content": content}],
        "stream": False,
        "modalities": ["audio"],
        "thinking": thinking,
        "use_format": use_format,
        "use_cot_caption": use_cot_caption,
        "use_cot_language": use_cot_language,
        "temperature": temperature,
        "guidance_scale": guidance_scale,
        "batch_size": 1,
        "task_type": "text2music",
        "audio_config": {
            "format": fmt,
            "vocal_language": vocal_language,
            "instrumental": instrumental,
            "duration": duration,
        },
    }
    if sample_mode:
        body["sample_mode"] = True
    if bpm:
        body["audio_config"]["bpm"] = bpm
    if key_scale:
        body["audio_config"]["key_scale"] = key_scale
    if time_signature:
        body["audio_config"]["time_signature"] = time_signature
    if seed is not None:
        body["seed"] = str(seed)

    data = _post("/v1/chat/completions", body)
    choices = data.get("choices") or []
    if not choices:
        raise SystemExit(f"ERREUR: pas de choix dans la réponse: {str(data)[:300]}")

    msg = choices[0].get("message", {})
    audio_items = msg.get("audio") or []
    if not audio_items:
        raise SystemExit(
            "ERREUR: aucun audio dans la réponse. content="
            + str(msg.get("content"))[:300]
        )

    url = audio_items[0].get("audio_url", {}).get("url", "")
    if "," not in url:
        raise SystemExit("ERREUR: format audio inattendu (pas de data-URI base64)")
    audio_bytes = base64.b64decode(url.split(",", 1)[1])

    return {
        "audio_bytes": audio_bytes,
        "extension": "wav" if fmt == "wav" else "mp3",
        "metadata": msg.get("content") or "",
        "model": data.get("model", model),
        "duration_requested": duration,
        "id": data.get("id", ""),
        "usage": data.get("usage", {}),
    }


def list_models() -> list[dict]:
    return _get("/v1/models").get("data", [])


def health() -> str:
    # Même règle que les autres appels : sans User-Agent explicite -> 403.
    req = urllib.request.Request(f"{_base_url()}/health", headers=_headers(_load_key()))
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:200]
        raise SystemExit(f"ERREUR HTTP {e.code} sur /health: {detail}")


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        description="ACE Music cloud — génération ACE-Step 1.5 XL (sans GPU local)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("prompt", nargs="?", help="description musicale (style, instruments, BPM, arc)")
    p.add_argument("--out", "-o", help="fichier de sortie (défaut: acemusic_<id>.mp3)")
    p.add_argument("--duration", "-d", type=int, default=30, help="durée en secondes (10-600)")
    p.add_argument("--lyrics", "-l", default="[inst]", help="paroles balisées ; '[inst]' = instrumental")
    p.add_argument("--instrumental", action="store_true", help="force instrumental (sans voix)")
    p.add_argument("--bpm", type=int, help="tempo (ex: 92)")
    p.add_argument("--key", dest="key_scale", help="tonalité (ex: 'A minor')")
    p.add_argument("--time-signature", help="signature rythmique ('2','3','4','6')")
    p.add_argument("--language", default="en", help="langue du chant (en, fr, ja...)")
    p.add_argument("--model", default=DEFAULT_MODEL, choices=KNOWN_MODELS, help="modèle")
    p.add_argument("--format", default="mp3", choices=["mp3", "wav"], help="format de sortie")
    p.add_argument("--seed", type=int, help="seed (NON reproductible côté cloud : le serveur re-tire)")
    p.add_argument("--sample-mode", action="store_true", help="le LM écrit caption+lyrics (durée indicative)")
    p.add_argument("--thinking", action="store_true", default=True, help="mode LM 5Hz (défaut: on)")
    p.add_argument("--no-thinking", dest="thinking", action="store_false")
    p.add_argument("--models", action="store_true", help="lister les modèles et sortir")
    p.add_argument("--health", action="store_true", help="ping de l'API et sortir")
    args = p.parse_args(argv)

    if args.health:
        print("health:", health())
        return 0

    if args.models:
        print("Modèles listés par le cloud :")
        for m in list_models():
            print(f"  - {m.get('id')}  ({m.get('name')})")
        print("\nModèles connus (alias directs) :")
        for m in KNOWN_MODELS:
            print(f"  - {m}")
        return 0

    if not args.prompt:
        p.error("un prompt est requis (ou --models / --health)")

    instrumental = args.instrumental or args.lyrics.strip().lower() in ("[inst]", "[instrumental]", "")
    if args.lyrics.strip().lower() in ("[inst]", "[instrumental]"):
        args.lyrics = "[inst]"

    result = generate(
        args.prompt,
        duration=args.duration,
        lyrics=args.lyrics,
        instrumental=instrumental,
        bpm=args.bpm,
        key_scale=args.key_scale,
        time_signature=args.time_signature,
        vocal_language=args.language,
        model=args.model,
        fmt=args.format,
        seed=args.seed,
        thinking=args.thinking,
        sample_mode=args.sample_mode,
    )

    out = args.out or f"acemusic_{result['id'] or 'out'}.{result['extension']}"
    with open(out, "wb") as fh:
        fh.write(result["audio_bytes"])

    print(f"OK  {out}")
    print(f"    modele   : {result['model']}")
    print(f"    duree    : {result['duration_requested']} s demandee")
    print(f"    octets   : {len(result['audio_bytes'])}")
    if result["metadata"]:
        print("    metadonnees:")
        for line in result["metadata"].splitlines():
            if line.strip():
                print(f"      {line.strip()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
