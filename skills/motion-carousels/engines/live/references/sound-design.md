# Sound: `soft_bed` (numpy only, no samples, nothing harsh)

Every carousel gets **its own little piece of music**, and every slide is the next few bars of it, so swiping plays
the song straight through. The key, the chord progression, the lead instrument (marimba, kalimba, vibes or glass),
the arpeggio and the groove feel (straight, halftime, lilt) come from `carousel.json → sound`:

```json
"sound": {"seed": "Motion Design 101", "mood": "bright", "arrangement": "build"}
```
- `seed`: any text (default: the title). Change it to hear a different piece; two carousels never sound the same.
- `mood`: `bright` (cobalt default) · `warm` (tomato) · `calm` (forest) · `night` (noir: soft minor) · `dreamy` · `pop` · `lift`.
- `arrangement`: `build` (the cover is light, each slide adds a part, the last ones are full) · `steady` · `sparse`.
- optional `key`: `C D Eb F G A Bb …` to force a key.

It is all 120 BPM, so every slide is whole 2 s bars (4, 6 or 8 s) and every beat lands on the 0.5 s grid the
visuals use. There are **no hats, cymbals, ticks, clicks, beeps, glitches or whines**: every attack is at least
3 ms, notes stay under ~1.3 kHz, and the master rolls off the top at -17.5 dB RMS with a soft knee. The user
found the old groove (16th hats, claps, ticking SFX, crashes) samey and painful; don't bring those back.

`render_all.py` runs `audio/make_audio.py` and then a **sound check** (`shared/audio/metrics.py`): every slide
should read `ok` (>4 kHz energy under ~1 %, zero HF spikes, seamless loop).

## Events: what happens on screen → what you hear

In `audio/make_audio.py` (motion mode) or `extra()` (photo mode), every visual moment is one event at the exact
time it happens in `render(t)`:

```python
{"t": 2.5, "kind": "big"}                 # the slam / drop: a swell into a round boom + a chord + a shimmer
{"t": 1.0, "kind": "land", "pan": -0.4}   # a landing / bounce: the next note up the scale (runs climb by themselves)
```

| kind | sound | use it for |
| --- | --- | --- |
| `big` | swell → deep boom + chord + chime run | THE moment of a slide (one per slide) |
| `boom` | round low impact (+ a short swell into it) | secondary hits, landings with weight |
| `land` | the next lead note up the scale | bounces, letters landing, items appearing in sequence |
| `run` / `fall` | n notes up / down (`n`, `step`) | launches, things flying up / dropping in |
| `swell` | airy low-passed rise that ENDS at t (`dur`) | the lead-in to a hit, a crouch, a riser |
| `bloom` | soft air that fades out from t | exits, reveals settling |
| `whoosh` | a short soft swell (`dur`, `pan`) | movement across the frame |
| `chime` | one soft glass note | a notification, a ping, a highlight |
| `sparkle` | a quick soft run of chimes | shine sweeps, glints, success |
| `chord` | a soft electric-piano chord of the current harmony | a reveal, a card flipping |
| `lock` | a round magnetic snap + a note | snapping into place, a button press |
| `pop` | a soft pitched bloop + a note | pills, stickers, small pop-ins |
| `tok` | a soft low wooden tap (`note` = pitch) | counters, typing, even "robotic" steps |

Every event takes `level` (1 = default) and `pan` (-1 left … +1 right: pan by screen position). Older names still
work: `hit`/`impact` = boom, `sweep`/`shine` = sparkle, `tick`/`click`/`key` = tok.

Per slide you can also set `level` (0–1: how much of the band plays) and `enter` / `exit` (the groove drops in
on a slam and drains out, e.g. `"enter": 2.5, "exit": 4.5`); the pad keeps playing so it never goes silent.

## Using a real track

`carousel.json → "music": {"file": "path/to/track.wav", "bpm": 120}`: the track is retimed so a bar is exactly
2.000 s (its tempo and downbeat are measured), the loudest steady stretch is cut into one chunk per slide (the next
bar is cross-faded into each chunk's start, so it loops), and the events above play on top. Use only music the
user has the rights to: their own, a royalty-free library, or an original made locally with ACE-Step
(`shared/audio/acestep/`, free, needs an Apple Silicon Mac with 16 GB+ or an NVIDIA GPU and ~15 GB of disk:
`install_acestep.sh` once, then a `song.json` like `song.example.json` and `make_music.sh <project>`). Ask for
"120 BPM, a four-chord progression that repeats every four bars, steady from the first bar, no hi-hats, no cymbals".
A track with drums will show a few HF spikes in the sound check (`metrics.py --music` allows them); listen to it.

If the platform's own music sticker is added to the post, it may replace the slides' audio. Leave it off.
