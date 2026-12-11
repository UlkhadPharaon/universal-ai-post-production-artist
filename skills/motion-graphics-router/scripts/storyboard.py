#!/usr/bin/env python
"""
storyboard.py — build an approval sheet from per-shot frames BEFORE any full render.

  python storyboard.py shots.json out.png [--width 480] [--cols 3]

shots.json:
[
  {"id": "S1", "label": "Cold open — city at dawn", "src": "out/s1.mp4", "t": 1.5},
  {"id": "S2", "label": "Product macro",           "src": "out/s2.mp4", "t": 2.0},
  {"id": "S3", "label": "Logo resolve",            "src": "out/s3.mp4", "t": 3.5}
]

Each src may be a video (frame grabbed at t) or a PNG (used as is).
Writes out.png (the contact sheet) and out.html (same sheet, clickable, for the chat).
Exit 0 only if every shot produced a frame — a missing frame fails the gate.
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

W_DEFAULT, COLS = 480, 3
PAD, LABEL_H, BG, FG, MUTED = 24, 46, (18, 18, 22), (240, 240, 245), (150, 150, 160)


def font(size):
    for p in (r"C:\Windows\Fonts\segoeuil.ttf", r"C:\Windows\Fonts\arial.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def grab(src, t, outdir, idx):
    """Return a path to a PNG frame for src at time t (video) or src itself (image)."""
    if src.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
        return src
    dst = os.path.join(outdir, f"shot{idx:02d}.png")
    cmd = ["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", src,
           "-frames:v", "1", dst]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(dst):
        raise RuntimeError(f"frame grab failed for {src} @ {t}: {r.stderr.strip()[:200]}")
    return dst


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    shots_path, out = sys.argv[1], sys.argv[2]
    width = W_DEFAULT
    if "--width" in sys.argv:
        width = int(sys.argv[sys.argv.index("--width") + 1])
    cols = int(sys.argv[sys.argv.index("--cols") + 1]) if "--cols" in sys.argv else COLS

    shots = json.load(open(shots_path, encoding="utf-8"))
    tmp = tempfile.mkdtemp(prefix="sb_")
    cells, missing = [], []

    for i, s in enumerate(shots):
        try:
            p = grab(s["src"], s.get("t", 0), tmp, i)
            im = Image.open(p).convert("RGB")
        except Exception as e:
            missing.append((s.get("id", i), str(e)))
            continue
        h = round(im.height * width / im.width)
        cells.append((s.get("id", f"{i+1}"), s.get("label", ""), im.resize((width, h), Image.LANCZOS)))

    if not cells:
        print("STORYBOARD FAILED: no frames extracted")
        for m in missing:
            print("  missing", m)
        sys.exit(1)

    cw = max(c[2].width for c in cells)
    ch = max(c[2].height for c in cells)
    rows = (len(cells) + cols - 1) // cols
    W = cols * cw + (cols + 1) * PAD
    H = rows * (ch + LABEL_H) + (rows + 1) * PAD
    sheet = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    f_id, f_lab = font(22), font(19)

    for k, (sid, label, im) in enumerate(cells):
        r, c = divmod(k, cols)
        x = PAD + c * (cw + PAD)
        y = PAD + r * (ch + LABEL_H + PAD)
        sheet.paste(im, (x + (cw - im.width) // 2, y))
        d.text((x + 2, y + ch + 6), sid, font=f_id, fill=FG)
        d.text((x + 2 + d.textlength(sid, font=f_id) + 12, y + ch + 10), label, font=f_lab, fill=MUTED)

    sheet.save(out)
    html = out.rsplit(".", 1)[0] + ".html"
    with open(html, "w", encoding="utf-8") as fh:
        fh.write(f'<img src="{os.path.basename(out)}" style="max-width:100%;height:auto">')

    print(f"STORYBOARD {out}  ({len(cells)}/{len(shots)} shots, {sheet.width}x{sheet.height})")
    for m in missing:
        print("  MISSING", m)
    sys.exit(0 if not missing else 1)


if __name__ == "__main__":
    main()