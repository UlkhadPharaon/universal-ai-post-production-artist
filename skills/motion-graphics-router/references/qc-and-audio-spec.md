# QC without vision + audio delivery spec

For when the vision quota is exhausted or the artifact is video (a still cannot show a freeze).
Numeric probes are stricter than an eyeball for blank/frozen detection — use them first, not as a
fallback.

## Rule out a truncated file first

Before measuring anything, `ffprobe` the file for `duration=`. A backgrounded render that outlives
its turn is killed mid-mux and leaves an MP4 with no `moov` atom — `ffprobe` reports
`Invalid data found` while the byte size still looks plausible. Re-render in the foreground rather
than QC-ing a corpse; a frozen-span or loudness number measured on a truncated file is meaningless.

## Blank-frame and frozen-span probe

Sample the delivered file, not the source. `ink` = share of pixels above a luma threshold;
`motion` = mean absolute frame-to-frame difference.

```python
import subprocess, numpy as np
from PIL import Image
prev=None; run=0; longest=0; inks=[]
for i in range(150):                      # 150 samples over the whole duration
    t=i/6.0
    subprocess.run(['ffmpeg','-y','-v','error','-ss',f'{t:.3f}','-i','final.mp4',
                    '-frames:v','1','q.png'],check=True)
    a=np.asarray(Image.open('q.png').convert('L'),dtype=np.float32)
    inks.append((a>90).mean()*100)
    if prev is not None:
        d=float(np.abs(a-prev).mean())
        if d<0.02:
            run+=1; longest=max(longest,run)
        else: run=0
    prev=a
```

Read it as:

- `min(ink) == 0` → a genuinely blank frame. A low first sample (a fade-in) is not a defect.
- `longest/6` → longest frozen span in seconds. **Anything over ~1 s is a dead hold** and reads as
  a broken render even though every frame is technically correct.
- Report the numbers; do not narrate "looks fine".

## Fixing a dead hold

A held frame is a content problem, not an encoder problem — no re-encode fixes it. Add a
continuous low-amplitude element that is period-correct for the style so the frame never fully
stops: a plotter scan line sweeping a blueprint sheet, a grain re-seed, a slow parallax drift.
Keep it under ~5 % opacity so it reads as texture, not as an effect.

## Audio spec that survives AAC

Target for web delivery: **-14 LUFS integrated, true peak ≤ -1.0 dBFS** (phone playback, no
clipping on transcode).

Single-pass `loudnorm` does NOT hold the peak once AAC encoding adds overshoot — measured
+1.3 dBTP after a pass that claimed -1.5. `alimiter` after `loudnorm` also failed to hold in the
same chain. What worked, verified on the delivered file:

```bash
# 1. measure the source
ffmpeg -hide_banner -i picture.mp4 -i score.wav -c:v copy -c:a aac \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json" -f null -
# 2. mux with a plain gain trim, then MEASURE the result
ffmpeg -y -i picture.mp4 -i score.wav -c:v copy -c:a aac -b:a 256k -ar 48000 \
  -af "volume=-1.2dB" -movflags +faststart final.mp4
ffmpeg -nostats -i final.mp4 -af ebur128=peak=true -f null - 2>&1 | tail -13
```

Trim gain in 0.5 dB steps until the measured result lands in spec. Do not trust the filter's own
claim — only the `ebur128` summary on the muxed file counts. Encoding at 256 kbps (not 192) and
48 kHz keeps the overshoot small enough for a single trim to land it.

## Reading the ebur128 summary

```
    I:         -15.3 LUFS     <- integrated, target -14 ±1
    LRA:        2.0 LU
    Peak:      -1.5 dBFS     <- true peak, must be <= -1.0
```