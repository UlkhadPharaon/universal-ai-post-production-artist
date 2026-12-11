#!/usr/bin/env python3
"""Measure per-slot visible-logo bounding boxes in a partner-logo card frame.

Why: shared `.slot img{max-width;max-height}` caps bound the CANVAS, not the
artwork — padded `contain` canvases make visible size << cap. This probe reports
the true on-screen artwork size per slot so you can prove "logo X is smaller
than the others" and verify an enlargement.

Usage:
  python measure-logo-row.py <frame.png> [--slots 216,464,712,960,1208,1456,1704]
                              [--y 430,660] [--hw 165] [--white 240]

Timing: sample a REST frame (after travel end AND after any pulse/stagger;
here t=7, the 5.3-6.6s pulse must be over).

Pitfalls baked in:
  - Window EACH slot separately; global column-run detection splits multi-part
    logos (dots vs text, flame vs wordmark, flag stripes) into bogus runs.
  - Size the window to EXCLUDE the neighbor logos' artwork (a red square edge
    inflated CRS's width by 20px in one session).
  - Compare before/after with IDENTICAL windows and frame time.
"""
import argparse
from PIL import Image
import numpy as np


def measure(path, slots, y0, y1, hw, white):
    a = np.array(Image.open(path).convert('RGB')).astype(int)
    H, W = a.shape[:2]
    results = []
    for i, cx in enumerate(slots):
        x0, x1 = max(0, cx - hw), min(W, cx + hw)
        win = a[y0:y1, x0:x1]
        mask = ~((win[:, :, 0] > white) & (win[:, :, 1] > white) & (win[:, :, 2] > white))
        ys, xs = np.where(mask)
        if len(ys) == 0:
            results.append((i, cx, 0, 0))
            continue
        w = xs.max() - xs.min() + 1
        h = ys.max() - ys.min() + 1
        results.append((i, cx, w, h))
    return results


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('frame')
    p.add_argument('--slots', default='216,464,712,960,1208,1456,1704')
    p.add_argument('--y', default='430,660')
    p.add_argument('--hw', type=int, default=165)
    p.add_argument('--white', type=int, default=240)
    a = p.parse_args()
    slots = [int(x) for x in a.slots.split(',')]
    y0, y1 = (int(x) for x in a.y.split(','))
    for i, cx, w, h in measure(a.frame, slots, y0, y1, a.hw, a.white):
        print(f'slot{i} center={cx} visible w={w} H={h}')
