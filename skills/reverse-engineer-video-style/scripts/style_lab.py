"""Evidence and comparison helpers; Hermes and the orchestrator own execution."""
import argparse
import bisect
import csv
import hashlib
import json
import math
import re
import shutil
import statistics
import subprocess
import tempfile
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXT = {'.mp4','.mov','.mkv','.webm','.mxf','.avi','.m4v','.mpg','.mpeg','.ts','.m2ts','.wmv','.flv','.ogv','.vob','.3gp','.mts','.dv'}
SUB = {'.srt','.vtt','.ass','.ssa','.ttml'}
METHOD = 'rgb-block-delta-v1'


def need(ok, msg):
    if not ok: raise ValueError(msg)


def cmd(*args, timeout=300):
    p = subprocess.run([str(a) for a in args], capture_output=True, timeout=timeout)
    need(p.returncode == 0, f'{args[0]} ({p.returncode}): {p.stderr.decode(errors="replace")[-1800:]}')
    return p


def read(p):
    return json.loads(Path(p).read_text(encoding='utf-8-sig'))


def put(p, obj):
    p = Path(p)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False)+'\n', encoding='utf8')


def sha(p):
    with Path(p).open('rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()


def rel_file(root, loc):
    root = Path(root).resolve()
    p = (root / loc).resolve()
    need(p.is_relative_to(root) and p.is_file(), f'missing or out-of-scope evidence: {loc}')
    return p


def ingest(source, out):
    source = Path(source).resolve(strict=True); out = Path(out).resolve()
    need(not source.is_dir() or not out.is_relative_to(source), 'workspace must be outside source directory')
    out.mkdir(parents=True, exist_ok=True)
    dest = out/'reference-manifest.json'; need(not dest.exists(), 'manifest exists; use a new run directory')
    paths = sorted((p for p in source.rglob('*') if p.is_file()), key=str) if source.is_dir() else [source]
    rows, rejected, skipped = {}, [], []
    for p in paths:
        if source.is_dir() and not p.resolve().is_relative_to(source):
            rejected.append({'path': str(p), 'reason':'link resolves outside input directory'}); continue
        if source.is_dir() and p.suffix.lower() not in EXT:
            skipped.append(str(p)); continue
        try:
            meta = json.loads(cmd('ffprobe','-v','error','-show_streams','-show_format','-of','json',p,timeout=30).stdout)
            streams = meta['streams']
            v = next((s for s in streams if s['codec_type']=='video' and not s.get('disposition',{}).get('attached_pic')), None)
            need(v and v.get('width',0)>0 and v.get('height',0)>0, 'no decodable video stream reported')
            st = p.stat(); digest = sha(p); uid = 'src-'+digest[:20]
            captions = [str(q) for q in paths if q.parent==p.parent and (q.stem==p.stem or q.stem.startswith(p.stem+'.')) and q.suffix.lower() in SUB and (not source.is_dir() or q.resolve().is_relative_to(source))]
            if source.is_file():
                captions = [str(q) for q in p.parent.iterdir() if q.is_file() and q.resolve().parent==p.parent and q.suffix.lower() in SUB and (q.stem==p.stem or q.stem.startswith(p.stem+'.'))]
            if uid not in rows:
                rows[uid] = dict(id=uid, sha256=digest, bytes=st.st_size, mtime_ns=st.st_mtime_ns, sources=[], video_index=v['index'], metadata=meta, subtitle_sidecars=[])
            rows[uid]['sources'].append(str(p))
            rows[uid]['subtitle_sidecars'] = sorted(set(rows[uid]['subtitle_sidecars']+captions))
        except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as e:
            rejected.append({'path': str(p), 'reason':str(e)})
    result = dict(schema=1, root=str(source), timestamp_utc=datetime.now(timezone.utc).isoformat(), references=list(rows.values()), skipped=skipped, rejected=rejected, scope='Ingest only: family grouping and style intent require Review/Study.')
    put(dest,result)
    need(rows, f'no usable video; inventory saved to {dest}')
    return dict(manifest=str(dest), unique=len(rows), rejected=len(rejected), skipped=len(skipped))


def frame_clock(p, idx, tb):
    obj = json.loads(cmd('ffprobe','-v','error','-select_streams',idx,'-show_frames','-show_entries',
                         'frame=best_effort_timestamp,duration,pkt_duration','-of','json',p).stdout)
    rows = obj.get('frames', [])
    need(rows and all('best_effort_timestamp' in r for r in rows), 'missing decoded PTS')
    ticks = [int(r['best_effort_timestamp']) for r in rows]
    need(all(b>a for a,b in zip(ticks,ticks[1:])), 'non-increasing decoded PTS; route a specialist')
    dt = int(rows[-1].get('duration',rows[-1].get('pkt_duration',0)))
    need(dt>0 or len(ticks)>1, 'unknown final frame duration')
    end = float((ticks[-1]-ticks[0]+(dt if dt>0 else ticks[-1]-ticks[-2]))*tb)
    return ticks, [float((i-ticks[0])*tb) for i in ticks], end, bool(dt>0)


def percentile(vals, r):
    a=sorted(vals); pos=(len(a)-1)*r; lo=int(pos); hi=math.ceil(pos)
    return a[lo]+(a[hi]-a[lo])*(pos-lo)


def stats(spans, dur):
    lengths=[b-a for a,b in spans]
    return dict(shot_count=len(lengths), cuts_per_min=60*(len(lengths)-1)/dur,
                mean_shot_s=statistics.mean(lengths), median_shot_s=statistics.median(lengths),
                p10_shot_s=percentile(lengths,.1), p90_shot_s=percentile(lengths,.9))


def finish_sheets(out, picks, stamp, stub):
    from PIL import Image, ImageDraw
    for begin in range(0,len(picks),24):
        page=picks[begin:begin+24]; cols=min(4,len(page)); w,h=page[0][1].size
        board=Image.new('RGB',(cols*(w+6),math.ceil(len(page)/cols)*(h+22)),'#171923'); d=ImageDraw.Draw(board)
        for j,(i,im) in enumerate(page):
            x=j%cols*(w+6); y=j//cols*(h+22); board.paste(im,(x,y))
            d.text((x+2,y+h+2),f'f{i} | {stamp[i]:.3f} s',fill='white')
        board.save(out/f'{stub}-{1+begin//24:03}.png')


def measure(manifest, uid, dest, block_threshold, global_threshold):
    from PIL import Image, ImageChops, ImageStat
    root = Path(dest).resolve(); need(not root.exists(), 'measurement workspace must be new; preserve prior revision')
    need(0 < block_threshold < 255 and 0 < global_threshold < 255, 'thresholds must be in (0,255)')
    match = next((x for x in read(manifest)['references'] if x['id']==uid),None)
    need(match is not None, 'reference ID not in manifest')
    src=Path(match['sources'][0]); idx=match['video_index']; meta=match['metadata']
    need(sha(src)==match['sha256'], 'source content drift; ingest again')
    v=next(s for s in meta['streams'] if s['index']==idx); tb=Fraction(v['time_base'])
    pts, t, duration, exact_end=frame_clock(src,idx,tb)
    width=240; height=max(8,min(384,round(width*v['height']/v['width'])))
    boxes=[(x*width//8,y*height//6,(x+1)*width//8,(y+1)*height//6) for y in range(6) for x in range(8)]
    # Fixed indices target elapsed times without converting the stream to CFR.
    def nearest(target):
        j=min(len(t)-1,bisect.bisect_left(t,target))
        return j-1 if j and abs(t[j-1]-target)<abs(t[j]-target) else j
    overview=sorted({nearest(t[-1]*i/23) for i in range(24)})
    hook=sorted({nearest(min(t[-1],i/10)) for i in range(21)})
    wanted=set(overview+hook)
    root.mkdir(parents=True); (root/'evidence').mkdir()
    cuts=[]; changes=[]; saved={}; last=None; need_neighbors=set(); last_local_sample=-1.
    def store(i, im):
        loc=f'evidence/f{i:07}.png'
        if i not in saved: im.save(root/loc); saved[i]=loc
        return loc
    args=['ffmpeg','-v','error','-nostdin','-noautorotate','-threads','2','-i',str(src),'-map',f'0:{idx}',
          '-an','-sn','-vf',f'scale={width}:{height}:flags=area','-filter_threads','1',
          '-fps_mode','passthrough','-pix_fmt','rgb24','-threads','1','-f','rawvideo','-']
    with tempfile.TemporaryFile() as err, (root/'frame-metrics.csv').open('w',newline='',encoding='utf8') as log:
        writer=csv.writer(log); writer.writerow(['frame','pts_tick','elapsed_s','mean_rgb_delta','peak_block_delta','changed_block_share','mean_luma_proxy'])
        with subprocess.Popen(args, stdout=subprocess.PIPE, stderr=err) as p:
            try:
                stride=width*height*3
                for i, ti in enumerate(t):
                    raw=p.stdout.read(stride)
                    need(len(raw)==stride,f'decoded frame count mismatch at {i}')
                    im=Image.frombytes('RGB',(width,height),raw)
                    mean=peak=share=0.; ranked=[]
                    if last is not None:
                        delta=ImageChops.difference(im,last)
                        mean=statistics.mean(ImageStat.Stat(delta).mean)
                        if mean > .15:
                            vals=[statistics.mean(ImageStat.Stat(delta.crop(b)).mean) for b in boxes]
                            ranked=[j for j,n in enumerate(vals) if n>=block_threshold]
                            peak=max(vals); share=len(ranked)/len(vals)
                    # Separate detectors: broad steps vs local visual changes. Neither assigns semantics.
                    c=mean>=global_threshold and share>=.5
                    local=peak>=block_threshold and share<.5
                    if c or local:
                        pair=['frame-metrics.csv']
                        if (c or ti-last_local_sample>=.25) and len(saved)<800:
                            pair.extend([store(i-1,last),store(i,im)]); need_neighbors.add(i+1)
                            if local: last_local_sample=ti
                        cand=dict(frame=i,pts_tick=pts[i],elapsed_s=ti,evidence=pair,mean_delta=round(mean,4),peak_block=round(peak,4),block_share=share,status='candidate')
                        if c: cuts.append(dict(id=f'cut-{i}',**cand))
                        if local: changes.append(dict(id=f'evt-{i}',kind='local_visual_change',blocks=ranked,**cand))
                    if i in wanted or i in need_neighbors: store(i,im)
                    writer.writerow([i,pts[i],f'{ti:.9f}',f'{mean:.5f}',f'{peak:.5f}',f'{share:.5f}',f'{ImageStat.Stat(im.convert("L")).mean[0]:.4f}'])
                    last=im
                need(not p.stdout.read(1), 'more decoded frames than PTS rows')
                if p.wait(timeout=30):
                    err.seek(0); raise ValueError(err.read().decode(errors='replace')[-1800:])
            finally:
                if p.poll() is None: p.kill()
    need(sha(src)==match['sha256'], 'source mutated while measuring')
    cuts_at=[0,*[x['frame'] for x in cuts],len(t)]
    shots=[dict(start_frame=a,end_exclusive=b,start_s=t[a],end_s=(t[b] if b<len(t) else duration)) for a,b in zip(cuts_at,cuts_at[1:])]
    def get(ids): return [(i,Image.open(root/saved[i]).convert('RGB')) for i in ids]
    finish_sheets(root,get(overview),t,'overview'); finish_sheets(root,get(hook),t,'hook')
    # Candidate-edge sheets use exactly the preceding/following decoded frames, not approximate seeks.
    for k in ('cut','event'):
        group=cuts if k=='cut' else changes
        ids=sorted({i for x in group for i in range(x['frame']-1,x['frame']+2) if i in saved})
        for begin in range(0,len(ids),96):
            finish_sheets(root,get(ids[begin:begin+96]),t,f'{k}-edges-{begin//96:03}')
    audio=next((s for s in meta['streams'] if s['codec_type']=='audio'), None)
    audio_doc={'status':'absent'}
    if audio:
        try:
            a=cmd('ffmpeg','-v','info','-nostdin','-i',src,'-map',f'0:{audio["index"]}','-vn','-af','ebur128=peak=true','-f','null','-').stderr.decode(errors='replace')
            need('Summary:' in a,'missing EBU R128 summary'); summary=a.rsplit('Summary:',1)[-1].strip()
            (root/'audio-ebur128.txt').write_text(summary,encoding='utf8')
            audio_doc={'status':'mix_measured','stream_index':audio['index'],'evidence':'audio-ebur128.txt','limitations':['No sound-event labels or audio synchronization inferred from mix loudness.']}
        except (ValueError, subprocess.TimeoutExpired) as e: audio_doc={'status':'unavailable','reason':str(e)}
    header=dict(schema=1, source_id=uid, method=METHOD, time_base=str(tb), origin_pts=pts[0], duration_s=duration, final_frame_duration_measured=exact_end, frame_count=len(t))
    put(root/'shot-timeline.json',dict(header,status='candidate',boundaries=cuts,shots=shots))
    put(root/'visual-events.json',dict(header,status='candidate',events=changes))
    put(root/'audio-events.json',audio_doc)
    put(root/'transcript.json',{'status':'not_extracted','sidecars':match['subtitle_sidecars'],'embedded':[s['index'] for s in meta['streams'] if s['codec_type']=='subtitle']})
    for kind in ('transition','motion'):
        put(root/f'{kind}-analysis.json',{'status':'semantic_review_required','candidate_sources':['shot-timeline.json','visual-events.json','frame-metrics.csv']})
    result=dict(header, thresholds=dict(block=block_threshold,global_mean=global_threshold), proxy=[width,height],
                candidate_stats=stats([(s['start_s'],s['end_s']) for s in shots],duration), image_evidence_count=len(saved),
                local_change_candidates=len(changes), evidence=['frame-metrics.csv','overview-001.png','hook-001.png'],
                limitations=['Only candidate boundaries; full-frame flashes and overlays may score as cuts.',
                             'Local changes are per-frame evidence, not semantic event intervals.',
                             'Analysis uses coded orientation; display rotation/SAR remain in manifest metadata.',
                             'Luma proxy is reduced RGB converted to grayscale, not calibrated luminance.'])
    put(root/'measurements.json',result)
    return result


def review(folder, decision, dest):
    folder=Path(folder); doc=read(decision); m=read(folder/'measurements.json')
    need(doc['mode'] in ('active_image_review','human_verified','measured_only'),'invalid review mode')
    need(doc['source_id']==m['source_id'],'review source mismatch')
    with (folder/'frame-metrics.csv').open(newline='',encoding='utf8') as f: clock=list(csv.DictReader(f))
    boundaries=[]; events=[]; seen=set()
    candidates={x['frame'] for x in read(folder/'shot-timeline.json')['boundaries']}
    rejected=doc['rejected_cut_frames']
    need(all(type(i) is int for i in rejected) and len(set(rejected))==len(rejected) and set(rejected)<=candidates,'invalid rejected cut frame set')
    for item in doc['observations']:
        i=item['start_frame']; z=item['end_frame']; key=item['id']; state=item['status']; kind=item['kind']
        need(type(i) is int and type(z) is int and 0<=i<=z<len(clock),'invalid reviewed frame span')
        need(kind in ('cut','visual','transition','audio','narrative') and key not in seen,'invalid kind or duplicate observation'); seen.add(key)
        need(state in ('observed','measured','inferred','hypothesis','unknown'),'invalid review state')
        need(state!='observed' or doc['mode']!='measured_only','visual observations require image/human review')
        need(isinstance(item['note'],str) and item['note'].strip() and isinstance(item['evidence'],list) and bool(item['evidence']), 'observation requires note and evidence')
        for e in item['evidence']: rel_file(folder,e)
        entry=dict(item,start_s=float(clock[i]['elapsed_s']),end_s=float(clock[z]['elapsed_s']),start_pts=int(clock[i]['pts_tick']),end_pts=int(clock[z]['pts_tick']))
        if kind=='cut' and state=='observed':
            need(i==z and 0<i<len(clock), 'cut must specify one boundary after frame zero'); boundaries.append(entry)
        if kind!='cut': events.append(entry)
    cut_at={o['start_frame'] for o in boundaries}; need(len(cut_at)==len(boundaries),'duplicate reviewed cut')
    need(not cut_at.intersection(rejected),'same cut accepted and rejected')
    review_complete=(doc['mode']!='measured_only' and not (candidates-cut_at-set(rejected)) and doc.get('full_sequence_checked') is True)
    times=[0.,*sorted(o['start_s'] for o in boundaries),m['duration_s']]
    result=dict(schema=1, source_id=m['source_id'], method=m['method'], thresholds=m['thresholds'], mode=doc['mode'],
                shots_reviewed=review_complete, rejected_cut_frames=rejected, unresolved_cut_frames=sorted(candidates-cut_at-set(rejected)),
                duration_s=m['duration_s'], boundaries=boundaries,events=events, uncertainties=doc['uncertainties'],
                metrics=(dict(stats(list(zip(times,times[1:])),m['duration_s']), visual_events_per_min=60*sum(x['kind']=='visual' and x['status']=='observed' for x in events)/m['duration_s']) if review_complete and doc.get('visual_event_inventory_checked') is True else stats(list(zip(times,times[1:])),m['duration_s']) if review_complete else {}))
    put(dest,result); return {k:result[k] for k in ('source_id','shots_reviewed','unresolved_cut_frames','metrics')}


def validate_dna(path, review_paths):
    from jsonschema import Draft202012Validator
    dna=read(path); schema=read(ROOT/'references/style-dna.schema.json')
    v=Draft202012Validator(schema); errors=list(v.iter_errors(dna)); need(not errors, 'DNA schema: '+(str(errors[0].json_path)+': '+errors[0].message if errors else ''))
    reviews={}
    for p in review_paths:
        d=read(p); need(d['source_id'] not in reviews,'duplicate reviewed source'); reviews[d['source_id']]=d
    need(set(dna['sources'])==set(reviews),'DNA sources and source reviews differ')
    keyed={(sid,e['id']):e for sid,r in reviews.items() for e in r['boundaries']+r['events']}
    for name, d in dna['domains'].items():
        anchors=[keyed.get((x['source_id'],x['observation_id'])) for x in d['evidence']]
        need(all(x is not None for x in anchors),f'{name}: unresolved domain evidence')
        if d['status']=='supported':
            need(anchors and all(x['status'] in ('observed','measured') for x in anchors),f'{name}: supported domain needs reviewed evidence')
    records=dna['rules']+dna['devices']
    for seq in (dna['rules'],dna['devices'],dna['rubric']): need(len({x['id'] for x in seq})==len(seq),'duplicate DNA ID')
    devices={d['id'] for d in dna['devices']}; rules={r['id'] for r in dna['rules']}
    for x in records:
        refs=[keyed.get((e['source_id'], e['observation_id'])) for e in x['evidence']]
        need(all(r is not None for r in refs),f'{x["id"]}: unresolved evidence pointer')
        if x.get('status')=='essential':
            need(all(r.get('status') in ('observed','measured') for r in refs),f'{x["id"]}: essential rule uses unverified evidence')
            need(len({e['source_id'] for e in x['evidence']})>=2 or len({e['observation_id'] for e in x['evidence']})>=2, f'{x["id"]}: essential rule needs repeated support')
    for rule in dna['rules']: need(set(rule['devices'])<=devices,'rule references unknown device')
    for criterion in dna['rubric']: need(set(criterion['rules'])<=rules,'rubric references unknown rule')
    return dna


def evaluate(reference, pilot, rubric, dest, qualitative):
    refs=[read(p) for p in reference]; draft=read(pilot); tests=read(rubric); judgments=read(qualitative) if qualitative else {}
    need(isinstance(tests,list) and tests and len({r['id'] for r in tests})==len(tests),'rubric is empty or has duplicate IDs')
    need(draft['source_id'] not in {r['source_id'] for r in refs},'pilot must be different media')
    comparable=all(r['method']==draft['method'] and r['thresholds']==draft['thresholds'] for r in refs)
    rows=[]
    for criterion in tests:
        key=criterion.get('metric'); tid=criterion['id']; out=dict(id=tid,status='not_evaluated',required=criterion['required'],reason='review evidence absent')
        if key:
            vals=[r.get('metrics',{}).get(key) for r in refs]; val=draft.get('metrics',{}).get(key); tol=criterion['absolute_tolerance']
            need(type(tol) in (int,float) and math.isfinite(tol) and tol>=0,'invalid metric tolerance')
            if not comparable: out['reason']='measurement method or settings differ'
            elif val is not None and all(v is not None for v in vals):
                lo,hi=min(vals),max(vals); delta=max(lo-val,val-hi,0)
                out.update(status='pass' if delta<=tol+1e-9 else 'fail',metric=key,reference_range=[lo,hi], pilot=val,distance=delta, absolute_tolerance=tol,reason='distance outside reference range, in metric units')
        elif tid in judgments:
            verdict=judgments[tid]; needed={r['source_id'] for r in refs}|{draft['source_id']}
            obs={(r['source_id'],e['id']) for r in refs+[draft] for e in r['boundaries']+r['events'] if e['status'] in ('observed','measured')}
            evidence=verdict['evidence']; need(verdict['status'] in ('pass','fail') and verdict['layer1'].strip() and verdict['layer2'].strip(), f'{tid}: invalid qualitative judgment')
            need({e['source_id'] for e in evidence}==needed and all((e['source_id'],e['observation_id']) in obs for e in evidence), f'{tid}: evidence must resolve across both works')
            out.update(verdict,reason='Hermes creative review with evidence')
        rows.append(out)
    result=dict(schema=1, reference_ids=[r['source_id'] for r in refs],pilot_id=draft['source_id'], comparable_method=comparable,
                criteria=rows, verdict=('pass' if any(x['required'] for x in rows) and all(x['status']=='pass' for x in rows if x['required']) and comparable else 'not_passed'),
                limitation='No aggregate similarity. This does not certify QC, rights, independence or user approval.')
    put(dest,result); return result


def main():
    ap=argparse.ArgumentParser(description=__doc__); s=ap.add_subparsers(dest='op',required=True)
    p=s.add_parser('ingest'); p.add_argument('source');p.add_argument('out')
    p=s.add_parser('measure'); p.add_argument('manifest');p.add_argument('uid');p.add_argument('dest');p.add_argument('--block-threshold',default=15.,type=float);p.add_argument('--global-threshold',default=24.,type=float)
    p=s.add_parser('review'); p.add_argument('folder');p.add_argument('decision');p.add_argument('dest')
    p=s.add_parser('validate-dna'); p.add_argument('path');p.add_argument('review_paths',nargs='+')
    p=s.add_parser('evaluate'); p.add_argument('--reference',action='append',required=True);p.add_argument('--pilot',required=True);p.add_argument('--rubric',required=True);p.add_argument('--dest',required=True);p.add_argument('--qualitative')
    args=vars(ap.parse_args()); op=args.pop('op')
    try:
        fn={'ingest':ingest,'measure':measure,'review':review,'validate-dna':validate_dna,'evaluate':evaluate}[op]
        print(json.dumps(fn(**args),ensure_ascii=True,indent=2,allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as exc: ap.exit(2,f'{op}: {exc}\n')


if __name__=='__main__': main()
