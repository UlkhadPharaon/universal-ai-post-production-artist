# QA Doctrine — Professional Quality Assurance

Rendering a video successfully does NOT mean producing a good video. Every deliverable
passes three evidence classes, and every delivery record states which class each
finding belongs to. **Never fabricate QC results.**

## Evidence classes

1. **AUTOMATED** — deterministic measurements via tools (ffprobe, ffmpeg filters,
   file checks, schema validation). Always run.
2. **VISUAL** — frame extraction + inspection (by a vision-capable model or human).
   Run when the runtime has vision or a human reviewer is available.
3. **HUMAN** — operator approval at gates. Recorded in the status file.

## Automated check battery (run on every video deliverable)

```bash
# 1. Container & streams integrity
ffprobe -v error -show_format -show_streams <file>          # must exit 0, no warnings
# 2. Specs vs delivery record
#    duration, width, height, fps, codec, pixel_format, color space/tags
# 3. Audio measurements (if audio present)
ffmpeg -i <file> -af loudnorm=print_format=json -f null -   # integrated LUFS
ffmpeg -i <file> -af astats=metadata=1 -f null -            # true peak (dBTP)
# 4. Sync spot-check: extract frames at voice onsets vs waveform peaks
# 5. Black/frozen frame detection
ffmpeg -i <file> -vf blackdetect=d=0.5:pix_th=0.10 -f null -
ffmpeg -i <file> -vf "select='gt(scene,0.0)',metadata=print" -f null -  # freeze probe
# 6. Subtitle file validation (if sidecar): format parse, timing monotonic, no overlap
# 7. Hash & size recorded in delivery manifest
sha256sum <file>
```

**Color metadata trap (learned the hard way):** SD-range tags on HD content
(`yuvj420p`, `color_range=pc`, `color_space=bt470bg`) cause washed-out/shifted playback.
If detected: re-encode with correct conversion — do NOT just re-tag. Verify pixel
format AND tags after any corrective encode.

## Visual review battery (per artifact)

- Extract a contact sheet: `ffmpeg -i <file> -vf "fps=1/2,scale=480:-1,tile=4x4" sheet.jpg`
  (adjust density by duration). Inspect EVERY sheet.
- Check: visual hierarchy, text legibility at target size, typography consistency,
  motion quality (no jank/stutter between sampled frames), composition, color
  consistency across shots, brand compliance (palette, logo placement), artifacts
  (compression blocks, banding, wrong fonts, missing assets, placeholder text).
- For motion: extract 3–5 consecutive frame bursts at transition points; verify easing
  and continuity (no pops, no 1-frame flashes unless intentional).
- Independent reviewer agent: when the runtime supports delegation, spawn a reviewer
  with the contact sheets + brief; its findings are VISUAL class, never upgraded to
  automated or human.

## Artistic evaluation rubric (score 1–5, justify each)

| Axis | Question |
|---|---|
| Narrative clarity | Can a cold viewer state the message after one watch? |
| Visual hierarchy | Does the eye land where intended, in order? |
| Aesthetic consistency | Do all shots feel like one piece? |
| Typography | Right fonts, sizes, tracking; poster-scale where required |
| Motion quality | Purposeful motion, correct easing, no aimless drift |
| Editing rhythm | Cuts on meaning/beat; pacing matches platform norms |
| Audio sync & quality (if audio) | VO/music/SFX locked to picture; levels per spec |
| Brand compliance | Palette, fonts, logo, tone per business profile |
| CTA clarity | Is the ask explicit and platform-appropriate? |
| Export integrity | Specs match delivery record exactly |

Any axis < 3 → revision required before delivery.

## Revision protocol

1. Triage findings: blocker / major / minor / polish.
2. Map each to a workflow stage (the fix belongs where it was born).
3. Prefer SEGMENT re-render over full re-render (record in revision-request schema).
4. Re-run the affected checks only + full automated battery on the final artifact.
5. Log what failed and why → candidate skill update (learning loop).

## Platform quick-specs (verify against business profile — it overrides)

- YouTube 16:9: 1080p/4K, 24–30fps, H.264/AAC, -14 LUFS typical.
- Reels/TikTok/Shorts 9:16: 1080×1920, 30fps, safe zones for UI, captions burned-in
  or sidecar, -14 LUFS.
- Poster/thumbnail: 1280×720 (YouTube) or per business; PNG/JPG < 2MB.
- Broadcast/master (when requested): ProRes 422 HQ or DNxHR; never H.264 as master.