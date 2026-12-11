#!/usr/bin/env python3
"""Motion measurement battery for style reverse-engineering.

Probes (pure stdlib + Pillow; ffmpeg on PATH):
  spans   Classify transition zones from a style_lab measure run (frame-metrics.csv +
          shot-timeline.json): 1-frame spike = hard cut; 3-5f = fast ramp; >5f = animated.
          Blur-masked swaps can hide inside spikes - confirm suspicious zones with `sharp`.
  strips  Labeled montage of selected frames: read stagger, settle, easing, overshoot,
          slide direction, reveal granularity.
  ghost   Blend + amplified-diff sheet for a frame pair: global edge doubling = camera
          drift/push-in; localized diff = element motion only.
  sharp   FIND_EDGES sharpness profile per frame: blur detector (RGB deltas barely see
          blur); the trough marks hidden content swaps.
  luma    Center-crop luma profile: iris-wipe phases, glow pulses, dark-state builds.

ffmpeg >= 9 uses -fps_mode passthrough; older builds fall back to -vsync 0 automatically.
"""
import argparse
import csv
import json
import os
import statistics
import subprocess
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageStat


def ffmpeg_frames(video, frames, outdir):
    """Extract exact coded frame numbers to PNGs; returns {frame: Image}."""
    os.makedirs(outdir, exist_ok=True)
    sel = "+".join("eq(n\\,%d)" % f for f in frames)
    pattern = os.path.join(outdir, "f%03d.png")
    last_err = ""
    for extra in (["-fps_mode", "passthrough"], ["-vsync", "0"]):
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", video, "-vf", "select='%s'" % sel] + extra + [pattern]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 0:
            last_err = ""
            break
        last_err = r.stderr[-300:]
    if last_err:
        sys.exit("ffmpeg failed: %s" % last_err)
    got = sorted(os.listdir(outdir))
    if len(got) != len(frames):
        sys.exit("extracted %d of %d frames - check indices" % (len(got), len(frames)))
    return {fr: Image.open(os.path.join(outdir, fn)).convert("RGB") for fr, fn in zip(frames, got)}


def parse_frames(a):
    if getattr(a, "frames", None):
        return [int(x) for x in a.frames.split(",") if x.strip()]
    if a.start is None or a.end is None:
        sys.exit("provide --frames or --start/--end")
    return list(range(a.start, a.end + 1, a.step))


def cmd_spans(a):
    with open(os.path.join(a.measure_dir, "frame-metrics.csv"), newline="", encoding="utf8") as f:
        rows = list(csv.DictReader(f))
    deltas = [float(r["mean_rgb_delta"]) for r in rows]
    baseline = statistics.median(deltas)
    thr = a.threshold if a.threshold else max(4.0, 3.0 * baseline)
    with open(os.path.join(a.measure_dir, "shot-timeline.json"), encoding="utf8") as f:
        tl = json.load(f)
    cands = sorted(b["frame"] for b in tl["boundaries"])
    zones = []
    for c in cands:
        if zones and c - zones[-1][-1] <= a.gap:
            zones[-1].append(c)
        else:
            zones.append([c])
    out = {"baseline_median_delta": round(baseline, 3), "threshold": round(thr, 2), "zones": []}
    for z in zones:
        peak = max(z, key=lambda f: deltas[f])
        lo = peak
        while lo - 1 >= max(0, peak - a.window) and deltas[lo - 1] >= thr:
            lo -= 1
        hi = peak
        while hi + 1 < len(deltas) and hi + 1 <= peak + a.window and deltas[hi + 1] >= thr:
            hi += 1
        span = hi - lo + 1
        kind = "hard-cut-signature" if span <= 2 else ("fast-ramp" if span <= 5 else "animated-ramp")
        entry = {"zone_frames": [z[0], z[-1]], "peak_frame": peak, "peak_delta": round(deltas[peak], 1),
                 "ramp_span_frames": span, "ramp_in": peak - lo, "ramp_out": hi - peak, "class": kind}
        out["zones"].append(entry)
        print("f%d-%d: peak f%d d=%.1f span=%df (in %d/out %d) -> %s"
              % (z[0], z[-1], peak, deltas[peak], span, peak - lo, hi - peak, kind))
    if a.out:
        with open(a.out, "w", encoding="utf8") as f:
            json.dump(out, f, indent=1)
        print("saved", a.out)


