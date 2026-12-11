# Measuring a brand asset instead of guessing it

Vision estimates of a logo are wrong often enough to matter: colour off by 8–15 per channel, ring ratio off by 7 %,
tilt off by 10°. A traced SVG's path data is also not directly usable — it is a bitmap trace, all fills, no arcs, and
its control points extend far outside the ink. The reliable route is to **rasterise and measure pixels**.

## Rasterise

Any Chrome session works: open the SVG as a `file://` URL, force a square viewport equal to its rendered size, and
screenshot, then measure with Pillow.

```python
cdp('Emulation.setDeviceMetricsOverride', width=1024, height=1024, deviceScaleFactor=1, mobile=False)
r = cdp('Page.captureScreenshot', format='png')
open('logo_raster.png','wb').write(base64.b64decode(r['data']))
```

## Measure colour extents

```python
from PIL import Image
im = Image.open('logo_raster.png').convert('RGB'); px = im.load()
targets = {'ring_dark': (105,39,25), 'band_light': (216,119,78), 'word': (38,46,59)}
for k,(R,G,B) in targets.items():
    xs=[]; ys=[]
    for y in range(im.height):
        for x in range(im.width):
            r,g,b = px[x,y]
            if abs(r-R)<=6 and abs(g-G)<=6 and abs(b-B)<=6: xs.append(x); ys.append(y)
    if xs:
        w,h = max(xs)-min(xs)+1, max(ys)-min(ys)+1
        print(k, 'bbox', min(xs), min(ys), w, h, 'aspect', round(h/w,3), 'px', len(xs))
```

Tolerance ±6/255 absorbs antialiasing at the silhouette without merging adjacent fills. If two brand colours sit
within ~12 per channel, discriminate by position or a mid-row run-length instead of loosening the tolerance.

## Derive the geometry the spec actually needs

- **Sphere/planet diameter** = ink bbox of the band fills; `R = width/2`.
- **Ring outer radius** = its bbox width / 2; ratio to the planet = ring / planet.
- **Ring tilt** = `asin(bbox_height / bbox_width)` — a flat annulus projects to an ellipse whose vertical extent is
  `width · sin(tilt)` plus thickness. Sanity-check it: 15° reads almost edge-on, 28° is a clearly open ellipse.
- **Wordmark** cap height and width from the lettering fill's ink bbox; gap to the mark is
  `wordmark_x_min − ring_bbox_x_max`.
- Take everything from **ink**, never from path control points. A regex over the `d="…"` coordinates overstates
  extents by 20–40 % and will give a 1.8× error on a radius.

## Authority order for a product film

1. the vector original (measured as above) — geometry and colour
2. live product captures — interface pixels and every string
3. the page inventory — the text of those captures, so it can be re-set as live text
4. the art-direction doc — light, material, camera
5. AI-generated storyboard frames — look and staging only, never content, text or brand geometry

A generated frame that contradicts 1–4 is wrong by definition, however beautiful.

## Rules that follow

- One measured colour set per asset, quoted into the spec; delete derived palettes from other documents or mark them
  illustrative, or three documents will cite three palettes and no acceptance test can resolve the conflict.
- Never let a generator render the mark. Composite the 3D/vector asset.
- Never re-typeset the wordmark. If the brand font cannot be licensed, trace the outlines.
- Acceptance test that works: overlay the original at 50 % on the rendered frame, require silhouette overlap ≥98 %,
  and sample named points for colour within ±2/255.

## From measurement to a usable transparent asset

Measuring gives numbers; the film needs a cut-out. Two traps cost several render iterations each.

**Crop the union of all ink, not one colour group.** A planet's lightest band can sit *above* the ring's bbox, so a
crop taken from the ring clips the sphere into a flat-topped dome that reads as a render bug. Take `min/max` across
every brand fill, add a few pixels of margin, and only then crop.

**Key the background with a border flood-fill, and treat interior holes per element.** Both a planet's latitude
separators and a letter's counter are the same background colour, and they need opposite handling:

| Region | Treatment | Why |
|---|---|---|
| Exterior, reached from the border | alpha 0 | it is the plate |
| Enclosed separators inside a solid shape (bands across a sphere) | keep opaque, fill near-white | transparent bands punch the planet into stripes |
| Counters enclosed by letterforms (the hole in an O) | alpha 0 | otherwise the letter reads as a white disc on any tinted ground |

Write one `key(img, interior_transparent: bool)` flood-fill from the four borders and call it per element with the
right flag. A plain "distance from background colour" mask cannot tell these apart.

**Rasterise the source at `deviceScaleFactor 4` before cropping.** A 1024² capture of a ~300 px-wide mark upscaled to
a 1400 px hero shows visible stair-stepping on every curve; a 4096² capture upscaled 1.2× does not.

**Preview on a gradient, never on white.** A near-white plate vanishes on a white page and reappears as a grey
rectangle over a graded studio background — `mix-blend-mode: multiply` hides that in review and exposes it in render.

If a vector will not render in the target compositor, switch to the high-DPI PNG with a correct alpha channel rather
than debugging the asset loader mid-delivery.
