"""Sound for a photo live carousel: one loop-exact mix per slide in audio/out/<slide>.wav.

Run:  <engine>/scripts/py audio/make_audio.py      (render_all.py runs it for you)
Music: soft_bed (audio/soft_bed.py), a soft little piece of music of its own for this carousel (key, chords,
lead instrument and groove come from carousel.json -> sound.seed / mood), at 120 BPM. Slides are consecutive
windows of the same song, so swiping plays it straight through.
To use a track instead (your own, a royalty-free one, or an ACE-Step take made with shared/audio/acestep):
set carousel.json -> "music": {"file": "path/to/track.wav", "bpm": 120}. It is retimed to exact 2 s bars and
cut into one chunk per slide.
Timing comes from carousel.json -> cues.<slide> (the same numbers the slide's render(t) uses):
  dur    loop length (whole 2 s bars: 4, 6 or 8)
  hits   the first hit is the big moment (a swell into a round boom + a chord), the others are booms
  shine  light sweeps -> a soft run of chimes
Add slide-specific sounds in extra() (a count-up -> "tok" per step, pills lighting -> "pop", a cursor press ->
"lock", a reveal -> "sparkle"). Kinds: boom big swell bloom chime sparkle land run fall chord lock tok whoosh pop.
"""
import json
from pathlib import Path

from soft_bed import render_slides

HERE = Path(__file__).resolve().parent
CFG = json.loads((HERE.parent / "carousel.json").read_text())
CUES = CFG.get("cues", {})
SOUND = CFG.get("sound") or {}


def extra(name, cue):
    """Slide-specific sound events. Example: if name == "02": return [{"t": 1.5, "kind": "lock"}]"""
    return []


def events(name, cue):
    out = []
    for i, h in enumerate(cue.get("hits", [])):
        out.append({"t": h, "kind": "big" if i == 0 else "boom", "level": 1.0 if i == 0 else 0.7})
        if i == 0 and cue.get("extrude"):
            out.append({"t": h + 0.02, "kind": "pop", "level": 0.6})
    for s0 in cue.get("shine", []):
        out.append({"t": s0 + 0.05, "kind": "sparkle", "level": 0.6, "n": 4})
    return out + extra(name, cue)


if __name__ == "__main__":
    slides = []
    for i, name in enumerate(CFG.get("slides", [])):
        cue = CUES.get(name, {})
        s = {"name": name, "dur": float(cue.get("dur", 6)), "events": events(name, cue)}
        if "level" in cue:
            s["level"] = cue["level"]
        slides.append(s)
    spec = {"seed": SOUND.get("seed", CFG.get("title", "carousel")), "mood": SOUND.get("mood"), "key": SOUND.get("key"),
            "arrangement": SOUND.get("arrangement", "build"), "song": CFG.get("music") or None, "slides": slides}
    render_slides(spec, HERE / "out")