def cmd_strips(a):
    frames = parse_frames(a)
    tag = a.tag or "f%d-%d" % (frames[0], frames[-1])
    ims = ffmpeg_frames(a.video, frames, os.path.join(a.out_dir, "ex_strips_" + tag))
    w = a.width
    first = ims[frames[0]]
    hh = int(w * first.size[1] / first.size[0])
    cols = a.cols
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w, rows * (hh + 20)), "black")
    d = ImageDraw.Draw(sheet)
    for i, fr in enumerate(frames):
        im = ims[fr].resize((w, hh), Image.LANCZOS)
        x, y = (i % cols) * w, (i // cols) * (hh + 20)
        sheet.paste(im, (x, y))
        d.text((x + 4, y + hh + 3), "f%d" % fr, fill="white")
    out = os.path.join(a.out_dir, "strip-%s.jpg" % tag)
    sheet.save(out, quality=85)
    print(out, sheet.size)


def cmd_ghost(a):
    tag = a.tag or "f%d-f%d" % (a.f1, a.f2)
    ims = ffmpeg_frames(a.video, [a.f1, a.f2], os.path.join(a.out_dir, "ex_ghost_" + tag))
    first, second = ims[a.f1], ims[a.f2]
    blend = Image.blend(first, second, 0.5)
    diff = ImageChops.difference(first, second).point(lambda p: min(255, p * a.gain))
    w = a.panel_width

    def rs(im):
        return im.resize((w, int(w * im.size[1] / im.size[0])), Image.LANCZOS)

    panels = [(rs(first), "t=%d" % a.f1),
              (rs(blend), "50%% blend f%d+f%d" % (a.f1, a.f2)),
              (rs(diff), "diff x%d" % a.gain)]
    sheet = Image.new("RGB", (3 * w + 20, panels[0][1].size[1] + 26), (10, 10, 12))
    d = ImageDraw.Draw(sheet)
    for i, (im, lab) in enumerate(panels):
        sheet.paste(im, (i * (w + 10), 22))
        d.text((i * (w + 10) + 4, 4), lab, fill=(255, 220, 120))
    out = os.path.join(a.out_dir, "ghost-%s.jpg" % tag)
    sheet.save(out, quality=85)
    mean = ImageStat.Stat(ImageChops.difference(first, second)).mean[0]
    print(out, sheet.size, "mean diff: %.2f" % mean)


def cmd_sharp(a):
    frames = parse_frames(a)
    tag = a.tag or "f%d-%d" % (frames[0], frames[-1])
    ims = ffmpeg_frames(a.video, frames, os.path.join(a.out_dir, "ex_sharp_" + tag))
    profile = []
    for fr in frames:
        g = ims[fr].convert("L").filter(ImageFilter.FIND_EDGES)
        profile.append((fr, round(ImageStat.Stat(g).mean[0], 2)))
    line = " ".join("f%d:%.2f" % t for t in profile)
    print(line)
    if a.out:
        with open(a.out, "w", encoding="utf8") as f:
            f.write(line + "\n")


def cmd_luma(a):
    frames = parse_frames(a)
    tag = a.tag or "f%d-%d" % (frames[0], frames[-1])
    ims = ffmpeg_frames(a.video, frames, os.path.join(a.out_dir, "ex_luma_" + tag))
    c = a.crop
    profile = []
    for fr in frames:
        im = ims[fr]
        w, h = im.size
        box = (w // 2 - c // 2, h // 2 - c // 2, w // 2 + c // 2, h // 2 + c // 2)
        profile.append((fr, round(ImageStat.Stat(im.crop(box).convert("L")).mean[0], 1)))
    line = " ".join("f%d:%.1f" % t for t in profile)
    print(line)
    if a.out:
        with open(a.out, "w", encoding="utf8") as f:
            f.write(line + "\n")


def add_frame_args(sp):
    sp.add_argument("--video", required=True)
    sp.add_argument("--frames", help="comma-separated frame numbers (overrides start/end/step)")
    sp.add_argument("--start", type=int)
    sp.add_argument("--end", type=int)
    sp.add_argument("--step", type=int, default=1)
    sp.add_argument("--out-dir", required=True)
    sp.add_argument("--tag")


def main():
    p = argparse.ArgumentParser(description="Motion measurement battery for reference videos")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("spans", help="classify transition zones from a style_lab measure dir")
    s.add_argument("measure_dir")
    s.add_argument("--threshold", type=float)
    s.add_argument("--gap", type=int, default=4)
    s.add_argument("--window", type=int, default=20)
    s.add_argument("--out")
    s.set_defaults(fn=cmd_spans)

    s = sub.add_parser("strips", help="labeled montage of selected frames")
    add_frame_args(s)
    s.add_argument("--cols", type=int, default=6)
    s.add_argument("--width", type=int, default=156)
    s.set_defaults(fn=cmd_strips)

    s = sub.add_parser("ghost", help="blend+diff sheet for a frame pair (camera vs element motion)")
    add_frame_args(s)
    s.add_argument("--f1", type=int, required=True)
    s.add_argument("--f2", type=int, required=True)
    s.add_argument("--gain", type=int, default=6)
    s.add_argument("--panel-width", type=int, default=330)
    s.set_defaults(fn=cmd_ghost)

    s = sub.add_parser("sharp", help="FIND_EDGES sharpness profile (blur detector)")
    add_frame_args(s)
    s.add_argument("--out")
    s.set_defaults(fn=cmd_sharp)

    s = sub.add_parser("luma", help="center-crop luma profile (iris/pulse dynamics)")
    add_frame_args(s)
    s.add_argument("--crop", type=int, default=240)
    s.add_argument("--out")
    s.set_defaults(fn=cmd_luma)

    a = p.parse_args()
    if getattr(a, "out_dir", None):
        os.makedirs(a.out_dir, exist_ok=True)
    a.fn(a)


if __name__ == "__main__":
    main()
