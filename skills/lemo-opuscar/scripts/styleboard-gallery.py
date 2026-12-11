#!/usr/bin/env python3
"""Generate a single-file VISUAL gallery of every Lemo-Opuscar style from the
MR-STYLE-LAB styleboard (real reference frame per style).

Usage:
    python styleboard-gallery.py [STYLEBOARD_DIR] [OUT]
      STYLEBOARD_DIR  folder holding catalog.json + img/<slug>_0.jpg
                      (default: the MR-STYLE-LAB styleboard on F:)
      OUT             output html (default: <STYLEBOARD_DIR>/style-gallery.html)

Data: catalog.json (slug, num, en, cn, cat_en, film, line, uses) + one image
per style at img/<slug>_0.jpg. Images are referenced relatively, so the page
works offline straight from the styleboard folder. Counts are computed live.
"""
import json, os, sys, html

DEFAULT_SB = r"F:\AI-POST-PRODUCTION-LAB\05_PRODUCTION_SYSTEM\MR-STYLE-LAB\lib\styleboard"
SB = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LEMO_STYLEBOARD", DEFAULT_SB)
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(SB, "style-gallery.html")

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


def esc(s):
    return html.escape(str(s or ""))


def load():
    with open(os.path.join(SB, "catalog.json"), encoding="utf-8") as f:
        rows = json.load(f)
    rows.sort(key=lambda c: (c.get("cat_en", ""), c.get("num", "999")))
    return rows


def build(rows):
    cards = []
    for c in rows:
        cat = c.get("cat_en", "")
        c1, c2 = CAT_COLORS.get(cat, FALLBACK)
        uses = "".join(f'<span class="use">{esc(u)}</span>' for u in c.get("uses", []))
        cards.append(f'''<article class="card" data-cat="{esc(cat)}" style="--c1:{c1};--c2:{c2}">
  <div class="thumb"><img loading="lazy" src="img/{esc(c['slug'])}_0.jpg" alt="{esc(c.get('en',''))}"><span class="num">{esc(c.get('num',''))}</span></div>
  <div class="body">
    <h3>{esc(c.get('en', c['slug']))}</h3>
    <div class="cn">{esc(c.get('cn',''))}</div>
    <div class="cat">{esc(cat)}</div>
    <div class="film">{esc(c.get('film',''))}</div>
    <p class="line">{esc(c.get('line',''))}</p>
    <div class="uses">{uses}</div>
  </div>
</article>''')

    cats = sorted(CAT_COLORS.keys())
    chips = "".join(
        f'<button class="chip" data-cat="{esc(k)}"><i style="--c1:{CAT_COLORS[k][0]};--c2:{CAT_COLORS[k][1]}"></i>{esc(k)} <b>{sum(1 for r in rows if r.get("cat_en")==k)}</b></button>'
        for k in cats if any(r.get("cat_en") == k for r in rows))
    n_img = len(os.listdir(os.path.join(SB, "img"))) if os.path.isdir(os.path.join(SB, "img")) else 0

    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lemo-Opuscar \u2014 Visual Style Gallery</title>
