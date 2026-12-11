#!/usr/bin/env python3
"""Generate a single-file HTML overview of every Lemo-Opuscar style.

Usage:
    python style-reference.py [LIB] [OUT]
      LIB  library clone path (default: $LEMO_OPUSCAR or ~/lemo-opuscar)
      OUT  output html path   (default: <LIB>/style-reference.html)

Data source is styles/<slug>/style.json — the only per-style metadata in the
repo. The style folders ship DEMO.md / STYLE.md / style.json only: there are NO
thumbnails or posters in the clone (demos are fetched on demand, never rendered
into the repo). Any visual on the cards is CSS, not an image. Counts are
computed live, so the page stays correct after the library updates.

style.json fields used: num, en, cn, category_en, film, line, uses[], needs[]
(needs contains "image-generation" for the ✦ styles).
"""
import json, os, sys, html

LIB = sys.argv[1] if len(sys.argv) > 1 else os.environ.get(
    "LEMO_OPUSCAR", os.path.expanduser("~/lemo-opuscar"))
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(LIB, "style-reference.html")
STYLES = os.path.join(LIB, "styles")

# category -> (accent, light) for the dark glassmorphism theme
CAT_COLORS = {
    "3D & Miniature":         ("#7C5CFF", "#B79CFF"),
    "Cartoons":               ("#FF5C8A", "#FFA6C1"),
    "Data & Maps":            ("#22D3EE", "#7DE8F5"),
    "Edit & Documentary":     ("#F59E0B", "#FCD34D"),
    "Film & Tape":            ("#A3E635", "#D9F99D"),
    "Games":                  ("#34D399", "#6EE7B7"),
    "Graphic & Type":         ("#F472B6", "#F9A8D4"),
    "Instruments & Evidence": ("#38BDF8", "#93C5FD"),
    "Light & Lines":          ("#E879F9", "#F0ABFC"),
    "Line Diagrams":          ("#2DD4BF", "#5EEAD4"),
    "Painting & Illustration":("#FB7185", "#FDA4AF"),
    "Print & Printmaking":    ("#FBBF24", "#FDE68A"),
    "Screens & Interfaces":   ("#60A5FA", "#93C5FD"),
    "Sketch & Board":         ("#C084FC", "#D8B4FE"),
    "Traditional Crafts":     ("#FB923C", "#FDBA74"),
}
FALLBACK = ("#8899AA", "#AABBCC")


def load():
    rows = []
    for d in sorted(os.listdir(STYLES)):
        p = os.path.join(STYLES, d, "style.json")
        if os.path.isfile(p):
            with open(p, encoding="utf-8") as f:
                rows.append(json.load(f))
    def numkey(r):
        try:
            return int(r.get("num", "999"))
        except ValueError:
            return 999
    rows.sort(key=numkey)
    return rows


def esc(s):
    return html.escape(str(s or ""))


def build(rows):
    cards = []
    for r in rows:
        cat = r.get("category_en", "")
        c1, c2 = CAT_COLORS.get(cat, FALLBACK)
        star = "\u2726" if "image-generation" in r.get("needs", []) else ""
        uses = "".join(f'<span class="use">{esc(u)}</span>' for u in r.get("uses", []))
        cards.append(f'''<article class="card" data-cat="{esc(cat)}" data-slug="{esc(r['slug'])}" style="--c1:{c1};--c2:{c2}">
  <div class="top"><span class="num">{esc(r.get('num',''))}</span><span class="star">{star}</span></div>
  <h3>{esc(r.get('en', r['slug']))}</h3>
  <div class="cn">{esc(r.get('cn',''))}</div>
  <div class="cat">{esc(cat)}</div>
  <div class="film">{esc(r.get('film',''))}</div>
  <p class="line">{esc(r.get('line',''))}</p>
  <div class="uses">{uses}</div>
</article>''')

    cats = sorted(CAT_COLORS.keys())
    chips = "".join(
        f'<button class="chip" data-cat="{esc(c)}"><i style="--c1:{CAT_COLORS[c][0]};--c2:{CAT_COLORS[c][1]}"></i>{esc(c)} <b>{sum(1 for r in rows if r.get("category_en")==c)}</b></button>'
        for c in cats if any(r.get("category_en") == c for r in rows))
    n_star = sum(1 for r in rows if "image-generation" in r.get("needs", []))

    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lemo-Opuscar \u2014 Style Reference</title>
