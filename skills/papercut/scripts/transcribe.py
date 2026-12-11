#!/usr/bin/env python3
"""Word times for the voice: transcribe.py <voice.wav> [out.json] [model]
Writes [{"w": word, "s": start, "e": end}, ...] (the format build_band.py and the examples use).
Uses faster-whisper (installed by setup.sh). Default model: small (good word times, runs on a laptop CPU).
Whisper merges short words and can start a word ~0.1-0.3 s early: check the starts on the waveform before you plan."""
import json, sys
from faster_whisper import WhisperModel

src = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else 'work/words.json'
name = sys.argv[3] if len(sys.argv) > 3 else 'small'
model = WhisperModel(name, device='cpu', compute_type='int8')
try:
    segments, info = model.transcribe(src, word_timestamps=True, vad_filter=False)
except TypeError:
    # PyAV >= 15 on some installs (e.g. Python 3.14) dropped av.open(metadata_errors=...):
    # decode with soundfile and hand faster-whisper a 16 kHz float32 array instead.
    import soundfile as sf
    from scipy.signal import resample_poly
    from math import gcd
    a, sr = sf.read(src)
    if a.ndim > 1:
        a = a.mean(1)
    if sr != 16000:
        g = gcd(sr, 16000)
        a = resample_poly(a, 16000 // g, sr // g)
    import numpy as np
    segments, info = model.transcribe(np.asarray(a, dtype=np.float32), word_timestamps=True, vad_filter=False)
words = [{'w': w.word.strip(), 's': round(w.start, 3), 'e': round(w.end, 3)}
         for seg in segments for w in (seg.words or []) if w.word.strip()]
json.dump(words, open(out, 'w'), indent=0)
print(f'{len(words)} words ({info.language}) -> {out}')
