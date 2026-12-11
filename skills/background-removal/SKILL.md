---
name: background-removal
description: Remove backgrounds and isolate any subject from images via rembg (BiRefNet/IS-Net/SAM).
version: 1.0.0
author: Jordan
license: MIT
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: [background-removal, cutout, matting, rembg, birefnet, isnet, sam, vitmatte, alpha, png]
---

# Background removal & subject isolation

Cut a subject out of any image and save it as a PNG with a real alpha channel.
Verified working on this machine (2026-11-29) against real photo assets.

**Never hand-roll a luminance/chroma key for this.** A key keyed on the background
colour fails on hair, fur, embroidery and white-on-white — exactly the subjects
in this kind of work. Use a learned matting model.

## The tool: rembg (ONNX, local, CPU)

`rembg` runs entirely on this machine. No API, no upload, no VRAM needed
(RTX 3050 4 GB is fine because onnxruntime runs on CPU).

Install-free invocation — `uv` fetches an ephemeral env, nothing is installed:

```bash
uv run --with "rembg[cpu]" python <skill>/scripts/cutout.py <in> -o <out.png>
```

or the raw CLI:

```bash
uvx --from "rembg[cpu,cli]" rembg i -m <model> <in> <out.png>
```

> The `[cli]` extra is required for the `rembg` command itself. Without it the
> CLI errors out with an install hint.

## Model choice (the important decision)

| Model | Size | Use when | Notes |
|---|---|---|---|
| `birefnet-general` | 973 MB | **default — best all-round** | Smoothest edges on hair/fabric |
| `birefnet-general-lite` | 230 MB | fast iteration, big batches | slightly rougher edges |
| `birefnet-portrait` | ~970 MB | people, portraits | tuned for hair |
| `isnet-general-use` | 179 MB | legacy, fast, CPU-friendly | the model used on Spot Faso Koudoumde |
| `birefnet-dis` / `-cod` / `-hrsod` | ~1 GB | fine detail / transparent objects | niche |
| `sam` | 375 MB | **isolate a named subject** | needs points/box prompts |
| `bria-rmbg` | 176 MB | fast generic | rembg's own default |

**Default to `birefnet-general`.** Measured on a real portrait: isnet and
birefnet gave the same coverage (0.588 transparent) but birefnet's contours
were visibly smoother on the cap and shoulders, with fewer stair-steps.

## Edge refinement flags (rembg ≥ 2.0.6)

| Flag | Effect | Use when |
|---|---|---|
| `-vm` / `--vitmatte` | refine edges with ViTMatte | hair, fur, fine texture |
| `-dc` / `--decontaminate` | strip colour fringing from soft edges | subject on a coloured bg |
| `-a` / `--alpha-matting` | classic trimap matting | hard, noisy masks |
| `-ppm` | post-process mask | noisy/dithered masks |
| `-om` | mask only, no colour | QC / mask inspection |

Measured: `-vm` raised the soft-edge pixel fraction from 0.0061 → 0.0091 on the
same portrait (i.e. genuinely finer partial-alpha detail, not a hard binary edge).

Combine: `-vm -dc` is the default for hero cutouts.

## Isolate one specific subject (SAM)

When the image contains several things and you need a *named* one, use SAM with
a click prompt instead of hoping the salient-subject guess picks the right one.

```bash
uv run --with "rembg[cpu]" python <skill>/scripts/cutout.py photo.jpg -o out.png \
  -m sam --points 820,410 --points 640,980
uv run --with "rembg[cpu]" python <skill>/scripts/cutout.py photo.jpg -o out.png \
  -m sam --box 500,200,1200,1500
```

- `--points x,y` → foreground click on the subject (repeatable).
- `--box x1,y1,x2,y2` → rectangle around the subject.
- Coordinates are in **original image pixels**.

> **Critical:** the SAM session reads the `sam_prompt` kwarg. The CLI's `-x/--extras`
> flag spreads into `remove()` kwargs and is **silently ignored** by SAM — you get
> an all-transparent PNG with no error. Always go through the script, or pass
> `sam_prompt=` directly in Python.

If the mask comes out empty (opaque < 2 %), the points are wrong. The script
now raises instead of silently writing a blank cutout.

## Batch

```bash
uv run --with "rembg[cpu]" python <skill>/scripts/cutout.py ./folder -o ./outdir \
  -m birefnet-general --vitmatte --decontaminate --report report.json
```

The JSON report records per file: size, `transparent` / `opaque` / `soft_edge`
fractions. `soft_edge` is the matting-quality signal: a hard binary mask has
`soft_edge ≈ 0` (jagged edges); a good matte has a meaningful band.

## QC gate (do not skip)

1. Alpha is real: open the PNG, assert `mode == "RGBA"`.
2. Coverage is plausible: `transparent` between ~0.05 and ~0.95. Below 0.02
   opaque = empty mask, fail loudly.
3. **Look at it.** Composite onto two backgrounds — mid-red and mid-green — and
   inspect edges. A mask can pass every numeric check and still have a halo.
   Red/green reveals white fringing; green reveals magenta/black fringing.
4. Check for missing parts (cut-off shoulders, dropped hat brim).
5. **Score a numeric identity gate on the KEPT pixels only.** Whole-frame luma
   similarity between source and cutout drops to ~0.59 on a correct matte, because
   the removed background legitimately differs — that difference is the point of
   the operation, not a defect. Mask the cutout at `alpha > 16`, compare the
   original against the cutout inside that mask, and a good matte scores ~0.98.
   Score the whole frame and you fail correct work — or "fix" it into damage.
