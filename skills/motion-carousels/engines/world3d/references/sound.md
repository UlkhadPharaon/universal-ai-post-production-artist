# Sound — soft, musical, one piece of music through the whole carousel

Each slide's MP4 carries its own 8 s loop (exactly 4 bars at 120 BPM), so it loops cleanly in the feed, and the
slides are consecutive pieces of ONE piece of music, so swiping plays it through. The user's taste (and most people's
ears): warm and rounded. **Never** ticks, clicks, beeps, glitches, hi-hats or crashes; every attack ≥ 3 ms; very
little energy above 4–6 kHz; master around −17.5 dB RMS with a soft knee, no squashing.

## Option A — a real track (best): `tools/audio/song_loops.py`
```bash
ENGINE/scripts/py tools/audio/song_loops.py audio/track.wav [--bpm 120] [--start auto|<s>] [--events audio/events.json]
```
Finds the beat grid + downbeats, resamples so a bar is exactly 2.000 s, picks the strongest run of 24 bars, gives
slide N bars 4N-3..4N (cross-fading the next bar into each loop point), adds soft accents, masters, and writes
`audio/out/<slide>.wav` + `src/assets/audio/<slide>.webm` + `audio/take.json`. The track: an instrumental near 120 BPM
in 4/4 that the user owns, or an original made locally with ACE-Step (if the skill's music tools are installed: a
score-mode song.json with `"bpm": 120`, `"instrumental": true`, a 4-bar chord loop, "soft rounded high end, no harsh
cymbals, no hi-hats", 60+ s). Pick takes by measurement: steady per-bar loudness, a major key for upbeat brands, low
energy above 6 kHz (`tools/audio/metrics.py`). ENCORE went further: demucs stems, adding a band member per swipe.

## Option B — no track: `tools/audio/soft_bed.py`
```bash
ENGINE/scripts/py tools/audio/soft_bed.py --prog bright|warm|night|lift [--root D] [--hit 4.0] [--events audio/events.json]
```
One progression in one key on every slide (pads, soft FM keys, marimba arps, round sub, click-free kick, low brush),
arranged to grow from the hook to the finale, a round boom + chord on each slide's big moment. For a bespoke mix copy
it to `audio/make_audio.py` and write each slide by hand with `tools/audio/soft.py` (see `examples/dental/audio/`).

## Accents (`audio/events.json`, both options)
`{"03-build": [{"t": 3.9, "kind": "swell"}, {"t": 4.0, "kind": "boom"}, {"t": 6.0, "kind": "bloop"}]}` — kinds:
boom, bigboom, swell (rises INTO t), bloom (blooms out of t), chime, sparkle, pluck, bloop, keys. Put them on the
visual hits (read them off the slides' `update(t)`). Fewer is better.

## Check, embed, mux
`ENGINE/scripts/py tools/audio/metrics.py audio/out/*.wav` (>4 kHz ≈ 0.3–1 %, 0 HF-spike windows, small seam jump) →
`node build.mjs` (embeds the webm for the in-page player) → after rendering `node tools/mux.mjs` (AAC onto each MP4).
You can't listen: report the numbers and ask the user to listen on their phone before posting.
