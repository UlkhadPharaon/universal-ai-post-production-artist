# Timing Blender on the target machine before you schedule it

A 4 GB laptop GPU and a workstation differ by an order of magnitude on transmission glass. Decide with a measurement,
not a reputation.

## The probe

One script, one frame at delivery raster, both engines, timed. Keep the scene small: a glass sphere, a glass slab,
three area lights, a camera.

```python
import bpy, time, os
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
# ... geometry + Principled BSDF: Transmission Weight 1, IOR 1.5, roughness 0.02 ...
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
engine = os.environ.get('BLTEST_ENGINE', 'CYCLES')
t0 = time.time()
if engine == 'CYCLES':
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'; sc.cycles.samples = 64
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'   # NVIDIA; 'CUDA' also works
    prefs.get_devices()
    for d in prefs.devices: d.use = (d.type != 'CPU')
else:
    sc.render.engine = 'BLENDER_EEVEE'    # see the rename note
bpy.ops.render.render(write_still=True)
print('RESULT engine=%s seconds=%.2f' % (engine, time.time()-t0))
```

```bash
BLTEST_ENGINE=CYCLES blender.exe -b -P probe.py 2>&1 | grep -E 'GPU_BACKEND|RESULT'
BLTEST_ENGINE=EEVEE  blender.exe -b -P probe.py 2>&1 | grep RESULT
```

## Version traps

- Engine ids get renamed between releases: 5.x uses `BLENDER_EEVEE` where 4.2–4.4 used `BLENDER_EEVEE_NEXT`. A
  hardcoded id dies with `TypeError: enum "BLENDER_EEVEE_NEXT" not found in ('BLENDER_EEVEE', ...)`. Read the enum
  list out of the error and retry once.
- Do not infer the installed version from a folder name; a `Blender 4.3` directory can exist with no `blender.exe` in
  it. Confirm with `blender --version`.
- Native binaries on Windows under git-bash need forward-slash native paths; MSYS path translation is off for them.

## Turn the numbers into a decision

Measured on a 4 GB RTX 3050 laptop at 1080p, simple glass (calibration reference, not a target):

| Engine | s/frame | 900 frames | 60 frames |
|---|---|---|---|
| Cycles 64 spp + denoise, OptiX | 46.7 | 11.7 h | 46 min |
| Cycles 32 spp + denoise, OptiX (full UI scene) | 18–21 | ~5 h | ~20 min |
| EEVEE 64 TAA + raytracing | 7.2 | 1.8 h | 7.2 min |
| EEVEE 32 TAA + raytracing (full UI scene) | 2.2 | ~35 min | ~2 min |
| browser compositor (UI film) | ~0.55 | ~8 min | ~33 s |

**Sample count is the budget lever, not the engine choice.** Dropping Cycles from 64 to 32 spp with
denoise roughly halves the cost; measure the deliverable sample count rather than quoting a
headline figure, and quote the scene you actually intend to render (a sphere is not a UI).

**A fast engine that renders glass opaque is not a candidate.** EEVEE can accept every refraction
flag (`use_raytrace_refraction`, `use_screen_refraction`, `blend_method='BLEND'`,
`surface_render_method='BLENDED'`, thickness mode) and still produce a white card. Confirm glass
with a rendered probe of that engine, and only then use its timing in a schedule — otherwise the
cheap row in this table buys a film with no glass in it.

Consequences worth internalising:

- Path tracing cannot render a full film on weak hardware. It renders **inserts**: 60 frames at 7.2 s each is 7.2
  minutes and affordable; 900 frames is not.
- A browser compositor is 50–90× faster than Cycles for DOM/UI-driven work, and more faithful when the product is
  HTML. Do not put a path tracer in the critical path of a UI film.
- If the compositor must show a 3D hero object, ship a **PNG sequence** rendered in Blender and play it as an image
  sequence. That avoids glTF material translation (transmission and nested shells do not survive it), avoids a
  WebGL/loader dependency on the render host, keeps true optical transmission, and gives the sequence a real,
  schedulable line.
- Budget 1.5× any single measured frame once the film adds image layers, backdrop blur and 3D transforms: a
  measurement taken on a four-element test composition is a floor, not an estimate.
