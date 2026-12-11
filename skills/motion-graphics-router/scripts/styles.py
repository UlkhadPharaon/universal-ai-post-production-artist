#!/usr/bin/env python
"""
styles.py — the style matcher. Turns a brief into ranked, VISUAL style directions.

  python styles.py "30s launch film for a coffee brand, warm, premium" --n 4
  python styles.py --list                 # every style, numbered
  python styles.py --cat "Print & Printmaking"
  python styles.py --show 30 28 86        # contact sheet of specific style numbers

Why: naming styles is not enough — the user must SEE them. Every suggestion carries
its poster frame, so the answer is a picture, not an adjective.

Ranks on: category match, `uses` (what the style is for), and keyword overlap with the
brief. Prints a JSON plan on stdout (--json) for the router to consume.
"""
import glob, json, os, re, subprocess, sys, tempfile

LIB = os.path.join(os.path.expanduser("~"),
                   "AppData/Local/hermes/profiles/jordan/libs/lemo-opuscar/styles")
ANIM = os.path.join(os.path.expanduser("~"),
                    "AppData/Local/hermes/profiles/jordan/skills/creative/animate/styles")
STOP = {"a", "the", "for", "of", "and", "with", "in", "to", "my", "that", "this",
        "video", "make", "want", "need", "style", "styles", "look", "like", "some",
        # generic format words: they match a whole category and drown the real signal
        "film", "films", "tape", "animation", "animated", "anim", "short", "clip",
        "second", "seconds", "minute", "minutes", "sec", "s", "30", "60", "15", "10"}


def load():
    out = []
    for d in sorted(glob.glob(LIB + "/*/")):
        j = os.path.join(d, "style.json")
        if not os.path.exists(j):
            continue
        try:
            m = json.load(open(j, encoding="utf-8"))
        except Exception:
            continue
        m["dir"] = d
        m["poster"] = os.path.join(d, "poster.jpg")
        out.append(m)
    return out


def tokens(s):
    return {w for w in re.findall(r"[a-z0-9]{3,}", s.lower()) if w not in STOP}


def score(style, brief, bt):
    s = 0.0
    cat = (style.get("category_en") or "").lower()
    for w in bt:
        if w in cat:
            s += 4
        if w in (style.get("en") or "").lower():
            s += 3
        if w in " ".join(style.get("uses") or []).lower():
            s += 2.5
        if w in (style.get("line") or "").lower():
            s += 0.5
    return s


def subject_bonus(style, bt):
    """The subject noun must actually appear in what the style is FOR or about.
    Without this, 'coffee' matched a sitcom because coffee was in its logline."""
    hay = " ".join(style.get("uses") or []) + " " + (style.get("en") or "")
    return 3.0 if any(w in hay.lower() for w in bt) else 0.0


def sheet(items, out, title, cols=2, cell=620):
    from PIL import Image, ImageDraw, ImageFont
    BG, FG, MUT = (16, 16, 20), (238, 238, 242), (150, 150, 162)
    PAD, CAP = 20, 52

    def f(sz):
        for p in (r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arial.ttf"):
            if os.path.exists(p):
                try:
                    return ImageFont.truetype(p, sz)
                except Exception:
                    pass
        return ImageFont.load_default()

    cells = []
    for lab, p in items:
        if not os.path.exists(p):
            continue
        im = Image.open(p).convert("RGB")
        cells.append((lab, im.resize((cell, round(im.height * cell / im.width)), Image.LANCZOS)))
    if not cells:
        return
    ch = max(c[1].height for c in cells)
    rows = (len(cells) + cols - 1) // cols
    W = cols * cell + (cols + 1) * PAD
    H = 84 + rows * (ch + CAP) + (rows + 1) * PAD
    sh = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(sh)
    d.text((PAD + 4, 24), title, font=f(30), fill=FG)
    d.line([(PAD, 66), (W - PAD, 66)], fill=(46, 46, 56), width=1)
    for k, (lab, im) in enumerate(cells):
        r, c = divmod(k, cols)
        x, y = PAD + c * (cell + PAD), 84 + PAD + r * (ch + CAP + PAD)
        sh.paste(im, (x + (cell - im.width) // 2, y))
        d.text((x + 2, y + ch + 10), lab, font=f(19), fill=MUT)
    sh.save(out)
    print(f"SHEET {out} {sh.width}x{sh.height} ({len(cells)} styles)")


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return
    styles = load()

    if args[0] == "--list":
        for s in styles:
            print(f"{s['num']:>3} · {s['en']:<28} {s.get('category_en','')}")
        return
    if args[0] == "--cat":
        want = args[1].lower()
        for s in styles:
            if want in (s.get("category_en") or "").lower():
                print(f"{s['num']:>3} · {s['en']}")
        return
    if args[0] == "--show":
        items = [(f"{s['num']} · {s['en']}", s["poster"]) for s in styles if s["num"] in args[1:]]
        sheet(items, "style_directions.png", "STYLE DIRECTIONS")
        return

    brief = " ".join(a for a in args if not a.startswith("--") and not a.isdigit())
    bt = tokens(brief)
    n = int(args[args.index("--n") + 1]) if "--n" in args else 4
    ranked = sorted(styles, key=lambda s: -(score(s, brief, bt) + subject_bonus(s, bt)))[:n]

    print(f"BRIEF: {brief}\n")
    for i, s in enumerate(ranked, 1):
        sc = score(s, brief, bt) + subject_bonus(s, bt)
        print(f"{i}. {s['num']} · {s['en']}  [{s.get('category_en','')}]  score {sc:.1f}")
        print(f"   best for: {', '.join(s.get('uses') or []) or '—'}")
        print(f"   {s.get('line','')}")
    print("\nNOTE: this ranking is a keyword first pass. The router (the model) makes the")
    print("      final pick from category + uses + line, then calls --show to render the sheet.")
    if "--json" in args:
        print(json.dumps([{k: s[k] for k in ("num", "en", "category_en", "uses", "poster")}
                          for s in ranked], indent=1))
    if "--sheet" in args:
        items = [(f"{s['num']} · {s['en']}", s["poster"]) for s in ranked]
        sheet(items, "style_directions.png", f"STYLE DIRECTIONS — {brief[:60]}")


if __name__ == "__main__":
    main()