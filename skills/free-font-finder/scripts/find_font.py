#!/usr/bin/env python3
"""find_font.py - search & download free fonts from 5 libraries.

Sources (verified 2026-11-24):
  fontshare  api.fontshare.com/v2/fonts        direct TTF/WOFF2, 100 free fonts
  uncut      uncut.wtf/fonts.json (UA=curl)    metadata + external/zip links
  fontesk    fontesk.com (needs cookie jar)     zip downloads, category+search
  openfoundry open-foundry.com/fonts/<slug>     external "Get Font" links
  freefaces  freefaces.gallery/typefaces/<s>    hub -> Google Fonts

Usage:
  python find_font.py search "condensed display" --limit 8
  python find_font.py search "serif" --source fontshare --json
  python find_font.py get kihim --dest ./fonts
  python find_font.py get "https://fontesk.com/download/168076/" --dest ./fonts
  python find_font.py inspect ./fonts/ActhireyDemo.ttf
  python find_font.py sources
"""
import argparse, json, os, re, subprocess, sys, zipfile, io

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
UA_CURL = "curl/8.0"     # uncut.wtf 454s browser UAs; curl UA gets 200
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, ".cache")
JAR = os.path.join(CACHE, "fontesk_cookies.txt")


def sh(args, binary=False):
    r = subprocess.run(args, capture_output=True)
    if binary:
        return r.stdout
    return r.stdout.decode("utf-8", "replace")


def curl(url, binary=False, referer=None, usejar=False, ua=None):
    cmd = ["curl", "-sL", "--compressed", "-A", ua or UA, "--max-time", "60"]
    if referer:
        cmd += ["-e", referer]
    if usejar:
        os.makedirs(CACHE, exist_ok=True)
        cmd += ["-c", JAR, "-b", JAR]
    cmd.append(url)
    return sh(cmd, binary)


def get_json(url, ua=None):
    try:
        return json.loads(curl(url, ua=ua))
    except Exception:
        return None


# ---------------------------------------------------------------- fontshare
def fontshare_all():
    """Page the free API. It caps at 100 fonts; offset is the real param."""
    out, seen = [], set()
    for off in range(0, 1000, 100):
        d = get_json(f"https://api.fontshare.com/v2/fonts?limit=100&offset={off}")
        if not d or not d.get("fonts"):
            break
        for f in d["fonts"]:
            if f["slug"] not in seen:
                seen.add(f["slug"])
                out.append(f)
        if not d.get("has_more"):
            break
    return out


def fontshare_get(slug, dest, variable_only=False):
    """Detail endpoint needs the UUID, not the slug, and wraps in {"font": ...}."""
    listing = fontshare_all()
    match = next((f for f in listing if f["slug"] == slug), None)
    if not match:
        return None
    d = get_json(f"https://api.fontshare.com/v2/fonts/{match['id']}")
    f = (d or {}).get("font") or match
    os.makedirs(dest, exist_ok=True)
    files = []
    for s in f.get("styles", []):
        is_var = bool(s.get("is_variable"))
        if variable_only and not is_var:
            continue
        url = "https:" + s["file"] if s["file"].startswith("//") else s["file"]
        for ext in ("ttf", "woff2"):
            data = curl(url + "." + ext, binary=True)
            if data[:4] in (b"wOF2", b"wOFF", b"\x00\x01\x00\x00", b"OTTO", b"ttcf"):
                label = s["weight"]["label"].replace(" ", "")
                name = f"{f['slug']}-{label}.{ext}"
                p = os.path.join(dest, name)
                open(p, "wb").write(data)
                files.append(p)
                break
    return files


# ---------------------------------------------------------------- uncut.wtf
def uncut_all():
    d = get_json("https://uncut.wtf/fonts.json", ua=UA_CURL)
    if not d:
        return []
    out = []
    for cat, v in d.get("categories", {}).items():
        for f in v["fonts"]:
            f["category"] = cat
            f["source"] = "uncut"
            out.append(f)
    return out


# ---------------------------------------------------------------- fontesk
FONT_LINK = re.compile(r'href="(https://fontesk\.com/[a-z0-9\-]+-font/)"')


