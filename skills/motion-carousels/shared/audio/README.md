# shared/audio — soft, musical, loop-exact sound for every carousel engine ($0, numpy + ffmpeg)

The user found the old carousel groove (16th hats, claps, tick/glitch/beep/whine SFX, a crash on every drop)
"the same for every carousel" and "painful to my ears". Everything here replaces it:

- `soft_bed.py` — a little piece of music per carousel (key, chords, lead instrument, groove feel picked from a
  seed), 120 BPM, one window of the song per slide so swiping plays it through, every window a seamless loop.
  Visual events become musical events (notes up the scale, soft chimes, swells, round booms). No hats, cymbals,
  ticks or clicks; attacks ≥ 3 ms; master -17.5 dB RMS with a soft top roll-off and a soft knee.
- `metrics.py` — RMS, >4 kHz / >6 kHz energy, HF spikes, loop seam. Targets: >4k under ~1 %, 0 spikes, seam ok.
- `acestep/` — optional: an original track made locally with ACE-Step 1.5 (MIT), then cut into slide chunks.

## Use it from any engine
```bash
PY=python3   # any Python 3.9+ with numpy (e.g. engines/live/scripts/py)
$PY shared/audio/soft_bed.py spec.json --out <project>/audio/out        # one WAV per slide
$PY shared/audio/soft_bed.py --slides 6 --loop 8 --seed "Brand name" --mood bright --out <project>/audio/out   # bed only
$PY shared/audio/soft_bed.py spec.json --song <take.wav> --out …        # a real track instead of the synth bed
$PY shared/audio/metrics.py <project>/audio/out/*.wav                    # exit 1 if anything is harsh / not looping
```
spec.json:
```json
{"seed": "Ember & Bun", "mood": "warm", "arrangement": "build",
 "slides": [{"name": "slide-01", "dur": 8, "events": [{"t": 4.0, "kind": "big"}, {"t": 1.0, "kind": "land", "pan": -0.4}]},
            {"name": "slide-02", "dur": 8, "level": 0.7, "events": [{"t": 2.5, "kind": "boom"}]}]}
```
moods: bright warm calm dreamy pop lift night · arrangement: build steady sparse · per slide: dur (whole 2 s bars),
level 0–1, enter/exit (groove only between these times), events. Event kinds: big boom land run fall swell bloom
whoosh chime sparkle chord lock pop tok (each with t, level, pan; swell/bloom/whoosh take dur; run/fall/sparkle take
n, step). As a module: `from soft_bed import Kit, render_slides`.

## Put the sound on silent MP4s (one line per slide)
```bash
ffmpeg -y -i slide-01.mp4 -i audio/out/slide-01.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart slide-01-sound.mp4
```
All slides of a folder (names must match: `renders/slide-01.mp4` ↔ `audio/out/slide-01.wav`):
```bash
for v in renders/slide-*.mp4; do n=$(basename "$v" .mp4); ffmpeg -v error -y -i "$v" -i "audio/out/$n.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "renders/$n-sound.mp4"; done
```
Make the WAVs exactly the slide length (the spec's `dur` = the video loop length), so the loop stays seamless.

## ACE-Step (optional, local, free)
Needs an Apple Silicon Mac with 16 GB+ (or an NVIDIA GPU, 6 GB+) and ~15 GB of disk; reuses an existing install
(ACE_STEP_DIR, ~/.motion-carousels/acestep_path, ~/.vox-style-video/acestep_path, ~/.one-prompt-mv/…).
```bash
bash shared/audio/acestep/install_acestep.sh                 # once (~11 GB of models)
cp shared/audio/acestep/song.example.json <project>/audio/song.json   # edit the caption; keep 120 BPM, 4-bar loop, no hats
bash shared/audio/acestep/make_music.sh <project>             # → <project>/audio/takes/seed<N>.wav, ~1–2 min per take
$PY shared/audio/soft_bed.py spec.json --song <project>/audio/takes/seed11.wav --out <project>/audio/out
$PY shared/audio/metrics.py --music <project>/audio/out/*.wav   # drums make a few HF transients: allowed with --music
```
make_music.sh refuses to start with < 10 GB free disk (a 16 GB machine needs the swap or it can restart).
Pick takes by ear when the user can listen; otherwise by measurement (lowest >6 kHz, steady bar loudness, major key
for upbeat brands). Ask the caption for "a four-chord progression that repeats every four bars, steady from the
first bar, no intro, no breakdown, no hi-hats, no cymbals, soft rounded high end".
