# Camera and continuity maths

Everything here is derivable from the lens and the frame; none of it needs a 3D app.

## Geometry

For a 36 mm-equivalent sensor (36 × 24 mm) at distance `d` metres with focal length `f` mm:

```
W = 36 · d / f          frame width in metres
H = W · 1080 / 1920     frame height (16:9)
```

Inverse, which is what you actually need most of the time — given a required coverage, find the distance:

```
d = W · f / 36                    from a frame-width target
d = (H · f / 36) · (1920/1080)    from a frame-height target
```

**One world constant.** Fix the hero asset's real diameter `D`, then every hero distance follows:

```
d = (D / coverage_fraction) · f / 36               coverage of frame WIDTH
d = (D / coverage_fraction) · (1080/1920) · f/36   coverage of frame HEIGHT
```

Worked example — a 0.25 m mark in three hero shots:

| Shot | Lens | Coverage | Distance | Mark on screen |
|---|---|---|---|---|
| morph settle | 50 mm | 38 % of height | 1.62 m | 410 px |
| logo hero | 85 mm | 44 % of width | 1.34 m | 845 px |
| lockup | 85 mm | 26 % of height | 4.03 m | 281 px |

Written the other way — 1.6 / 1.1 / 2.4 m at the same stated coverages — the same asset silently measures 0.29 /
0.20 / 0.30 m: three different planets. Always check the implied size, not just the framing percentage.

## Velocity

```
px_per_frame = |W(d1) - W(d2)| / W(d1) · 1920 / frames
```

- Lateral travel above ~12 px/frame at 1080p strobes at 30 fps without motion blur; above ~24 px/frame it reads as a
  whip. A dolly tolerates more than a pan, because nothing scans across the frame.
- Angular: `deg = atan(travel_m / d) · 180/π`, then divide by frames.
- The macro trap: at 8 cm with a 100 mm lens the frame is only ~2.9 cm wide, so a comfortable 2 cm/s becomes ~43
  px/frame. Recompute drift at the real magnification; do not reuse a rate from a wide shot.

## Continuity invariants

- `distance_out[n] = distance_in[n+1]` at every boundary that is not a declared cut, tolerance ±5 cm.
- Publish a camera table: `lens · d_in · d_out · motion · peak velocity · cap check`. The table **is** the continuity
  contract; prose that describes the moves separately from the table will drift from it.
- Cuts are allowed — name the frame and the reason (a macro insert into a wide; a brand beat landing). Two declared
  cuts beat an unkeepable "zero cuts" claim.
- If a spatial model matters (page planes laid out in a virtual room), derive every distance from the model
  coordinates. A prose model plus independently invented distances will not close, and a reviewer will measure it.

## Timing

- Sum the shot durations and show the addition; state the total as `mm:ss.mmm` **and** a frame count.
- Press → consequence: ≥4 frames of visible press state before the result, or the interaction does not read at 30 fps.
- Holds: >12 frames with nothing changing is dead time. Fill it with a real beat (a row highlighting, a value pulsing)
  or move the seam.
- Rotations: a 180° flip inside ~16 frames is ~11°/frame — a strobe. Give it ≥40 frames or translate instead.
- Author for the delivery frame rate. Motion designed on 60 fps assumptions judders at 30, and interpolating up from
  24 fps warps thin glass edges and duplicates cursors.
