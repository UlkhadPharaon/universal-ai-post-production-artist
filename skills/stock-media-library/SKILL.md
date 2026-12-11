---
name: stock-media-library
description: "Source free stock footage, photos, music and SFX."
version: 1.0.0
author: Jordan
license: MIT
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: [stock, footage, b-roll, photos, music, sfx, pixabay, unsplash, coverr, mixkit, assets]
---

# Stock Media Library

## When to Use

- A brief needs footage, photos, music or SFX that the project does not already
  have, or an existing asset library must be made searchable/scriptable.
- Coverr's MCP tools, an API key, or a download needs wiring and verification.
- The capability must be reproduced on a new agent or machine.

Do **not** use it to license or clear protected assets — that needs a rights
review, not a download.

One entry point for free stock assets: **Pixabay** (photos + video), **Unsplash**
(photos), **Coverr** (video + music, REST **and** MCP), **Mixkit** (video, music,
SFX — no API, scraped). Everything is free for commercial use, no attribution
required (Mixkit Free License / Pixabay Content License / Unsplash License /
Coverr License).

Two ways in, pick per situation:

| Path | When | Availability |
|---|---|---|
| **Coverr MCP** (`mcp_coverr_*`, 27 tools) | agent-side search + AI generation, no shell | after an agent restart |
| **`scripts/stock.py`** | any source, any session, scriptable, `--json` | immediately |

Use the CLI when you need Pixabay/Unsplash/Mixkit, a repeatable command, or
`--json` output to feed a pipeline. Use the MCP for Coverr-only work and for
Coverr AI generation (`create_video_generation`, `create_image_generation`,
`create_audio_generation` — these spend the account's credits, so call
`get_account_status` first).

## Where this skill lives

Master copy (source of truth, versioned with the Lab):

```
F:\AI-POST-PRODUCTION-LAB\04_SKILL_DEVELOPMENT\09_SHARED_CAPABILITIES\stock-media-library\
```

Install / re-sync it into any agent with the Lab bootstrap — never by hand-copy.
The full recipe, the sandbox test procedure and the Windows scripting pitfalls
(`$PSScriptRoot` in `param()` defaults, MSYS paths to native binaries, stale
profile locks) live in [`references/agent-bootstrap.md`](references/agent-bootstrap.md):

```bash
# bash
bash "F:/AI-POST-PRODUCTION-LAB/11_AGENT_BOOTSTRAP/scripts/bootstrap.sh" --profile jordan --apply
# PowerShell
& "F:\AI-POST-PRODUCTION-LAB\11_AGENT_BOOTSTRAP\scripts\bootstrap.ps1" -Profile jordan -Apply
```

Credentials are resolved in this order (see `_env_candidates()` in the script):
`$HERMES_HOME/.env` → active profile `.env` (`%LOCALAPPDATA%\hermes\profiles\<HERMES_PROFILE or jordan>\.env`)
→ `$HERMES_ENV_FILE`. So the same script runs unchanged on a fresh machine once
the profile `.env` is filled from `11_AGENT_BOOTSTRAP/.env.template`.

## Credentials

Keys live in the active profile `.env`
(`$LOCALAPPDATA/hermes/profiles/<profile>/.env`), never in `config.yaml`:

```
PIXABAY_API_KEY=...
UNSPLASH_ACCESS_KEY=...      # the "Access Key"; the Secret is not used by the API
UNSPLASH_SECRET_KEY=...      # kept for OAuth only
COVERR_API_KEY=...
```

`stock.py` reads the environment first, then that `.env`, so it works in any
shell without exports.

## CLI

```bash
S="C:/Users/ulric/AppData/Local/hermes/profiles/jordan/skills/media/stock-media-library/scripts/stock.py"

python "$S" check                                  # verify all four sources
python "$S" search -q "aerial city night" -s all -t video -n 5
python "$S" search -q "ouagadougou" -s unsplash -t image --orientation landscape --json
python "$S" search -q "cinematic" -s coverr -t music -n 5
python "$S" search -q "rain" -s mixkit -t sfx -n 5
python "$S" download -s pixabay -q "africa" --id 205238 -k image -o out.jpg
python "$S" download -s coverr --id rwwViYFiJx -k video -o clip.mp4
python "$S" download -s unsplash --id JQdfLUrSIwk -o photo.jpg
python "$S" download -s mixkit --id 1606 -k video -o clip.mp4
python "$S" download --url "https://cdn.coverr.co/videos/x/1080p.mp4" -o clip.mp4
```

`-s all` queries every source and tags each hit with its source. Downloads go to
`profiles/<profile>/assets/stock` under the Hermes data root (override with
`STOCK_ASSET_DIR`).

Result fields (stable across sources, easy to consume with `--json`):
`source, kind, id, title, tags, page, duration, width, height, thumb, download,
variants, author`.

## Source notes that matter

