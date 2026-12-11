"""Give a world2d carousel its sound: a soft piece of music made for THIS carousel (shared/audio/soft_bed.py),
one window of the song per slide so swiping plays it through, with the slide's impacts as musical hits.
Then puts the sound on renders/slide-NN.mp4 (render the videos first).

  <engine>/scripts/py <engine>/scripts/add_sound.py <project> [--mood warm] [--seed "Brand"] [--song track.wav]

moods: bright warm calm dreamy pop lift night (default: picked from the brand name). --song uses a real ~120 BPM
track (theirs, or an ACE-Step take) instead of the synth bed. Soft only: no ticks, hats or glitches.
"""
import argparse, json, subprocess, sys
from pathlib import Path

ENGINE = Path(__file__).resolve().parents[1]
SHARED = ENGINE.parent.parent / 'shared' / 'audio'

ap = argparse.ArgumentParser()
ap.add_argument('project'); ap.add_argument('--mood'); ap.add_argument('--seed'); ap.add_argument('--song')
ap.add_argument('--arrangement', default='build'); ap.add_argument('--no-mux', action='store_true')
a = ap.parse_args()
P = Path(a.project).expanduser().resolve()
(P / 'audio').mkdir(exist_ok=True)
subprocess.run(['node', str(P / 'tools/capture.mjs'), 'hits', str(P / 'audio')], check=True)
H = json.load(open(P / 'audio/hits.json'))
loop = float(H['loop'])

slides = []
for i, s in enumerate(H['slides']):
    ev = []
    shakes = sorted(s['shakes'], key=lambda x: -x[1])
    for j, (t, amp) in enumerate(shakes[:4]):           # the biggest impacts only, as notes / booms
        if t >= loop - 0.05: continue
        kind = 'big' if j == 0 and amp >= 18 else 'boom' if amp >= 14 else 'land'
        ev.append({'t': round(float(t), 3), 'kind': kind, 'level': round(min(1.0, 0.45 + amp / 40), 2)})
    for t, a_ in s['flashes']:
        if a_ >= 0.4 and all(abs(e['t'] - t) > 0.08 for e in ev): ev.append({'t': round(float(t), 3), 'kind': 'chime', 'level': 0.5})
    slides.append({'name': f'slide-{i + 1:02d}', 'dur': loop, 'events': sorted(ev, key=lambda e: e['t'])})
spec = {'seed': a.seed or f"{H.get('brand', '')} {H.get('title', '')}".strip() or P.name, 'arrangement': a.arrangement, 'slides': slides}
if a.mood: spec['mood'] = a.mood
json.dump(spec, open(P / 'audio/spec.json', 'w'), indent=1)

cmd = [sys.executable, str(SHARED / 'soft_bed.py'), str(P / 'audio/spec.json'), '--out', str(P / 'audio/out')]
if a.song: cmd += ['--song', a.song]
subprocess.run(cmd, check=True)
subprocess.run([sys.executable, str(SHARED / 'metrics.py')] + (['--music'] if a.song else []) + [str(P / f"audio/out/{s['name']}.wav") for s in slides])

if not a.no_mux:
    for s in slides:
        v, w = P / f"renders/{s['name']}.mp4", P / f"audio/out/{s['name']}.wav"
        if not v.exists(): print(f'  (no {v.name} yet: render the videos, then run this again)'); continue
        tmp = v.with_name(v.stem + '.tmp.mp4')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(v), '-i', str(w), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
        tmp.replace(v); print(f'  {v}  + sound')
