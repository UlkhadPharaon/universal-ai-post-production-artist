#!/usr/bin/env python3
"""Draw the sample "finished carousel" used by photo mode's demo and the self-test: 3 slides (1080x1350) of a
photo-style sunset with editorial type, made entirely in code (CSS gradients + the bundled free fonts),
snapshotted through HyperFrames' headless Chrome. Output: samples/photo/01.jpg .. 03.jpg

  py scripts/make_samples.py [out_dir]
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ENGINE = Path(__file__).resolve().parent.parent
FONTS = ENGINE / "templates/common/fonts"
HF = "hyperframes@0.8.121"

SKY = """
  background:
    radial-gradient(ellipse 34% 22% at 62% 55%, rgba(255,214,160,0.9), rgba(255,180,110,0.5) 40%, rgba(255,140,80,0) 75%),
    radial-gradient(ellipse 60% 10% at 30% 30%, rgba(255,214,190,0.55), rgba(255,214,190,0) 70%),
    radial-gradient(ellipse 45% 7% at 75% 22%, rgba(255,226,200,0.5), rgba(255,226,200,0) 70%),
    radial-gradient(ellipse 50% 8% at 20% 44%, rgba(250,190,170,0.45), rgba(250,190,170,0) 70%),
    linear-gradient(180deg, #23295e 0%, #5b4a8c 24%, #c9708a 44%, #f39c6b 55%, #ffd39a 60%, #2b3b63 61%, #1c2747 100%);
"""
SEA = """
  .sea { position:absolute; left:0; right:0; top:61%; bottom:0;
    background: repeating-linear-gradient(180deg, rgba(255,214,160,0.0) 0 9px, rgba(255,214,160,0.16) 9px 11px),
                radial-gradient(ellipse 10% 60% at 62% 0%, rgba(255,226,170,0.75), rgba(255,226,170,0) 70%); }
  .sun { position:absolute; left:calc(62% - 70px); top:calc(55% - 70px); width:140px; height:140px; border-radius:50%;
    background: radial-gradient(circle, #ffdca6 0 45%, #ffcf96 60%, rgba(255,200,120,0) 72%); }
  .land { position:absolute; left:-5%; right:55%; top:56%; height:6%; background:#1d2140; border-radius: 60% 80% 0 0 / 100% 100% 0 0; }
"""
BASE_CSS = """
  @font-face { font-family: "Anton"; src: url("assets/fonts/Anton.woff2") format("woff2"); font-display: block; }
  @font-face { font-family: "Fraunces"; src: url("assets/fonts/Fraunces-Italic-Var.woff2") format("woff2"); font-style: italic; font-weight: 300 900; font-display: block; }
  @font-face { font-family: "JetBrains Mono"; src: url("assets/fonts/JetBrainsMono-Var.woff2") format("woff2"); font-weight: 100 800; font-display: block; }
  html, body { margin:0; width:1080px; height:1350px; overflow:hidden; background:#000; }
  #root { position:relative; width:1080px; height:1350px; overflow:hidden; }
  .bg { position:absolute; inset:0; """ + SKY + """ }
  """ + SEA + """
  .top { position:absolute; left:64px; right:64px; top:52px; display:flex; justify-content:space-between;
    font: 500 22px "JetBrains Mono"; letter-spacing: 0.14em; color: rgba(255,246,230,0.9); text-transform: uppercase; }
  .small { font: italic 400 54px "Fraunces"; color:#ffffff; }
  .big { font: 400 214px/0.9 "Anton"; color:#ffffff; letter-spacing:0.01em; text-shadow: 0 8px 0 rgba(20,20,50,0.25); }
  .foot { position:absolute; left:64px; right:64px; bottom:60px; display:flex; justify-content:space-between;
    font: 500 22px "JetBrains Mono"; letter-spacing: 0.12em; color: rgba(255,246,230,0.92); text-transform: uppercase; }
  .pill { display:inline-block; padding: 18px 34px; border-radius: 60px; background:#ff6a1f; color:#fff3e0;
    font: 400 58px "Anton"; letter-spacing: 0.04em; }
"""
SLIDES = [
    ("01", """<div class="top"><span>@your_handle</span><span>01 / 03</span></div>
      <div style="position:absolute;left:64px;top:170px;"><div class="small">the light that makes</div>
      <div class="big">GOLDEN<br>HOUR.</div><div class="small" style="margin-top:40px">every photo better</div></div>
      <div class="foot"><span>3 tips</span><span>sunset · phone · free</span><span>swipe →</span></div>"""),
    ("02", """<div class="top"><span>@your_handle</span><span>02 / 03</span></div>
      <div style="position:absolute;left:64px;top:170px;"><div class="small">tip 01: be early</div>
      <div class="big" style="font-size:300px">20 MIN</div><div class="small">before the sun touches the sea</div></div>
      <div class="foot"><span>shoot into the light</span><span>lock exposure</span><span>wait</span></div>"""),
    ("03", """<div class="top"><span>@your_handle</span><span>03 / 03</span></div>
      <div style="position:absolute;left:64px;top:170px;"><div class="small">tonight, try it</div>
      <div class="big" style="font-size:190px">SAVE THIS.</div><div style="margin-top:34px"><span class="pill">COMMENT "GOLD"</span></div></div>
      <div class="foot"><span>save it</span><span>share it</span><span>follow for more</span></div>"""),
]


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ENGINE / "samples/photo"
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for name, body in SLIDES:
            p = Path(tmp) / name
            (p / "assets/fonts").mkdir(parents=True)
            for f in FONTS.glob("*.woff2"):
                shutil.copy2(f, p / "assets/fonts" / f.name)
            html = f"""<!doctype html><html><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1350">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script><style>{BASE_CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="2" data-width="1080" data-height="1350">
<div class="clip" data-start="0" data-duration="2" data-track-index="0" style="position:absolute;inset:0">
<div class="bg"></div><div class="sea"></div><div class="sun"></div>{body}</div></div>
<script>window.__timelines = window.__timelines || {{}}; document.fonts.ready.then(() => {{
const tl = gsap.timeline({{ paused: true }}); tl.to({{}}, {{ duration: 2 }}); window.__timelines["main"] = tl; }});</script>
</body></html>"""
            (p / "index.html").write_text(html)
            (p / "hyperframes.json").write_text(json.dumps({"paths": {"assets": "assets"}}))
            (p / "package.json").write_text(json.dumps({"name": f"sample-{name}", "private": True, "type": "module"}))
            r = subprocess.run(["npx", "--yes", HF, "snapshot", "--at", "0.5", "--no-end", "-o", str(p / "snap"), "--describe", "false"],
                               cwd=p, capture_output=True, text=True)
            pngs = sorted((p / "snap").glob("*.png"))
            if r.returncode or not pngs:
                sys.exit(f"snapshot failed for {name}:\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(pngs[0]), "-vf", "scale=1080:1350", "-q:v", "2", str(out / f"{name}.jpg")], check=True)
            print(out / f"{name}.jpg")


if __name__ == "__main__":
    main()