def fontesk_listing(url, max_pages=6):
    """Listing is paginated: /fonts/, /font/<cat>/, /font/<cat>/page/N/."""
    seen = set()
    pages = [url.rstrip("/") + "/"]
    m = re.match(r"(.*/font/[^/]+)", url.rstrip("/"))
    if m:
        base = m.group(1)
        pages += [f"{base}/page/{n}/" for n in range(2, max_pages + 1)]
    else:
        pages += [f"{url.rstrip('/')}/page/{n}/" for n in range(2, max_pages + 1)]
    for p in pages:
        h = curl(p, referer="https://fontesk.com/", usejar=True)
        found = FONT_LINK.findall(h)
        if not found:
            break
        seen.update(found)
    return sorted(seen)


def fontesk_download(url, dest):
    """GET /download/<id>/ with a cookie jar returns application/zip."""
    os.makedirs(dest, exist_ok=True)
    data = curl(url, binary=True, referer="https://fontesk.com/", usejar=True)
    if data[:2] != b"PK":
        return None, "not a zip (%.0f bytes, head=%r)" % (len(data), data[:40])
    z = zipfile.ZipFile(io.BytesIO(data))
    out = []
    for n in z.namelist():
        if n.lower().endswith((".ttf", ".otf", ".woff2", ".woff")):
            p = os.path.join(dest, os.path.basename(n))
            open(p, "wb").write(z.read(n))
            out.append(p)
    return out, None


# ---------------------------------------------------------------- hub sites
def openfoundry_list():
    h = curl("https://open-foundry.com/")
    return sorted(set(re.findall(r'href="(/fonts/[a-z0-9\-]+)"', h)))


def freefaces_list():
    h = curl("https://freefaces.gallery/")
    return sorted(set(re.findall(r'href="(/typefaces/[a-z0-9\-]+)"', h)))


# ---------------------------------------------------------------- inspect
def inspect(path):
    from fontTools.ttLib import TTFont
    f = TTFont(path, fontNumber=0)
    n = f["name"]
    def nm(i):
        return n.getDebugName(i) or n.getDebugName(i + 16) or ""
    os2 = f["OS/2"] if "OS/2" in f else None
    head = f["head"]
    fam = nm(1)
    full = nm(4)
    ps = nm(6)
    glyphs = f["maxp"].numGlyphs
    # A usable font needs a real family AND a real PostScript name.
    # fontTools returns the literal string "false" when the name ID is absent —
    # several fontshare static instances ship full='false' while family is fine.
    bad_name = (not fam) or fam.strip().lower() in ("false", "none", "null")
    bad_ps = (not ps) or ps.strip().lower() in ("false", "none", "null")
    return {
        "file": os.path.basename(path),
        "family": fam, "subfamily": nm(2), "full": full,
        "postscript_name": ps,
        "version": nm(5), "designer": nm(9), "license": nm(13),
        "glyphs": glyphs,
        "weight_class": os2.usWeightClass if os2 else None,
        "width_class": os2.usWidthClass if os2 else None,
        "italic": bool(head.macStyle & 2),
        "variable_axes": [ (a.axisTag, a.minValue, a.defaultValue, a.maxValue)
                           for a in f["fvar"].axes ] if "fvar" in f else [],
        "color": "COLR" if "COLR" in f else ("SVG " if "SVG " in f else None),
        "usable": (not bad_name) and (not bad_ps) and glyphs >= 200,
        "warning": (("broken name table (family=%r, postscript=%r) - upstream file is malformed" % (fam, ps))
                    if (bad_name or bad_ps) else
                    ("only %d glyphs - demo/subset, not a full family" % glyphs if glyphs < 200 else None)),
    }


