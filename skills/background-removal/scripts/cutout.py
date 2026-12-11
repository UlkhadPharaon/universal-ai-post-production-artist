#!/usr/bin/env python3
"""
cutout.py — background removal / subject isolation via rembg (BiRefNet, IS-Net, SAM).

Runs under `uv run --with "rembg[cpu]" python cutout.py ...` so it needs no
global install and no pip.

Modes
-----
auto    (default)  salient subject of the image
subject isolate ONE named region using SAM point/box prompts (see --points/--box)
batch   one output per image in a folder

Output is always a PNG with a real alpha channel. A JSON report is written
next to the outputs so coverage/quality can be checked without opening files.

Examples
--------
  python cutout.py photo.jpg -o out.png
  python cutout.py photo.jpg -o out.png --model birefnet-general --vitmatte
  python cutout.py photo.jpg -o out.png --points 820,410 --points 640,980
  python cutout.py photo.jpg -o out.png --box 500,200,1200,1500
  python cutout.py ./folder -o ./outdir --model birefnet-general --report report.json
"""

import argparse
import json
import os
import sys

from PIL import Image

try:
    from rembg import new_session, remove
except ImportError:  # pragma: no cover
    sys.exit(
        "rembg not importable. Run with: uv run --with \"rembg[cpu]\" python cutout.py ..."
    )

# Models that need an explicit prompt (SAM) vs models that guess the subject.
PROMPT_MODELS = {"sam"}


def parse_point(text):
    x, y = text.replace(" ", "").split(",")
    return [float(x), float(y)]


def build_sam_prompt(points, box):
    marks = []
    for p in points or []:
        marks.append({"type": "point", "label": 1, "data": p})
    if box:
        x1, y1, x2, y2 = box
        marks.append({"type": "rectangle", "data": [x1, y1, x2, y2]})
    return marks


def alpha_stats(img):
    """Fraction of transparent / opaque / soft-edge pixels."""
    if img.mode != "RGBA":
        return {"transparent": 0.0, "opaque": 1.0, "soft_edge": 0.0}
    alpha = img.getchannel("A")
    hist = alpha.histogram()
    total = sum(hist) or 1
    transparent = sum(hist[:10]) / total
    opaque = sum(hist[246:]) / total
    return {
        "transparent": round(transparent, 4),
        "opaque": round(opaque, 4),
        "soft_edge": round(max(0.0, 1.0 - transparent - opaque), 4),
    }


def cutout_one(session, src, dst, args):
    image = Image.open(src)
    image = image.convert("RGBA")

    kwargs = {}
    if args.alpha_matting:
        kwargs["alpha_matting"] = True
        kwargs["alpha_matting_foreground_threshold"] = args.fg_threshold
        kwargs["alpha_matting_background_threshold"] = args.bg_threshold
        kwargs["alpha_matting_erosion_size"] = args.erosion_size
    if args.vitmatte:
        kwargs["matting_algorithm"] = "ViTMatte"
    if args.decontaminate:
        kwargs["decontaminate"] = True
    if args.post_process_mask:
        kwargs["post_process_mask"] = True
    if args.only_mask:
        kwargs["only_mask"] = True

    if args.model in PROMPT_MODELS:
        prompt = build_sam_prompt(args.points, args.box)
        if not prompt:
            raise SystemExit(
                f"--model {args.model} needs --points and/or --box to know which subject to isolate."
            )
        # rembg's SAM session reads "sam_prompt" (NOT "extras", which the CLI
        # spreads into remove() kwargs and which SAM ignores).
        kwargs["sam_prompt"] = prompt

    out = remove(image, session=session, **kwargs)
    if out.mode != "RGBA":
        out = out.convert("RGBA")
    out.save(dst)

    stats = alpha_stats(out)
    if stats["opaque"] < 0.02:
        raise RuntimeError(
            "mask is empty (opaque < 2%). Wrong point/box coordinates, or the "
            "model found no subject. Check the prompt points against the image."
        )
    return {
        "file": os.path.basename(src),
        "out": os.path.basename(dst),
        "size": list(out.size),
        **stats,
    }


def main():
    ap = argparse.ArgumentParser(description="rembg background removal / subject isolation")
    ap.add_argument("input", help="image file or folder")
    ap.add_argument("-o", "--out", required=True, help="output PNG file or folder")
    ap.add_argument(
        "-m",
        "--model",
        default="birefnet-general",
        help="birefnet-general (best all-round) | birefnet-general-lite (fast) | "
        "birefnet-portrait (people) | isnet-general-use (legacy, fast) | sam (prompted)",
    )
    ap.add_argument("--points", action="append", help="SAM foreground point 'x,y' (repeatable)")
    ap.add_argument("--box", type=float, nargs=4, help="SAM box x1,y1,x2,y2")
    ap.add_argument("-a", "--alpha-matting", action="store_true", help="alpha matting trimap")
    ap.add_argument("--fg-threshold", type=int, default=240)
    ap.add_argument("--bg-threshold", type=int, default=10)
    ap.add_argument("--erosion-size", type=int, default=10)
    ap.add_argument("-vm", "--vitmatte", action="store_true", help="refine edges with ViTMatte")
    ap.add_argument("-dc", "--decontaminate", action="store_true", help="remove colour fringing")
    ap.add_argument("-ppm", "--post-process-mask", action="store_true")
    ap.add_argument("-om", "--only-mask", action="store_true")
    ap.add_argument("--report", help="write a JSON report of every cutout")
    ap.add_argument("--bgcolor", type=int, nargs=4, help="R G B A background instead of alpha")
    args = ap.parse_args()

    args.points = [parse_point(p) for p in (args.points or [])]

    if os.path.isdir(args.input):
        os.makedirs(args.out, exist_ok=True)
        files = [
            os.path.join(args.input, f)
            for f in sorted(os.listdir(args.input))
            if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".bmp"))
        ]
        out_paths = [
            os.path.join(args.out, os.path.splitext(os.path.basename(f))[0] + ".png")
            for f in files
        ]
    else:
        files = [args.input]
        out_paths = [args.out]

    session = new_session(args.model)
    report = []
    for src, dst in zip(files, out_paths):
        try:
            entry = cutout_one(session, src, dst, args)
            entry["status"] = "ok"
            print(f"OK   {entry['file']} -> {dst}  alpha transparent={entry['transparent']}")
        except Exception as exc:  # keep the batch going
            entry = {"file": os.path.basename(src), "status": "error", "error": str(exc)}
            print(f"FAIL {entry['file']}: {exc}", file=sys.stderr)
        report.append(entry)

    if args.report:
        os.makedirs(os.path.dirname(os.path.abspath(args.report)), exist_ok=True)
        with open(args.report, "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=1, ensure_ascii=False)
        print(f"report -> {args.report}")

    ok = sum(1 for r in report if r.get("status") == "ok")
    print(f"done: {ok}/{len(report)} cutouts")
    return 0 if ok == len(report) else 1


if __name__ == "__main__":
    sys.exit(main())
