#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Frame QC: white-clip fraction + ASCII thumbnail per PNG.

Usage:  python3 frame-whiteclip.py [--cols N] [--rows N] [--no-ascii] a.png b.png ...

Map-scene rule of thumb: clipped-white (all channels > 235) must stay <= 0.3%.
Higher on a 3D-map frame = particle/bloom regression (white veil). Title/outro
frames with big white type legitimately read higher — judge those by eye.
Exit code: 0 always (report only); returns 2 if a map frame exceeds the cap
when --cap is given (e.g. --cap 0.3).
"""
import argparse
import sys

try:
    from PIL import Image
except ImportError:
    sys.exit("PIL required: pip install pillow")

try:
    import numpy as np
    HAVE_NP = True
except ImportError:
    HAVE_NP = False

CHARS = " .:-=+*#%@"


def stats(path):
    im = Image.open(path).convert("RGB")
    if HAVE_NP:
        a = np.asarray(im).astype("int32")
        white = ((a[:, :, 0] > 235) & (a[:, :, 1] > 235) & (a[:, :, 2] > 235)).mean() * 100
        mean = a.mean()
    else:
        px = list(im.getdata())
        white = sum(1 for r, g, b in px if r > 235 and g > 235 and b > 235) / len(px) * 100
        mean = sum(sum(p) / 3 for p in px) / len(px)
    return white, mean


def ascii_thumb(path, cols, rows):
    small = Image.open(path).convert("L").resize((cols, rows), Image.LANCZOS)
    try:
        px = list(small.get_flattened_data())
    except (AttributeError, DeprecationWarning):
        px = list(small.getdata())
    return ["".join(CHARS[min(9, v * 10 // 256)] for v in px[y * cols:(y + 1) * cols]) for y in range(rows)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--cols", type=int, default=96)
    ap.add_argument("--rows", type=int, default=36)
    ap.add_argument("--no-ascii", action="store_true")
    ap.add_argument("--cap", type=float, default=None,
                    help="fail (exit 2) if any frame exceeds this white-clip %%")
    args = ap.parse_args()
    bad = []
    for f in args.files:
        white, mean = stats(f)
        flag = ""
        if args.cap is not None and white > args.cap:
            flag = "  <-- OVER CAP"
            bad.append(f)
        print(f"{f}: blanc_clip={white:.2f}%  moyenne={mean:.1f}{flag}")
        if not args.no_ascii:
            print("\n".join(ascii_thumb(f, args.cols, args.rows)))
            print()
    return 2 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