<style>
:root{{--bg:#07080d;--fg:#e8ecf4;--muted:#8b93a7;--border:rgba(255,255,255,.08);--card:rgba(255,255,255,.03)}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:radial-gradient(1200px 600px at 12% -8%,rgba(124,92,255,.18),transparent 60%),radial-gradient(1000px 500px at 95% 0%,rgba(34,211,238,.12),transparent 55%),var(--bg);color:var(--fg);font:15px/1.5 -apple-system,"Segoe UI",Roboto,system-ui,sans-serif;min-height:100vh;padding:32px clamp(16px,4vw,56px) 80px;-webkit-font-smoothing:antialiased}}
header{{max-width:1500px;margin:0 auto 20px}}
.kicker{{font-size:12px;letter-spacing:.28em;text-transform:uppercase;color:var(--muted);margin-bottom:10px}}
h1{{font-size:clamp(30px,5vw,52px);font-weight:800;letter-spacing:-.02em;line-height:1.02;background:linear-gradient(100deg,#fff,#b79cff 55%,#22d3ee);-webkit-background-clip:text;background-clip:text;color:transparent}}
.sub{{color:var(--muted);margin-top:12px;max-width:760px}}
.stats{{display:flex;gap:26px;margin-top:18px;flex-wrap:wrap}}
.stat b{{font-size:24px;font-weight:800;display:block;line-height:1}}
.stat span{{font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.1em}}
.controls{{max-width:1500px;margin:26px auto 16px;display:flex;gap:12px;flex-wrap:wrap;align-items:center;position:sticky;top:0;z-index:20;padding:14px 0;background:linear-gradient(var(--bg) 70%,transparent);backdrop-filter:blur(6px)}}
#search{{flex:1;min-width:220px;background:var(--card);border:1px solid var(--border);color:var(--fg);padding:11px 16px;border-radius:12px;font-size:14px;outline:none}}
#search:focus{{border-color:rgba(124,92,255,.6)}}
.chips{{max-width:1500px;margin:0 auto 26px;display:flex;gap:8px;flex-wrap:wrap}}
.chip{{display:inline-flex;align-items:center;gap:7px;background:var(--card);border:1px solid var(--border);color:var(--muted);padding:7px 13px;border-radius:999px;font-size:12.5px;cursor:pointer;transition:.18s}}
.chip i{{width:9px;height:9px;border-radius:50%;background:linear-gradient(135deg,var(--c1),var(--c2));box-shadow:0 0 8px var(--c1)}}
.chip b{{color:var(--fg);opacity:.55;font-weight:600}}
.chip:hover{{border-color:rgba(255,255,255,.22);color:var(--fg)}}
.chip.active{{background:rgba(124,92,255,.16);border-color:rgba(124,92,255,.55);color:#fff}}
.grid{{max-width:1500px;margin:0 auto;display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px}}
.card{{background:linear-gradient(180deg,rgba(255,255,255,.045),rgba(255,255,255,.015));border:1px solid var(--border);border-radius:18px;overflow:hidden;transition:transform .2s,border-color .2s,box-shadow .2s;display:flex;flex-direction:column}}
.card:hover{{transform:translateY(-3px);border-color:rgba(255,255,255,.2);box-shadow:0 16px 44px -14px var(--c1)}}
.thumb{{position:relative;aspect-ratio:16/9;overflow:hidden;background:#111}}
.thumb img{{width:100%;height:100%;object-fit:cover;display:block;transition:transform .4s}}
.card:hover .thumb img{{transform:scale(1.05)}}
.thumb .num{{position:absolute;top:10px;left:10px;font:700 12px/1 ui-monospace,monospace;color:#fff;background:rgba(0,0,0,.55);backdrop-filter:blur(4px);padding:5px 9px;border-radius:7px;border:1px solid rgba(255,255,255,.15)}}
.body{{padding:15px 16px 16px;display:flex;flex-direction:column;flex:1}}
.body h3{{font-size:17px;font-weight:750;letter-spacing:-.01em;line-height:1.2}}
.cn{{color:var(--muted);font-size:13px;margin-top:2px}}
.cat{{align-self:flex-start;margin-top:10px;font-size:11px;letter-spacing:.04em;color:var(--c2);border:1px solid color-mix(in srgb,var(--c1) 40%,transparent);padding:2px 9px;border-radius:999px}}
.film{{margin-top:11px;font-size:12.5px;font-weight:650;opacity:.9}}
.film::before{{content:"\u25b8 ";color:var(--c1)}}
.line{{margin-top:6px;font-size:12.5px;color:var(--muted);line-height:1.45;flex:1}}
.uses{{display:flex;gap:5px;flex-wrap:wrap;margin-top:12px}}
.use{{font-size:10.5px;color:var(--muted);background:rgba(255,255,255,.05);padding:3px 7px;border-radius:6px}}
.empty{{grid-column:1/-1;text-align:center;color:var(--muted);padding:60px}}
footer{{max-width:1500px;margin:40px auto 0;color:var(--muted);font-size:12px;text-align:center;border-top:1px solid var(--border);padding-top:20px}}
</style></head><body>
<header>
 <div class="kicker">Lemo-Opuscar \u00b7 Styleboard</div>
 <h1>Visual Style Gallery</h1>
 <p class="sub">Every film style with its reference frame \u2014 see what each one actually looks like. Filter by category or search by name, film, use or \u4e2d\u6587.</p>
 <div class="stats"><div class="stat"><b>{len(rows)}</b><span>Styles</span></div><div class="stat"><b>{len(cats)}</b><span>Categories</span></div><div class="stat"><b>{n_img}</b><span>Ref images</span></div></div>
</header>
<div class="controls"><input id="search" placeholder="Search styles, films, uses, \u4e2d\u6587\u2026"></div>
<div class="chips"><button class="chip active" data-cat="*">All <b>{len(rows)}</b></button>{chips}</div>
<div class="grid" id="grid">{''.join(cards)}</div>
<footer>Images: <code>img/&lt;slug&gt;_0.jpg</code> \u00b7 data: <code>catalog.json</code> \u00b7 Lemo-Opuscar styleboard</footer>
<script>
const grid=document.getElementById('grid'),search=document.getElementById('search');let active='*';
function apply(){{const q=search.value.trim().toLowerCase();let n=0;document.querySelectorAll('.card').forEach(c=>{{const okCat=active==='*'||c.dataset.cat===active;const okQ=!q||c.textContent.toLowerCase().includes(q);const s=okCat&&okQ;c.style.display=s?'':'none';if(s)n++;}});let e=grid.querySelector('.empty');if(!e){{e=document.createElement('div');e.className='empty';grid.appendChild(e);}}e.textContent=n+' style'+(n==1?'':'s');e.style.display=n?'none':'block';}}
document.querySelectorAll('.chip').forEach(ch=>ch.addEventListener('click',()=>{{document.querySelectorAll('.chip').forEach(x=>x.classList.remove('active'));ch.classList.add('active');active=ch.dataset.cat;apply();}}));
search.addEventListener('input',apply);
</script></body></html>'''


def main():
    if not os.path.isfile(os.path.join(SB, "catalog.json")):
        sys.exit(f"catalog.json not found under {SB!r} — pass the styleboard dir as the first arg")
    rows = load()
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(build(rows))
    print(f"{len(rows)} styles -> {OUT}")


if __name__ == "__main__":
    main()
