#!/usr/bin/env python3
"""
stock.py - unified stock-asset CLI: Pixabay / Unsplash / Coverr / Mixkit.

Search and download free stock photos, video clips, music and SFX from one
command. Stdlib only (no pip installs). Credentials come from the environment
or from the Hermes profile .env.

Usage
  python stock.py check
  python stock.py search -q "aerial city night" -s all -n 5
  python stock.py search -q "desert" -s unsplash -t image --orientation landscape --json
  python stock.py search -q "cinematic" -s coverr -t music -n 5
  python stock.py download -s pixabay --id 173137 -k video -r large -o clip.mp4
  python stock.py download -s mixkit --id 1606 -k video -o clip.mp4
  python stock.py download --url "https://..." -o out.jpg
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")
TIMEOUT = 40
_profile = os.environ.get("HERMES_PROFILE") or "jordan"
_base = Path(os.environ.get("LOCALAPPDATA") or os.environ.get("HOME") or ".")
DEFAULT_OUT = Path(os.environ.get("STOCK_ASSET_DIR") or
                   _base / "hermes/profiles" / _profile / "assets/stock")


# ---------------------------------------------------------------- credentials
def _env_candidates() -> list[Path]:
    """Where credentials may live, in priority order. Keeps the script portable
    to any Hermes profile on any machine (env var wins, then the active
    profile, then the legacy default profile, then HOME)."""
    c = []
    home = os.environ.get("HERMES_HOME") or os.environ.get("HERMES_PROFILE_HOME")
    if home:
        c.append(Path(home) / ".env")
    profile = (os.environ.get("HERMES_PROFILE") or "jordan")
    base = os.environ.get("LOCALAPPDATA") or os.environ.get("HOME")
    if base:
        c.append(Path(base) / "hermes/profiles" / profile / ".env")
        c.append(Path(base) / "hermes/profiles/jordan/.env")
    cfgenv = os.environ.get("HERMES_ENV_FILE")
    if cfgenv:
        c.append(Path(cfgenv))
    return c


def _load_env() -> dict:
    env = {}
    for p in _env_candidates():
        if p and p.exists():
            for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    env[k.strip()] = v.strip().strip('"').strip("'")
            break
    return env


ENV = _load_env()


def key(name: str) -> str:
    return os.environ.get(name) or ENV.get(name, "")


# ---------------------------------------------------------------- http helper
def http(url: str, headers: dict | None = None, data: bytes | None = None) -> bytes:
    req = urllib.request.Request(url, data=data, method="POST" if data else "GET")
    req.add_header("User-Agent", UA)
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return r.read()


def http_json(url: str, headers: dict | None = None) -> dict:
    return json.loads(http(url, headers).decode("utf-8", "replace"))


def _curl() -> str | None:
    import shutil
    return shutil.which("curl")


def download(url: str, out: Path, referer: str | None = None) -> Path:
    """Download with curl when available (Cloudflare-fronted CDNs 403 urllib's
    TLS fingerprint), else urllib. Adds a Referer for hotlink-protected hosts."""
    out.parent.mkdir(parents=True, exist_ok=True)
    if _curl():
        cmd = [_curl(), "-sL", "--fail", "--max-time", str(TIMEOUT * 3),
               "-A", UA, "-o", str(out)]
        if referer:
            cmd += ["-e", referer]
        cmd.append(url)
        import subprocess
        r = subprocess.run(cmd, capture_output=True)
        if r.returncode == 0 and out.exists() and out.stat().st_size > 0:
            return out
        raise RuntimeError(f"curl failed ({r.returncode}) for {url}: "
                           f"{r.stderr.decode('utf-8', 'replace')[:200]}")
    req = urllib.request.Request(url)
    req.add_header("User-Agent", UA)
    if referer:
        req.add_header("Referer", referer)
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r, open(out, "wb") as f:
        f.write(r.read())
    return out


# ------------------------------------------------------------------- pixabay
def pixabay_search(q, kind="image", n=10, orientation=None, category=None):
    k = key("PIXABAY_API_KEY")
    if not k:
        raise SystemExit("PIXABAY_API_KEY missing (.env)")
    base = "https://pixabay.com/api/videos/" if kind == "video" else "https://pixabay.com/api/"
    p = {"key": k, "q": q, "per_page": max(3, min(n, 200)), "safesearch": "true"}
    if orientation:
        p["orientation"] = orientation
    if category:
        p["category"] = category
    if kind == "video":
        p["video_type"] = "film"
    d = http_json(base + "?" + urllib.parse.urlencode(p))
    out = []
    for h in d.get("hits", []):
        if kind == "video":
            vids = h.get("videos", {})
            best = vids.get("large") or vids.get("medium") or {}
            out.append({
                "source": "pixabay", "kind": "video", "id": h["id"],
                "title": h.get("tags", "").split(",")[0].strip(),
                "tags": h.get("tags", ""), "page": h.get("pageURL"),
                "duration": h.get("duration"), "width": best.get("width"),
                "height": best.get("height"), "size": best.get("size"),
                "thumb": best.get("thumbnail"),
                "download": best.get("url"),
                "variants": {k2: v2.get("url") for k2, v2 in vids.items() if v2.get("url")},
                "author": h.get("user"),
            })
        else:
            out.append({
                "source": "pixabay", "kind": "image", "id": h["id"],
                "title": h.get("tags", "").split(",")[0].strip(),
                "tags": h.get("tags", ""), "page": h.get("pageURL"),
                "width": h.get("imageWidth"), "height": h.get("imageHeight"),
                "thumb": h.get("previewURL"),
                "download": h.get("largeImageURL") or h.get("webformatURL"),
                "variants": {k2: h.get(k2) for k2 in
                             ("largeImageURL", "fullHDURL", "imageURL", "webformatURL") if h.get(k2)},
                "author": h.get("user"),
            })
    return out


# ------------------------------------------------------------------ unsplash
def unsplash_search(q, n=10, orientation=None):
    k = key("UNSPLASH_ACCESS_KEY")
    if not k:
        raise SystemExit("UNSPLASH_ACCESS_KEY missing (.env)")
    p = {"query": q, "per_page": max(1, min(n, 30))}
    if orientation:
        p["orientation"] = orientation
    d = http_json("https://api.unsplash.com/search/photos?" + urllib.parse.urlencode(p),
                  {"Authorization": f"Client-ID {k}"})
    out = []
    for r in d.get("results", []):
        out.append({
            "source": "unsplash", "kind": "image", "id": r["id"],
            "title": (r.get("description") or r.get("alt_description") or "").strip(),
            "tags": ", ".join(t.get("title", "") for t in (r.get("tags") or [])),
            "page": (r.get("links") or {}).get("html"),
            "width": r.get("width"), "height": r.get("height"),
            "thumb": (r.get("urls") or {}).get("small"),
            "download": (r.get("urls") or {}).get("regular"),
            "variants": {k2: v2 for k2, v2 in (r.get("urls") or {}).items()},
            "author": (r.get("user") or {}).get("name"),
        })
    return out


# -------------------------------------------------------------------- coverr
def coverr_search(q, kind="video", n=10, page=0):
    k = key("COVERR_API_KEY")
    if not k:
        raise SystemExit("COVERR_API_KEY missing (.env)")
    ep = "audios" if kind in ("music", "sfx", "audio") else "videos"
    p = {"query": q, "page_size": max(1, min(n, 40)), "page": page, "api_key": k}
    d = http_json(f"https://api.coverr.co/{ep}?" + urllib.parse.urlencode(p))
    out = []
    for h in d.get("hits", []):
        base = h.get("base_filename") or h.get("filename") or ""
        if ep == "audios":
            u = h.get("urls") or {}
            dl = u.get("preview_download") or u.get("preview") or u.get("master_download")
            variants = {k2: v2 for k2, v2 in u.items()}
        else:
            dl = f"https://cdn.coverr.co/videos/{base}/1080p.mp4" if base else None
            variants = {"1080p": dl, "720p": f"https://cdn.coverr.co/videos/{base}/720p.mp4"} if base else {}
        out.append({
            "source": "coverr", "kind": "audio" if ep == "audios" else "video",
            "id": h.get("id") or h.get("objectID"), "title": h.get("title") or h.get("name"),
            "tags": ", ".join(h.get("tags") or []) if isinstance(h.get("tags"), list) else (h.get("tags") or ""),
            "page": f"https://coverr.co/videos/{h.get('slug')}" if h.get("slug") else None,
            "duration": h.get("duration"), "width": h.get("max_width"), "height": h.get("max_height"),
            "thumb": h.get("thumbnail") or h.get("poster"),
            "download": dl, "variants": variants,
            "author": h.get("contributor_id"), "premium": h.get("is_premium"),
            "base_filename": base,
        })
    return out


# -------------------------------------------------------------------- mixkit
def _mixkit_scrape(url: str, kind: str):
    """Mixkit has no API; the item list is embedded as JSON-LD (VideoObject /
    MusicRecording / AudioObject). That is the only reliable, stable source —
    regex-scraping hrefs breaks on tag pages."""
    html = http(url).decode("utf-8", "replace")
    blocks = re.findall(
        r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S)
    items = []
    for b in blocks:
        try:
            doc = json.loads(b)
        except Exception:  # noqa: BLE001
            continue
        stack = [doc]
        while stack:
            o = stack.pop()
            if isinstance(o, dict):
                t = o.get("@type")
                if t in ("VideoObject", "MusicRecording", "AudioObject"):
                    cu = o.get("contentUrl") or o.get("url")
                    if cu:
                        vid = o.get("@id", "").rstrip("/").split("/")[-1]
                        vid = re.sub(r"^#.*", "", vid) or cu.rstrip("/").split("/")[-1]
                        num = re.search(r"/(\d+)/", cu)
                        items.append({
                            "source": "mixkit",
                            "kind": ("video" if t == "VideoObject"
                                     else ("music" if t == "MusicRecording" else "sfx")),
                            "id": num.group(1) if num else vid,
                            "title": o.get("name", ""),
                            "tags": o.get("genre") or "",
                            "page": o.get("@id", "").split("#")[0] or None,
                            "duration": o.get("duration"),
                            "thumb": o.get("thumbnailUrl"),
                            "download": cu,
                            "variants": {("1080" if t == "VideoObject" else "mp3"): cu},
                            "author": o.get("byArtist") or "Mixkit",
                        })
                stack.extend(o.values())
            elif isinstance(o, list):
                stack.extend(o)
    # de-dupe by id, keep order
    seen, out = set(), []
    for it in items:
        if it["id"] in seen:
            continue
        seen.add(it["id"])
        out.append(it)
    if not out and kind != "video":
        # SFX pages carry no JSON-LD: parse the audio-player cards instead.
        # The id lives in the preview URL (/sfx/<id>/<id>-preview.mp3); the
        # title sits in the card that follows the player markup.
        for m in re.finditer(r'data-audio-player-preview-url-value="([^"]+)"', html):
            purl = m.group(1)
            num = re.search(r"/(\d+)/", purl)
            if not num:
                continue
            t = re.search(r'item-grid-card__title">\s*([^<]+?)\s*<', html[m.end():m.end() + 3000])
            out.append({
                "source": "mixkit", "kind": "sfx", "id": num.group(1),
                "title": (t.group(1) if t else num.group(1)), "tags": "",
                "page": f"https://mixkit.co/free-sound-effects/{num.group(1)}/",
                "download": purl, "variants": {"mp3": purl},
                "author": "Mixkit",
            })
    return out


def mixkit_search(q, kind="video", n=10):
    slug = urllib.parse.quote(q.strip().lower().replace(" ", "-"))
    base = {"video": "free-stock-video", "music": "free-stock-music",
            "sfx": "free-sound-effects"}.get(kind, "free-stock-video")
    for url in (f"https://mixkit.co/{base}/discover/{slug}/",
                f"https://mixkit.co/{base}/{slug}/",
                f"https://mixkit.co/{base}/"):
        try:
            items = _mixkit_scrape(url, kind)
        except Exception:  # noqa: BLE001
            items = []
        if items:
            return items[:n]
    return []


# --------------------------------------------------------------------- check
def check():
    rows = []
    for name, var, url in [
        ("pixabay", "PIXABAY_API_KEY",
         "https://pixabay.com/api/?key={k}&q=test&per_page=3"),
        ("unsplash", "UNSPLASH_ACCESS_KEY", None),
        ("coverr", "COVERR_API_KEY",
         "https://api.coverr.co/videos?query=test&page_size=1&api_key={k}"),
        ("mixkit", None, "https://mixkit.co/free-stock-video/"),
    ]:
        k = key(var) if var else "-"
        if var and not k:
            rows.append((name, "NO KEY", ""))
            continue
        try:
            if name == "unsplash":
                http_json("https://api.unsplash.com/search/photos?query=test&per_page=1",
                          {"Authorization": f"Client-ID {k}"})
            else:
                http(url.format(k=k))
            rows.append((name, "OK", (k[:6] + "..." + k[-4:]) if var else "no key needed"))
        except Exception as e:  # noqa: BLE001
            rows.append((name, f"FAIL {type(e).__name__}: {e}", ""))
    w = max(len(r[0]) for r in rows)
    for name, status, note in rows:
        print(f"{name:<{w}}  {status:<12} {note}")
    return all(r[1] == "OK" for r in rows)


# -------------------------------------------------------------------- search
def fmt_dur(d) -> str:
    """Normalise durations: 12.5 -> '12.5s', 'PT1M35S' -> '1m35s'."""
    if isinstance(d, (int, float)):
        return f"{d:.1f}s"
    s = str(d)
    m = re.match(r"PT(?:(\d+)M)?(?:(\d+(?:\.\d+)?)S)?$", s)
    if m:
        return f"{int(m.group(1) or 0)}m{int(float(m.group(2) or 0))}s"
    return s


def do_search(a):
    kind = a.type
    src = a.source
    srcs = ["pixabay", "unsplash", "coverr", "mixkit"] if src == "all" else [src]
    results = []
    for s in srcs:
        if kind in ("music", "sfx") and s in ("pixabay", "unsplash"):
            continue  # neither library carries audio
        try:
            if s == "pixabay":
                r = pixabay_search(a.query, "video" if kind == "video" else "image",
                                   a.n, a.orientation, a.category)
            elif s == "unsplash":
                r = unsplash_search(a.query, a.n, a.orientation) if kind != "video" else []
            elif s == "coverr":
                r = coverr_search(a.query, kind if kind in ("video", "music") else "video", a.n)
            else:
                r = mixkit_search(a.query, kind if kind in ("video", "music", "sfx") else "video", a.n)
            results += r
        except Exception as e:  # noqa: BLE001
            print(f"[warn] {s}: {type(e).__name__}: {e}", file=sys.stderr)
    if a.json:
        print(json.dumps(results, indent=1, ensure_ascii=False))
        return results
    if not results:
        print("no results")
        return results
    for i, r in enumerate(results, 1):
        res = f'{r.get("width") or "?"}x{r.get("height") or "?"}'
        dur = f' {fmt_dur(r["duration"])}' if r.get("duration") else ""
        print(f'{i:>3}. [{r["source"]}/{r["kind"]}] {r["id"]}  {res}{dur}  {r["title"][:70]}')
        print(f'     {r.get("page")}')
        print(f'     dl: {r.get("download")}')
    print(f"\n{len(results)} result(s). Download with: "
          f'python stock.py download -s <source> --id <id> -o <file>')
    return results


# ------------------------------------------------------------------ download
def do_download(a):
    ref = None
    if a.url:
        out = download(a.url, Path(a.out))
        print(f"saved {out} ({out.stat().st_size/1e6:.2f} MB)")
        return out
    src, kind = a.source, a.kind
    if src == "pixabay":
        res = pixabay_search(a.query or "", "video" if kind == "video" else "image", 3)
        hit = next((r for r in res if str(r["id"]) == str(a.id)), None) or (res[0] if res else None)
        if not hit:
            raise SystemExit("pixabay: no match (resolving an id needs --query)")
        url = hit["variants"].get(a.res) or hit["download"]
    elif src == "unsplash":
        k = key("UNSPLASH_ACCESS_KEY")
        d = http_json(f"https://api.unsplash.com/photos/{a.id}",
                      {"Authorization": f"Client-ID {k}"})
        raw = (d.get("urls") or {}).get("raw") or (d.get("urls") or {}).get("regular")
        if not raw:
            raise SystemExit(f"unsplash: no url for id {a.id}")
        url = raw + ("&" if "?" in raw else "?") + "fm=jpg&q=85&w=2400"
    elif src == "coverr":
        k = key("COVERR_API_KEY")
        ep = "audios" if kind in ("music", "sfx", "audio") else "videos"
        d = http_json(f"https://api.coverr.co/{ep}/{a.id}?api_key={k}")
        v = d.get("video") or d.get("audio") or d
        u = v.get("urls") or {}
        url = (u.get("preview_download") or u.get("preview") or u.get("master_download")
               or v.get("mp4_download") or v.get("mp4")
               or (f'https://cdn.coverr.co/videos/{v.get("base_filename")}/1080p.mp4'
                   if v.get("base_filename") else None))
        if not url:
            raise SystemExit(f"coverr: no download url for {a.id}")
    else:  # mixkit - try the requested variant, then fall back down the ladder
        ref = "https://mixkit.co/"
        ladder = ([a.res] if a.res not in ("large",) else ["1080", "720", "360"])
        url = None
        for res in ladder:
            if kind == "video":
                cand = f"https://assets.mixkit.co/videos/{a.id}/{a.id}-{res}.mp4"
            elif kind == "sfx":
                cand = f"https://assets.mixkit.co/active_storage/sfx/{a.id}/{a.id}-preview.mp3"
            else:
                cand = f"https://assets.mixkit.co/music/{a.id}/{a.id}.mp3"
            try:
                out = download(cand, Path(a.out), referer=ref)
                print(f"saved {out} ({out.stat().st_size/1e6:.2f} MB) from {cand}")
                return out
            except Exception:  # noqa: BLE001
                continue
        raise SystemExit(f"mixkit: every variant failed for id {a.id}")
    out = download(url, Path(a.out), referer=ref)
    print(f"saved {out} ({out.stat().st_size/1e6:.2f} MB) from {url}")
    return out


# --------------------------------------------------------------------- cli
def main():
    ap = argparse.ArgumentParser(description="Unified stock asset CLI (Pixabay/Unsplash/Coverr/Mixkit)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("check", help="verify credentials and reachability")

    s = sub.add_parser("search", help="search one source or all")
    s.add_argument("-q", "--query", required=True)
    s.add_argument("-s", "--source", default="all",
                   choices=["all", "pixabay", "unsplash", "coverr", "mixkit"])
    s.add_argument("-t", "--type", default="image", choices=["image", "video", "music", "sfx"])
    s.add_argument("-n", "--n", type=int, default=8)
    s.add_argument("--orientation", choices=["landscape", "portrait", "squarish"])
    s.add_argument("--category")
    s.add_argument("--json", action="store_true")

    d = sub.add_parser("download", help="download one asset by id (or raw --url)")
    d.add_argument("-s", "--source", choices=["pixabay", "unsplash", "coverr", "mixkit"],
                   default="pixabay")
    d.add_argument("--id")
    d.add_argument("-k", "--kind", default="image", choices=["image", "video", "music", "sfx"])
    d.add_argument("-r", "--res", default="large", help="variant: large/medium/1080/720/360")
    d.add_argument("-q", "--query", help="pixabay needs a query to resolve an id")
    d.add_argument("-o", "--out", required=True)
    d.add_argument("--url")

    a = ap.parse_args()
    if a.cmd == "check":
        sys.exit(0 if check() else 1)
    if a.cmd == "search":
        do_search(a)
    else:
        do_download(a)


if __name__ == "__main__":
    main()