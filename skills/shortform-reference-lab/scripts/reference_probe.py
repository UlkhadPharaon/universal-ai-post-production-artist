"""Make timecoded consecutive-frame evidence for an editorial motion review.

Requires FFmpeg/FFprobe and Pillow. Leaves the source and timestamps intact.
Image delta and mono RMS flag review points; they do not identify cuts, Foley,
speech, or sync. `start`/`end` are decoded frame indices, with end exclusive.
"""
import argparse
import array
import csv
import json
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageStat


def run(*args):
    return subprocess.run([str(a) for a in args], capture_output=True, check=True).stdout


def probe(source, out, start, end, width=168, page=30, cols=6):
    if min(start, end) < 0 or end <= start or min(width, page, cols) < 1:
        raise ValueError('Expected 0 <= start < end and positive layout values')
    source = Path(source).resolve(strict=True)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    info = json.loads(run('ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', source))
    v = next(s for s in info['streams'] if s['codec_type'] == 'video')
    a = next((s for s in info['streams'] if s['codec_type'] == 'audio'), None)
    stamp = json.loads(run('ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_frames',
                           '-show_entries', 'frame=best_effort_timestamp_time', '-of', 'json', source))['frames']
    selection = stamp[start:end]
    if not selection or len(selection) != end-start:
        raise ValueError(f'Range [{start}, {end}) exceeds {len(stamp)} decoded frames')
    origin = float(stamp[0]['best_effort_timestamp_time'])
    ts = [float(i['best_effort_timestamp_time']) for i in stamp[start:end+1]]
    if len(ts) == end-start:
        guess = float(v['duration']) + float(v.get('start_time', origin)) if 'duration' in v else ts[-1]+(ts[-1]-float(stamp[-2]['best_effort_timestamp_time']) if len(stamp)>1 else 0.)
        ts.append(guess)
    if any(y <= x for x,y in zip(ts, ts[1:])):
        raise ValueError('Non-monotonic timestamps; cannot safely align frames and RMS')
    height = round(width * int(v['height']) / int(v['width']))
    raw = run('ffmpeg', '-v', 'error', '-threads', '2', '-filter_threads', '1', '-i', source,
              '-map', '0:v:0', '-vf', f'select=between(n\\,{start}\\,{end-1}),scale={width}:{height}',
              '-frames:v', end-start, '-fps_mode', 'passthrough', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-threads', '1', '-')
    stride = width*height*3
    if len(raw) != stride * len(selection):
        raise ValueError(f'Frame count mismatch: got {len(raw)//stride}; expected {len(selection)}')
    rate = 16000
    if a is not None:
        data = array.array('h', run('ffmpeg','-v','error','-i',source,'-map','0:a:0','-ac','1','-ar',rate,'-f','s16le','-'))
        if sys.byteorder == 'big':
            data.byteswap()
        audio_origin = float(a.get('start_time', info['format'].get('start_time', 0)))
    frames = [Image.frombytes('RGB',(width,height),raw[i:i+stride]) for i in range(0,len(raw),stride)]
    rows=[]
    prev=None
    for i,im in enumerate(frames):
        gray = im.convert('L')
        delta = None if prev is None else ImageStat.Stat(ImageChops.difference(gray,prev)).mean[0]
        prev=gray
        rms=None
        if a is not None:
            lo=max(0,round((ts[i]-audio_origin)*rate)); hi=max(0,round((ts[i+1]-audio_origin)*rate))
            chunk=data[lo:hi]
            if chunk:
                rms=20*math.log10(max(1e-6,math.sqrt(sum(x*x for x in chunk)/len(chunk))/32768))
        rows.append({'frame':start+i,'relative_pts_s':round(ts[i]-origin,6),'delta_luma_proxy':None if delta is None else round(delta,2), 'rms_dbfs_mono':None if rms is None else round(rms,2)})
    gap=6
    label_h=19
    for k in range(0,len(frames),page):
        sub=frames[k:k+page]
        num_cols=min(cols,len(sub))
        sheet=Image.new('RGB',(gap+(width+gap)*num_cols, gap+(height+label_h+gap)*math.ceil(len(sub)/num_cols)), '#171613')
        draw=ImageDraw.Draw(sheet)
        for j,im in enumerate(sub):
            x=gap+j%num_cols*(width+gap); y=gap+j//num_cols*(height+label_h+gap)
            sheet.paste(im,(x,y)); row=rows[k+j]
            draw.text((x,y+height+2),f"f{row['frame']:04d}  {row['relative_pts_s']:.3f}s", fill='#f4eee2')
        sheet.save(out/f'frames_{start+k:04d}_{start+k+len(sub)-1:04d}.png')
    with (out/'timeline.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    summary={'source':source.name,'source_fps':v['r_frame_rate'],'resolution':[v['width'],v['height']],
             'decoded_frames':len(stamp),'inspected_frames':len(rows),'start_frame':start,'end_exclusive':end,
             'frame_labels':'native decoded PTS relative to first decoded frame',
             'rms_note':'mono downmix in image frame windows, not LUFS; initial stream offsets only, no correction for internal audio discontinuities',
             'strong_visual_change':sorted((r for r in rows if r['delta_luma_proxy'] is not None),key=lambda r:r['delta_luma_proxy'],reverse=True)[:6]}
    (out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(summary,ensure_ascii=False))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source'); p.add_argument('out'); p.add_argument('start',type=int); p.add_argument('end',type=int)
    p.add_argument('--width',type=int,default=168); p.add_argument('--page',type=int,default=30); p.add_argument('--cols',type=int,default=6)
    probe(**vars(p.parse_args()))
