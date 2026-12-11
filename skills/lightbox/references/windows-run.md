# The validated Windows run

Machine: Windows 11 laptop, RTX 3050 4 GB, node 24, Python 3.10.5 at `%LOCALAPPDATA%\Programs\Python\Python310\python.exe`, ffmpeg 9 via winget links on PATH. The whole pipeline ran end-to-end.

## Setup

- `LB setup` finds the base Python through the `py` launcher (`py -3.10`) or the Python310 path candidate; it then owns `~/.lightbox/venv` (numpy, opencv-python-headless, pillow, soundfile, faster-whisper).
- Models download on first use: `small.en` (~480 MB), the multilingual `small` when `--lang fr` is used (~480 MB more), the person cut-out model and HyperFrames 0.10.0's Chrome (~200 MB). Budget ~2 GB and ~20 minutes.
- `LB selftest` prints SELFTEST OK — a 5-second bust take through cut/frame/matte/sprites/build/mix/render/colour. Run it once per machine before a real job.

## Costs on this class of GPU

- A DOM-only edit (no WebGL) renders ~1116 frames (37 s at 30 fps) in about 15 minutes.
- three.js object scenes cost ~6 s per frame at calibration; HyperFrames drops to 1-3 workers when it measures that. Prefer DOM/SVG-drawn objects and keep 3D scenes to zero or one.
- Long steps (setup, selftest, matte, final) outlive a terminal call: spawn detached (`node -e` with `spawn(..., {detached:true})` + `unref()`), log to a file, poll the log.

## Pitfalls seen once

- `LB look` can die with EPERM on its `rm` of `work/look` when a still file is locked. Delete the folder from the terminal, re-run.
- Every `look` run deletes the previous stills — copy out frames you still need for comparison.
- The mux writes `out/<name>.mp4` as h264 yuv420p **bt709 / tv**, 30 fps, AAC 320 k, `-movflags +faststart` — verify with ffprobe before delivery.

## Sideways take recipe

A landscape file whose content is portrait (camera held sideways, no rotate tag):

```bash
ffmpeg -y -i take.MOV -vf "transpose=2,scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int" \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:v libx264 -crf 10 -preset slow -pix_fmt yuv420p -c:a pcm_s16le raw/take.mp4
```

`transpose=1` (clockwise) vs `transpose=2` (counter-clockwise): render one frame each way and look — do not guess from metadata. Colour tags on phone files are often mixed (`color_primaries=bt709` + `color_space=smpte170m` + `yuvj420p`); normalize once here and the pipeline's own `source_colour` sees a plain bt709 tv take.
