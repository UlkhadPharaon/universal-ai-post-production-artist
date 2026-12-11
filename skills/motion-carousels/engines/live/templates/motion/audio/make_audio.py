"""Sound for this live carousel: one loop-exact mix per slide, written to audio/out/<slide>.wav.

Run:  <engine>/scripts/py audio/make_audio.py      (render_all.py runs it for you)
The music is soft_bed (audio/soft_bed.py): a little piece of music of its own for every carousel (the key,
chords, lead instrument and groove come from carousel.json -> sound.seed / mood), at 120 BPM so every slide is
whole 2 s bars. Slides are consecutive windows of the same song, so swiping plays it straight through.
Each visual event below is a musical event at the exact time it happens on screen (read the times off the
slide's render(t)): land = the next note up the scale, boom / big = a round impact, swell = air rising into a
moment, tok = a soft wooden tap, pop, lock, chime, sparkle, run, fall, chord. No ticks, clicks or cymbals.
"""
import json
from pathlib import Path

from soft_bed import render_slides

HERE = Path(__file__).resolve().parent
CFG = json.loads((HERE.parent / "carousel.json").read_text())
SOUND = CFG.get("sound") or {}


def ev(t, kind, **kw):
    return {"t": t, "kind": kind, **kw}


# ================================================================ 01 HOOK (6 s): STATIC -> ALIVE
hook = [ev(0.5, "whoosh", dur=0.3), ev(0.5, "boom")]
hook += [ev(t, "land", pan=-0.6 + i * 0.2) for i, t in enumerate((0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0))]  # S T A T I C .
hook += [ev(2.5, "swell", dur=0.5), ev(2.5, "big")]                       # 2.5 THE DROP: the groove comes in
hook += [ev(t, "land", pan=0.3) for t in (3.0, 3.5, 4.0)]                 # the ball lands on V E .
hook += [ev(4.3, "whoosh", dur=0.4, pan=0.7), ev(4.62, "fall", n=5, step=0.1), ev(5.0, "tok")]  # life drains out

# ================================================================ 02 EASING (8 s): robot vs eased
easing = [ev(0.34, "land", pan=-0.5), ev(0.62, "land", pan=-0.5)]
for t0, d in ((1.0, 1), (2.5, -1), (4.5, 1)):
    easing += [ev(t0 + k / 8, "tok", level=0.55, pan=-0.2) for k in range(8)]   # robot: perfectly even steps
    easing += [ev(t0 + 1.0, "lock", pan=-0.2)]                                   # ...and a hard stop
    easing += [ev(t0 + 1.0, "swell", dur=1.0, pan=0.2 * d), ev(t0 + 1.0, "land", pan=0.4 * d)]  # eased ball: air that follows its speed
easing += [ev(2.0, "pop", pan=0.4), ev(3.5, "whoosh", dur=0.25), ev(3.62, "boom", level=0.5)]
easing += [ev(6.4 + k / 8, "tok", level=0.45, pan=-0.2) for k in range(8)] + [ev(7.4, "lock")]
easing += [ev(6.5, "run", n=4, step=0.07, pan=0.5), ev(6.6, "whoosh", dur=0.5, pan=0.8)]

# ================================================================ 03 WEIGHT (8 s): heavy vs light
weight = [ev(0.4, "whoosh", dur=0.4, pan=-0.6), ev(0.56, "fall", n=4, step=0.1, pan=-0.3)]
weight += [ev(t, "land", level=lv) for t, lv in ((1.0, 1.0), (2.0, 0.8), (2.5, 0.6), (2.75, 0.45), (2.875, 0.3))]
weight += [ev(1.0, "boom", level=0.6), ev(3.22, "pop", pan=0.3), ev(3.72, "pop", pan=-0.3)]
weight += [ev(6.45, "swell", dur=0.45), ev(6.45, "big", level=0.8), ev(6.45, "run", n=5, step=0.06), ev(6.6, "whoosh", dur=0.5, pan=0.7)]

# ================================================================ 04 CTA (8 s): comment MOTION
cta = [ev(0.05, "fall", n=3, step=0.12, pan=-0.5), ev(0.5, "land", pan=-0.4), ev(1.0, "lock"), ev(1.02, "chime")]
cta += [ev(1.45 + i * 0.14, "tok", level=0.6, pan=0.1 * (i - 3), note=64 + 2 * i) for i in range(6)]  # typing M O T I O N
cta += [ev(2.4, "whoosh", dur=0.3, pan=0.5), ev(3.0, "pop", pan=0.5), ev(3.1, "land"), ev(3.62, "chime"), ev(4.05, "sparkle")]
cta += [ev(t, "land", pan=-0.4 + 0.4 * i) for i, t in enumerate((4.5, 5.0, 5.5))]
cta += [ev(6.85, "bloom", dur=0.4), ev(7.1, "pop"), ev(7.12, "run", n=4, step=0.06, pan=0.4), ev(7.2, "whoosh", dur=0.5, pan=0.7)]

SLIDES = [
    {"name": "01-hook", "dur": 6, "level": 0.8, "enter": 2.5, "exit": 4.5, "events": hook},
    {"name": "02-easing", "dur": 8, "level": 0.7, "events": easing},
    {"name": "03-weight", "dur": 8, "level": 0.85, "events": weight},
    {"name": "04-cta", "dur": 8, "level": 1.0, "events": cta},
]

if __name__ == "__main__":
    spec = {"seed": SOUND.get("seed", CFG.get("title", "carousel")), "mood": SOUND.get("mood"), "key": SOUND.get("key"),
            "arrangement": SOUND.get("arrangement", "build"), "song": CFG.get("music") or None,
            "slides": [s for s in SLIDES if s["name"] in CFG.get("slides", [s["name"] for s in SLIDES])]}
    render_slides(spec, HERE / "out")
