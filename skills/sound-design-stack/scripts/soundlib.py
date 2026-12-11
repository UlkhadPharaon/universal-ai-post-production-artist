#!/usr/bin/env python3
"""Sound library driver: search, download, index, verify, report.

Wraps the three installed tools so one command does a step of the loop.

  python soundlib.py doctor
  python soundlib.py search "short whoosh" --limit 4 --download
  python soundlib.py index
  python soundlib.py verify E:/path/film_sfx.mp4
  python soundlib.py report            # library + credits + disk
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

LIB = os.environ.get("SONS_LIBRARY_ROOT", "F:/AI-POST-PRODUCTION-LAB")
SFX = os.path.join(LIB, "sfx")
UI = os.path.join(LIB, "ui")
MUSIC = os.path.join(LIB, "music")
CREDITS = os.path.join(LIB, "CREDITS.md")

CLAUDE = os.path.expandvars(r"%USERPROFILE%\.claude\skills")
OPENV = os.path.join(CLAUDE, "sons-openverse", "scripts", "search.py")
RSFX = os.path.join(CLAUDE, "real-sfx")
EARSHOT_HOME = os.environ.get("EARSHOT_HOME", "E:/EARSHOT_HOME")


def run(cmd, cwd=None, timeout=900):
    env = dict(os.environ, PYTHONUTF8="1", EARSHOT_HOME=EARSHOT_HOME)
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=env,
                       timeout=timeout)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def ok(name, cond, detail=""):
    print(f"  {'OK ' if cond else 'FAIL'} {name}" + (f"  {detail}" if detail else ""))
    return cond


def doctor():
    print("sound library doctor")
    good = True
    for label, path in (("library root", LIB), ("sfx", SFX), ("ui", UI),
                        ("music", MUSIC)):
        good &= ok(label, os.path.isdir(path), path)
    good &= ok("sons-openverse", os.path.isfile(OPENV), OPENV)
    good &= ok("real-sfx", os.path.isfile(os.path.join(RSFX, "scripts", "setup.py")),
               RSFX)
    rc, out = run(["earshot", "doctor"], timeout=600)
    good &= ok("earshot", rc == 0 and "problems: []" in out,
               "models cached" if "models_cached" in out else out[-200:])
    rc, out = run(["ffmpeg", "-version"])
    good &= ok("ffmpeg", rc == 0)
    rc, out = run(["python", os.path.join(RSFX, "scripts", "setup.py"), "check"],
                  cwd=RSFX, timeout=300)
    good &= ok("real-sfx check", rc == 0)
    free = shutil.disk_usage("C:\\").free / 1e9
    good &= ok("C: free > 3 GB", free > 3, f"{free:.1f} GB")
    print("  ->", "all good" if good else "see FAIL lines above")
    return 0 if good else 1


def search(q, limit, download, lic):
    cmd = [sys.executable, OPENV, q, "--limit", str(limit)]
    if lic:
        cmd += ["--license", lic]
    if download:
        cmd += ["--download", "--dest", SFX]
    rc, out = run(cmd)
    print(out.strip())
    if download and rc == 0:
        print("\nre-index with: python soundlib.py index")
    return rc


def index():
    cmd = [sys.executable, os.path.join(RSFX, "scripts", "setup.py"), "init",
           "--library", f"main={SFX}", "--library", f"ui={UI}", "--uisfx", "--index"]
    rc, out = run(cmd, cwd=RSFX, timeout=900)
    for line in out.splitlines():
        if any(k in line for k in ("indexed", "by primary", "library main",
                                   "library ui", "uisfx")):
            print(line)
    idx = os.path.join(RSFX, "library_index.json")
    if os.path.isfile(idx):
        d = json.load(open(idx, encoding="utf-8"))
        import collections
        c = collections.Counter(x["role"] for x in d["sounds"])
        print(f"  total {d['count']} sounds")
        print("  roles:", ", ".join(f"{k}={v}" for k, v in c.most_common()))
    return rc


def verify(video):
    if not os.path.isfile(video):
        print(f"no such file: {video}")
        return 1
    rc, out = run(["ffprobe", "-v", "error", "-show_entries",
                   "format=duration,size,bit_rate:stream=codec_type,codec_name,"
                   "width,height,r_frame_rate,sample_rate,channels",
                   "-of", "default=nw=1", video])
    print(out.strip())
    print("\n  loudness:")
    rc, out = run(["ffmpeg", "-hide_banner", "-nostats", "-i", video,
                   "-af", "ebur128=peak=true", "-f", "null", "-"], timeout=600)
    for line in out.splitlines():
        s = line.strip()
        if s.startswith(("I:", "LRA:", "Peak:")):
            print("   ", s)
    return 0


def report():
    n = len([f for f in os.listdir(SFX) if not f.endswith(".json")]) if os.path.isdir(SFX) else 0
    print(f"library  {LIB}")
    print(f"  sfx files      {n}")
    for sub in ("ui", "music", "raw", "credits", "projects"):
        p = os.path.join(LIB, sub)
        c = len(os.listdir(p)) if os.path.isdir(p) else 0
        print(f"  {sub:<13} {c}")
    if os.path.isfile(CREDITS):
        lines = [l for l in open(CREDITS, encoding="utf-8") if l.startswith("- `")]
        by = sum(1 for l in lines if " BY " in l)
        cc0 = len(lines) - by
        print(f"  credits        {len(lines)} ({cc0} CC0, {by} CC BY)")
    for d in ("C:\\", "E:\\"):
        t, u, f = shutil.disk_usage(d)
        print(f"  {d} free       {f/1e9:.1f} GB / {t/1e9:.0f} GB")
    return 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor")
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--limit", type=int, default=5)
    s.add_argument("--download", action="store_true")
    s.add_argument("--license", default="commercial")
    sub.add_parser("index")
    v = sub.add_parser("verify")
    v.add_argument("video")
    sub.add_parser("report")
    a = ap.parse_args()
    return {"doctor": doctor, "index": index, "report": report,
            "verify": lambda: verify(a.video),
            "search": lambda: search(a.query, a.limit, a.download, a.license)}[a.cmd]()


if __name__ == "__main__":
    raise SystemExit(main())