<style>
:root{{--bg:#07080d;--fg:#e8ecf4;--muted:#8b93a7;--border:rgba(255,255,255,.08);--card:rgba(255,255,255,.03);}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:radial-gradient(1200px 600px at 12% -8%,rgba(124,92,255,.18),transparent 60%),radial-gradient(1000px 500px at 95% 0%,rgba(34,211,238,.12),transparent 55%),var(--bg);color:var(--fg);font:15px/1.5 -apple-system,"Segoe UI",Roboto,system-ui,sans-serif;min-height:100vh;padding:32px clamp(16px,4vw,56px) 80px;-webkit-font-smoothing:antialiased}}
header{{max-width:1400px;margin:0 auto 22px}}
.kicker{{font-size:12px;letter-spacing:.28em;text-transform:uppercase;color:var(--muted);margin-bottom:10px}}
h1{{font-size:clamp(30px,5vw,54px);font-weight:800;letter-spacing:-.02em;line-height:1.02;background:linear-gradient(100deg,#fff,#b79cff 55%,#22d3ee);-webkit-background-clip:text;background-clip:text;color:transparent}}
.sub{{color:var(--muted);margin-top:12px;max-width:720px}}
.stats{{display:flex;gap:26px;margin-top:18px;flex-wrap:wrap}}
.stat b{{font-size:24px;font-weight:800;display:block;line-height:1}}
.stat span{{font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.1em}}
.controls{{max-width:1400px;margin:26px auto 18px;display:flex;gap:12px;flex-wrap:wrap;align-items:center;position:sticky;top:0;z-index:20;padding:14px 0;background:linear-gradient(var(--bg) 70%,transparent);backdrop-filter:blur(6px)}}
#search{{flex:1;min-width:220px;background:var(--card);border:1px solid var(--border);color:var(--fg);padding:11px 16px;border-radius:12px;font-size:14px;outline:none}}
#search:focus{{border-color:rgba(124,92,255,.6)}}
.chips{{max-width:1400px;margin:0 auto 26px;display:flex;gap:8px;flex-wrap:wrap}}
.chip{{display:inline-flex;align-items:center;gap:7px;background:var(--card);border:1px solid var(--border);color:var(--muted);padding:7px 13px;border-radius:999px;font-size:12.5px;cursor:pointer;transition:.18s}}
.chip i{{width:9px;height:9px;border-radius:50%;background:linear-gradient(135deg,var(--c1),var(--c2));box-shadow:0 0 8px var(--c1)}}
.chip b{{color:var(--fg);opacity:.55;font-weight:600}}
.chip:hover{{border-color:rgba(255,255,255,.22);color:var(--fg)}}
.chip.active{{background:rgba(124,92,255,.16);border-color:rgba(124,92,255,.55);color:#fff}}
.grid{{max-width:1400px;margin:0 auto;display:grid;grid-template-columns:repeat(auto-fill,minmax(268px,1fr));gap:16px}}
.card{{position:relative;background:linear-gradient(180deg,rgba(255,255,255,.045),rgba(255,255,255,.015));border:1px solid var(--border);border-radius:18px;padding:18px 18px 16px;overflow:hidden;transition:transform .2s,border-color .2s,box-shadow .2s}}
.card::before{{content:"";position:absolute;inset:0 0 auto 0;height:3px;background:linear-gradient(90deg,var(--c1),var(--c2));opacity:.9}}
.card::after{{content:"";position:absolute;width:180px;height:180px;right:-70px;top:-70px;border-radius:50%;background:radial-gradient(circle,var(--c1),transparent 70%);opacity:.10;pointer-events:none}}
.card:hover{{transform:translateY(-3px);border-color:rgba(255,255,255,.2);box-shadow:0 14px 40px -12px var(--c1)}}
.top{{display:flex;justify-content:space-between;align-items:center;margin-bottom:8px}}
.num{{font:700 12px/1 ui-monospace,monospace;color:var(--c1);background:color-mix(in srgb,var(--c1) 14%,transparent);padding:4px 8px;border-radius:7px}}
.star{{color:#ffd34d;font-size:15px;text-shadow:0 0 10px rgba(255,211,77,.6)}}
.card h3{{font-size:17px;font-weight:750;letter-spacing:-.01em;line-height:1.2}}
.cn{{color:var(--muted);font-size:13px;margin-top:2px}}
.cat{{display:inline-block;margin-top:10px;font-size:11px;letter-spacing:.04em;color:var(--c2);border:1px solid color-mix(in srgb,var(--c1) 40%,transparent);padding:2px 9px;border-radius:999px}}
.film{{margin-top:12px;font-size:12.5px;font-weight:650;opacity:.9}}
.film::before{{content:"\u25b8 ";color:var(--c1)}}
.line{{margin-top:6px;font-size:12.5px;color:var(--muted);line-height:1.45}}
.uses{{display:flex;gap:5px;flex-wrap:wrap;margin-top:12px}}
.use{{font-size:10.5px;color:var(--muted);background:rgba(255,255,255,.05);padding:3px 7px;border-radius:6px}}
.empty{{grid-column:1/-1;text-align:center;color:var(--muted);padding:60px}}
footer{{max-width:1400px;margin:40px auto 0;color:var(--muted);font-size:12px;text-align:center;border-top:1px solid var(--border);padding-top:20px}}
</style></head>
<body>
<header>
  <div class="kicker">Lemo-Opuscar \u00b7 Style Library</div>
  <h1>Style Reference</h1>
  <p class="sub">Every film style in the library, one card each \u2014 number, category, demo film, logline and best-fit uses. Filter by category or search. <span style="color:#ffd34d">\u2726</span> = needs an image generator.</p>
  <div class="stats">
    <div class="stat"><b>{len(rows)}</b><span>Styles</span></div>
    <div class="stat"><b>{len(cats)}</b><span>Categories</span></div>
    <div class="stat"><b>{n_star}</b><span>\u2726 Image-gen</span></div>
  </div>
</header>
<div class="controls"><input id="search" placeholder="Search styles, films, uses, \u4e2d\u6587\u2026"></div>
<div class="chips"><button class="chip active" data-cat="*">All <b>{len(rows)}</b></button>{chips}</div>
<div class="grid" id="grid">
{''.join(cards)}
</div>
<footer>Generated from <code>styles/&lt;slug&gt;/style.json</code> \u00b7 {len(rows)} styles \u00b7 Lemo-Opuscar library</footer>
<script>
const grid=document.getElementById('grid'),search=document.getElementById('search');let active='*';
function apply(){{const q=search.value.trim().toLowerCase();let n=0;document.querySelectorAll('.card').forEach(c=>{{const okCat=active==='*'||c.dataset.cat===active;const okQ=!q||c.textContent.toLowerCase().includes(q);const show=okCat&&okQ;c.style.display=show?'':'none';if(show)n++;}});let e=grid.querySelector('.empty');if(!e){{e=document.createElement('div');e.className='empty';grid.appendChild(e);}}e.textContent=n+' style'+(n==1?'':'s');e.style.display=n?'none':'block';}}
document.querySelectorAll('.chip').forEach(ch=>ch.addEventListener('click',()=>{{document.querySelectorAll('.chip').forEach(x=>x.classList.remove('active'));ch.classList.add('active');active=ch.dataset.cat;apply();}}));
search.addEventListener('input',apply);
</script>
</body></html>'''


def main():
    if not os.path.isdir(STYLES):
        sys.exit(f"styles/ not found under {LIB!r} — pass the library clone path as the first arg")
    rows = load()
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(build(rows))
    n_star = sum(1 for r in rows if "image-generation" in r.get("needs", []))
    print(f"{len(rows)} styles, {n_star} image-gen \u2192 {OUT}")


if __name__ == "__main__":
    main()