6. Count kept pixels from the **alpha channel** (with a low floor, ~16), not from a
   binarised mask: a soft matte's alpha is rarely 255 anywhere, so a
   `point(v: 255 if v > 16 else 0)` census reports 100 % coverage on a matte that
   visibly removed most of the frame.)
7. **Run the same gate on inherited cutouts.** A PNG already sitting in a project can be
   a post-binarised matte (`soft_edge ≈ 0` — someone thresholded it, edges are jaggies)
   or a failed matte that kept the background and dropped the subject's surroundings.
   Verify with the red/green composite + alpha profile before trusting it in a render.
   A profile whose occupied region hugs one frame edge and widens monotonically means the
   mask kept a wall, not the person — re-run the cutout, never patch around it.

Numeric check with PIL:

```python
from PIL import Image
im = Image.open("out.png")
assert im.mode == "RGBA"
h = im.getchannel("A").histogram(); t = sum(h)
print("transparent %.3f" % (sum(h[:10])/t), "opaque %.3f" % (sum(h[246:])/t))
```

## Measuring the head when no face detector exists
opencv / mediapipe are usually absent on this host. The alpha channel alone gives the
framing metrics a medallion or avatar crop needs:

```python
a = np.asarray(im.getchannel('A'), dtype=np.uint8); occ = a > 16
for y in range(ys.min(), ys.max()+1, 10):        # row-wise occupied x-extent
    xs = np.nonzero(occ[y])[0]
    print(y, xs.min(), xs.max(), xs.max()-xs.min())
```

- Head = the narrow band at the subject's top (hair tip = subject top); shoulders =
  where the width jumps again after the neck. Head centre x ≈ mean of that band's
  centre, head height ≈ the band's row span. Cross-check against the VLM's estimate of
  the head's share of frame height (a chest-up portrait sits at 15-20%).
- Sanity-check the VLM's face box against this profile before using its coordinates —
  a VLM box can be off by ~170 px on a busy frame, and the whole crop inherits the error.

## Cache location — MANDATORY on this machine

**Never let rembg write to C:.** This machine's C: runs at 98 % full
(≈13 Go free of 476 Go). Model downloads must land on E:.

```bash
export REMBG_HOME="E:/_rembg_cache"     # models land in E:/_rembg_cache/models/<name>/
```

Already verified working on 2026-11-29: `isnet-general-use` (171 MB) was moved
from `C:\Users\ulric\.rembg` to `E:\_rembg_cache`, and a full inference run
completed with **no new bytes written to C:**.

Set `REMBG_HOME` in **every** shell that runs rembg, and in the skill's own
command examples. If a model must be downloaded, predict its size first and
tell the user before fetching it — BiRefNet is ~973 MB, SAM ~375 MB.

## Pitfalls (all hit on real work)

- **Check disk space before downloading anything.** `df -B1 /c | tail -1`
  gives free bytes exactly; `df -h` rounds to whole GiB and hides small
  changes. Never download a multi-hundred-MB model without stating the size
  first.
- **MSYS paths are not translated for native programs.** `uvx`/`python` are
  native Windows binaries — pass `C:/Users/...` and `E:/...` forward-slash
  paths. `/c/Users/...` fails with "No such file or directory".
- **Do not rely on the ComfyUI venv for rembg.** `rembg` 2.0.77 is installed in
  `ComfyUI-Installs/ComfyUI/ComfyUI/.venv`, but that venv's base interpreter
  (`standalone-env/python.exe`) has been deleted, so it raises "did not find
  executable". Use `uv run --with "rembg[cpu]"` instead — it is immune to that
  breakage and needs no install.
- **Model cache** is `$REMBG_HOME/models/<model-name>/` (not the old `~/.u2net`).
  `REMBG_HOME` overrides it; `U2NET_HOME` still wins if set.
- **`uvx`/`uv run` also cache a Python env in C:** (`%LOCALAPPDATA%\uv\cache`),
  ~250 MB per rembg env. Point `UV_CACHE_DIR` at E: if that becomes a problem.
- **First run downloads the model** (BiRefNet ≈ 973 MB, SAM ≈ 375 MB, isnet ≈
  179 MB). Budget several minutes and run it backgrounded with `notify=true`
  rather than blocking a foreground call.
- **Model download ≠ success.** A `.onnx` file sitting in the cache proves the
  download, not the inference. Verify the output PNG's alpha.
- CPU inference on BiRefNet takes ~10 min for a 1600×1200 photo on this laptop.
  Use `isnet-general-use` or `birefnet-general-lite` for quick passes, the full
  model for finals.
- Keep the source untouched; write cutouts to a separate `_work/assets/cutouts`
  style folder, never over the client's originals.
- **Do not measure matte quality on a synthetic gradient plate.** A flat gradient
  has no foreground/background separation, so a salient-subject model returns a
  full-frame soft alpha and every coverage sanity check reads ~1.00 — the check
  is meaningless, not reassuring. Build test fixtures with a distinct subject
  against a distinguishable background so the coverage gate actually has
  something to gate.

## Provenance

This procedure is the distilled version of the 60-detourage pass on
`E:\En rapport avec VO\Projet Spot Faso Koudoumde` (Spot « FASO KUDUUMDE »),
where 52 objects + 9 portraits were cut with `rembg / isnet-general-use` and
delivered with the masters. BiRefNet, ViTMatte, decontamination and SAM
point-prompting are the upgraded path validated afterwards on the same assets.
