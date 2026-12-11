# Live engine (motion-carousels)

Carousels where **every slide moves**: each slide is a looping 1080x1350 video with its own soft music, so people
swipe and every slide moves.

- **From a topic** (motion mode): Claude designs a new carousel in an editorial "big word" style (one bold colour,
  one accent, a moving hero object, a beat across the slides). Themes: cobalt, tomato, forest, noir.
- **From your own slides** (photo mode): your finished carousel images stay exactly as designed and come alive: a
  drifting sky, a 3D headline pop on the beat, light sweeps across the type, floating motes, music.

$0: HyperFrames (open-source renderer via npx), GSAP, Node.js, ffmpeg, Python + numpy/opencv, OFL fonts (bundled),
music synthesised in code (`../../shared/audio/soft_bed.py`: a soft piece of its own for every carousel).

```
ENGINE.md                the workflow (what Claude follows)
references/              house style, slide recipes, engine API, sound, photo mode, QA
scripts/setup.sh         checks/installs the free toolchain        scripts/selftest.sh   proves it end to end
scripts/new_carousel.py  starts a project (motion or photo mode)   scripts/render_all.py audio → build → check → render → QA
scripts/make_samples.py  redraws samples/photo (3 sample slides made in code, for photo mode demos)
templates/               the reference carousel, engine, fonts, photo toolkit
```
Third-party licences: LICENSES.md.