# ---------------------------------------------------------------- search
def search(q, sources, limit):
    ql = q.lower()
    words = [w for w in re.split(r"[^a-z0-9]+", ql) if w]
    res = []
    if "fontshare" in sources:
        for f in fontshare_all():
            hay = " ".join(str(x) for x in [
                f["name"], f["slug"], f.get("category") or "",
                " ".join(str(t) for t in (f.get("font_tags") or [])),
                str(f.get("publisher") or ""),
                " ".join(s["weight"]["label"] for s in f.get("styles", []))]).lower()
            score = sum(hay.count(w) for w in words)
            if score:
                res.append({"score": score, "source": "fontshare", "name": f["name"],
                            "slug": f["slug"], "category": f.get("category"),
                            "styles": len(f.get("styles", [])),
                            "tags": f.get("font_tags"), "license": f.get("license_type"),
                            "get": f"fontshare:{f['slug']}"})
    if "uncut" in sources:
        for f in uncut_all():
            hay = " ".join([f["name"], f["slug"], f["category"],
                            " ".join(a["name"] for a in f.get("authors", []))]).lower()
            score = sum(hay.count(w) for w in words)
            if score:
                res.append({"score": score, "source": "uncut", "name": f["name"],
                            "slug": f["slug"], "category": f["category"],
                            "authors": [a["name"] for a in f.get("authors", [])],
                            "link": f.get("dl"), "get": f.get("dl")})
    if "fontesk" in sources:
        # Search the site's own search + category pages, not just page 1 of /fonts/.
        cats = [w for w in words if w in
                ("sans", "serif", "slab", "script", "display", "handwritten", "handwriting")]
        pages = fontesk_listing("https://fontesk.com/fonts/")
        for c in cats:
            pages += fontesk_listing(f"https://fontesk.com/font/{c}/", max_pages=3)
        h = curl("https://fontesk.com/?s=" + "+".join(words), referer="https://fontesk.com/", usejar=True)
        pages += FONT_LINK.findall(h)
        for p in sorted(set(pages)):
            slug = p.rstrip("/").split("/")[-1].replace("-font", "")
            hay = (slug + " " + p).lower()
            score = sum(hay.count(w) for w in words)
            if score:
                res.append({"score": score, "source": "fontesk", "name": slug.replace("-", " ").title(),
                            "slug": slug, "page": p,
                            "get": "fontesk-page:" + p})
    if "openfoundry" in sources:
        for p in openfoundry_list():
            score = sum(p.lower().count(w) for w in words)
            if score:
                res.append({"score": score, "source": "openfoundry", "name": p.split("/")[-1],
                            "slug": p.split("/")[-1], "page": "https://open-foundry.com" + p,
                            "get": "https://open-foundry.com" + p})
    if "freefaces" in sources:
        for p in freefaces_list():
            score = sum(p.lower().count(w) for w in words)
            if score:
                res.append({"score": score, "source": "freefaces", "name": p.split("/")[-1],
                            "slug": p.split("/")[-1],
                            "page": "https://freefaces.gallery" + p,
                            "get": "https://freefaces.gallery" + p})
    res.sort(key=lambda r: -r["score"])
    return res[:limit]


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--source", default="fontshare,uncut,fontesk,openfoundry,freefaces")
    s.add_argument("--limit", type=int, default=10)
    s.add_argument("--json", action="store_true")

    g = sub.add_parser("get")
    g.add_argument("target")
    g.add_argument("--dest", default="./fonts")
    g.add_argument("--variable", action="store_true",
                   help="fontshare: fetch only the variable TTF (statics ship broken name tables)")

    i = sub.add_parser("inspect")
    i.add_argument("file")

    sub.add_parser("sources")

    a = ap.parse_args()

    if a.cmd == "sources":
        print(json.dumps({
            "fontshare": "API direct, 100 free fonts, TTF/WOFF2, no key",
            "uncut": "fonts.json (UA must be curl/8.0), 163 fonts, external links",
            "fontesk": "cookie jar required, /download/<id>/ -> zip",
            "openfoundry": "curated, external Get Font links (GitHub/designer)",
            "freefaces": "hub, redirects to Google Fonts",
        }, indent=1))
        return

    if a.cmd == "search":
        srcs = [x.strip() for x in a.source.split(",") if x.strip()]
        r = search(a.query, srcs, a.limit)
        if a.json:
            print(json.dumps(r, indent=1))
        else:
            for x in r:
                print(f"[{x['score']:>2}] {x['source']:<11} {x['name'][:34]:<34} "
                      f"{str(x.get('category') or '')[:18]:<18} {x.get('get','')[:60]}")
        return

    if a.cmd == "get":
        t, dest = a.target, a.dest
        if t.startswith("fontshare:"):
            files = fontshare_get(t.split(":", 1)[1], dest, variable_only=a.variable)
            print(json.dumps({"ok": bool(files), "files": files}, indent=1))
        elif "fontesk.com/download/" in t:
            files, err = fontesk_download(t, dest)
            print(json.dumps({"ok": bool(files), "files": files, "error": err}, indent=1))
        elif t.startswith("http"):
            os.makedirs(dest, exist_ok=True)
            data = curl(t, binary=True)
            p = os.path.join(dest, os.path.basename(t.split("?")[0]) or "font.ttf")
            open(p, "wb").write(data)
            print(json.dumps({"ok": True, "files": [p], "bytes": len(data)}, indent=1))
        else:
            print("Cannot auto-download this target; open the page:", t)
        return

    if a.cmd == "inspect":
        print(json.dumps(inspect(a.file), indent=1))
        return


if __name__ == "__main__":
    main()