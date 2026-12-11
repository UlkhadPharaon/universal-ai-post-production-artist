# Motion Carousels — a free Claude Code skill

Instagram carousels where **every slide moves**: each slide is a looping 1080×1350 video with soft original music,
made in code on your own computer. Four types:

| | type | you give it | you get |
|---|---|---|---|
| A | **Topic carousel** | a topic | 4–6 slides of bold motion design (one protagonist object proves every point, kinetic type, 4 themes) |
| B | **Your carousel, alive** | your finished slide images | the same design, now moving: drifting sky, 3D headline pop on the beat, light sweeps, music |
| C | **Brand world 2D** | your business + offer | one continuous drawn scene across every slide (things cross the edges as people swipe) |
| D | **Brand world 3D** | your products (photos) | your products as heroes of one 3D set: cut-outs, spinning/exploding 3D models, lights, music that grows with each swipe |

Cost: **$0** — free, open-source tools only (Node.js, ffmpeg, Chrome, Python). Paid AI product shots are optional and
only happen if you ask for them and approve the exact cost. The only other cost is your Claude usage.

Install with the INSTALL PROMPT that came with this skill. Then, in a new Claude Code session, ask:
> "Make me a motion carousel about the 3 pricing mistakes that keep freelancers broke."
> "Bring my carousel to life: ~/Desktop/my-carousel/ (01.png – 06.png)."
> "Make a 6-slide motion carousel for my bakery's new sourdough drop."
> "Make a 3D product carousel for my sneaker brand; product photos are in ~/Desktop/sneakers/."

Inside: `engines/live` (types A + B), `engines/world2d` (type C, example: Ember & Bun), `engines/world3d` (type D,
examples: ENCORE, a rock-stage clothing drop, and more), `shared/audio` (the soft music beds + audio checks).