- **Pixabay** — `per_page` must be **≥ 3** for `/api/videos/` (2 → HTTP 400).
  Video variants are `large/medium/small/tiny`; 4K clips appear as `large`
  (3840×2160). Resolving an id back to a URL needs the search endpoint, so
  `download` takes `--query` alongside `--id`.
- **Unsplash** — `Authorization: Client-ID <Access Key>`. `urls.raw` is the
  full-size original; the search result's `regular` is capped at w=1080, so
  `download` re-fetches `/photos/<id>` and appends `w=2400` for real resolution.
  `unsplash.com/photos/<id>/download` returns 403 to curl — don't use it.
- **Coverr** — REST list hits carry `base_filename`, not a URL:
  `https://cdn.coverr.co/videos/<base_filename>/1080p.mp4` (also `720p`).
  Music: `urls.preview_download` (mp3) works; `master_download` (wav) 404s on
  free tracks — the code prefers preview and keeps master as a variant.
  Vertical clips exist (`is_vertical`), 4K only when `max_height` ≥ 2160.
- **Mixkit** — no API. The item list is embedded as **JSON-LD**
  (`VideoObject` / `MusicRecording`); parse that, never hrefs (tag pages
  redirect `/free-stock-music/<x>/` → `/free-stock-music/tag/<x>/` and the
  href pattern breaks). SFX pages have no JSON-LD — parse
  `data-audio-player-preview-url-value` (the id is inside the URL) plus the
  following `item-grid-card__title`. Search paths:
  `/free-stock-{video,music,sound-effects}/discover/<slug>/`. Downloads need a
  `Referer: https://mixkit.co/` and fall back 1080 → 720 → 360.

- **Freesound is outside this CLI — use it only with a known id.** The HTML pages are
  Cloudflare-gated and do not resolve without auth, but the CDN preview asset does download:
  `https://cdn.freesound.org/previews/<id-prefix>/<id>_<hash>-hq.mp3`. Fetch the preview, then
  record author, licence and page URL by hand in the project's source ledger — the page that
  carries the licence is the one you could not read, so keep the ledger honest about it.
- **If a search reports "source blocked" across several providers, check the skill's own
  download path before writing it up.** `scripts/stock.py` downloads through curl precisely
  because those CDNs reject urllib's TLS fingerprint; a plain urllib fetch reports a blocker
  where the CLI would have succeeded.

## Scope discipline (set up the tool, then stop)

Wire the source, prove it with `check` + one real download, and report. Do **not**
spend the session polishing a second implementation of an installer whose first
one already passes every step — the goal is a working capability, not a perfect
script. When a task turns into tooling plumbing on secondary artefacts, state
what is done, what is being chased and why it is (or is not) blocking, in the
normal Done / Evidence / Next shape, and continue from the user's answer.

## Pitfalls (all hit and fixed here)

1. **Cloudflare 403s urllib.** `assets.mixkit.co` and other Cloudflare-fronted
   CDNs reject Python's TLS fingerprint with 403 while `curl` gets 206.
   `stock.py` downloads through `curl` when present and only falls back to
   urllib. Don't "fix" this by adding headers — it's the fingerprint.
2. **`hermes mcp add --auth header` writes `Authorization: Bearer <key>`**,
   which Coverr rejects (401 "Missing API key"). Configure the header
   explicitly instead:
   ```bash
   hermes config set mcp_servers.coverr.url "https://mcp.coverr.co/mcp"
   hermes config set mcp_servers.coverr.headers.x-api-key "<COVERR_API_KEY>"
   hermes config set mcp_servers.coverr.connect_timeout 60
   hermes config set mcp_servers.coverr.enabled true
   hermes mcp test coverr      # expect "Connected" + 27 tools
   ```
   `x-coverr-api-key` also works. MCP tools only appear in a session after the
   agent restarts — the CLI is the no-restart path.
3. **Never hand-edit `config.yaml`** — `hermes config set` only.
4. **Verify every download** before it enters an edit — and verify *content
   identity*, not just integrity: `ffprobe` the file for
   duration / resolution / fps / codec AND open it (first frame for video, the
   image itself) and check it is what the search promised. Search-result
   metadata lies: a Pixabay search for "hair" downloaded a drone shot of an
   SUV convoy, and a Pixabay photo id titled "father and son" returned an
   unrelated AI illustration of a brain/network. `ffprobe` cannot catch this;
   only looking can. If it doesn't match, re-search with different words or
   another source.

## Verification recipe

```bash
python "$S" check                     # 4x OK
python "$S" search -q "<term>" -s all -t video -n 3
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate \
        -show_entries format=duration,size -of default=nw=1 <file>
```

## Extending

Add a source by writing one `<source>_search()` returning the stable field set
above and registering it in `do_search`/`do_download`. Keep the curl-first
download helper — it is what makes the CDNs behave.