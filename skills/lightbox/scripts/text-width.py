"""Measure a line of Lightbox display type before guessing its size.

Usage: python text-width.py "WORD" 160 [Inter] [-0.05]
Prints the pixel width of the line as the browser will lay it out; behind-the-head
words stay under ~1000 px (92% of the 1080 canvas), scene lines under ~960 px.
"""
import os
import sys

from fontTools.ttLib import TTFont

FONTS = {
    "Inter": "assets/fonts/Inter-Var.woff2",            # bigWord default
    "InterTight": "assets/fonts/InterTight-Var.woff2",  # bd / md / labels
    "ISerif": "assets/fonts/InstrumentSerif-Regular.woff2",
    "Playfair": "assets/fonts/PlayfairDisplay-Var.woff2",
}


def main():
    args = sys.argv[1:]
    word = args[0]
    size = float(args[1]) if len(args) > 1 else 160.0
    fam = args[2] if len(args) > 2 else "Inter"
    track = float(args[3]) if len(args) > 3 else -0.05
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), FONTS[fam])
    f = TTFont(p)
    upm = f["head"].unitsPerEm
    hmtx, cmap = f["hmtx"], f.getBestCmap()
    adv = sum(hmtx[cmap[ord(ch)]][0] for ch in word if ord(ch) in cmap)
    w = (adv / upm + track * len(word)) * size
    print(f"{word} at {size:g}px {fam} (track {track}em): {w:.0f} px"
          + (f"   too wide — {size * 1000 / w:.0f}px fits 1000" if w > 1000 else "   fits"))


if __name__ == "__main__":
    main()
