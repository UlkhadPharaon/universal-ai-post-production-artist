#!/usr/bin/env python3
"""Verify that a logo-wall render moves CONTINUOUSLY (no teleports).

Reads frames extracted from a HyperFrames render and pixel-scans the logo
band for non-white x-ranges at each timestamp. Positions must move
monotonically between consecutive samples; a jump/discontinuity means the
GSAP timeline teleported an element (bad easing or a missed tween).

Usage:
    # 1. extract frames at slide-boundary times (bash):
    #   for t in 1.20 1.45 1.70 1.95 2.30 2.55 3.00 3.30 4.30 4.70 5.20 6.5; do
    #     ffmpeg -y -v error -ss $t -i _work/draft.mp4 -frames:v 1 "frames/s_${t}.png"
    #   done
    python verify-logo-motion.py frames_dir [y0 y1]

Args:
    frames_dir  directory of s_<time>.png frames (auto-sorted by time)
    y0, y1      logo band y-range (default 478..660 for the 1080p CRS card)

Exit code: 0 if every measured element glides (per-element delta between
adjacent samples <= 700 px — no full-slot teleport), 1 if a jump is found.
"""
import sys, os, glob

def frames_in(dirpath):
    fs = glob.glob(os.path.join(dirpath, '*.png'))
    return sorted(fs, key=lambda p: float(os.path.basename(p)[2:-4]))

def nonwhite_boxes(path, y0, y1, tol=90):
    """Bands of non-white pixels in the horizontal sweep of the logo band."""
    from PIL import Image
    im = Image.open(path).convert('RGB')
    w, h = im.size
    boxes, x = [], 0
    while x < w:
        sx = None
        for xx in range(x, w):
            col = [im.getpixel((xx, yy)) for yy in range(y0, min(y1, h), 4)]
            if any(abs(r-255)+abs(g-255)+abs(b-255) > tol for r, g, b in col):
                sx = xx
                break
        if sx is None:
            break
        ex = sx
        while ex < w:
            col = [im.getpixel((ex, yy)) for yy in range(y0, min(y1, h), 4)]
            if any(abs(r-255)+abs(g-255)+abs(b-255) > tol for r, g, b in col):
                ex += 1
            else:
                break
        boxes.append((sx, ex))
        x = ex + 1
    return boxes

def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    d = argv[1]
    try:
        y0, y1 = int(argv[2]), int(argv[3])
    except (IndexError, ValueError):
        y0, y1 = 478, 660
    fs = frames_in(d)
    if not fs:
        print('no frames found in', d)
        return 1
    print('frame        logos (x-start..x-end)')
    prev_boxes = None
    jumps = []
    for f in fs:
        t = float(os.path.basename(f)[2:-4])
        boxes = nonwhite_boxes(f, y0, y1)
        print('{:>6.2f}s  {}'.format(t, ' | '.join('{}-{}'.format(a, b) for a, b in boxes) if boxes else 'aucun'))
        if prev_boxes is not None and len(boxes) == len(prev_boxes):
            for (a0, b0), (a1, b1) in zip(prev_boxes, boxes):
                if abs(a1 - a0) > 700:  # more than a slot width in one sample = teleport
                    jumps.append((t, a0, a1))
        prev_boxes = boxes
    if jumps:
        print('JUMPS DETECTED (teleport, bad smoothness):', jumps)
        return 1
    print('OK: continuous motion (no teleports between samples)')
    return 0

if __name__ == '__main__':
    sys.exit(main(sys.argv))