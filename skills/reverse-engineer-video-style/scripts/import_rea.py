"""Read REA-Video survey v4 JSON as candidates; never invoke upstream code."""
import argparse
import csv
import math
from pathlib import Path
from style_lab import read, put, need, sha


def convert(timeline, manifest, measurements, binding, dest):
    timeline, measurements = Path(timeline), Path(measurements)
    doc=read(timeline); m=read(measurements/'measurements.json'); auth=read(binding)
    entry=next((x for x in read(manifest)['references'] if x['id']==m['source_id']),None)
    need(entry is not None and auth['source_id']==entry['id'] and auth['source_sha256']==entry['sha256'] and auth['survey_sha256']==sha(timeline), 'missing source/export digest binding')
    need(doc['version']==4,'unsupported REA survey version; keep local baseline')
    src=doc['source']; v=next(s for s in entry['metadata']['streams'] if s['index']==entry['video_index'])
    need(src['path'] in {Path(x).name for x in entry['sources']} and src['size']==[v['width'],v['height']], 'REA source name/dimensions mismatch')
    with (measurements/'frame-metrics.csv').open(newline='',encoding='utf8') as f: clock=list(csv.DictReader(f))
    def number(x): return type(x) in (int,float) and math.isfinite(x)
    def span(x): return isinstance(x,list) and len(x)==2 and all(number(y) for y in x) and 0<=x[0]<=x[1]<=m['duration_s']+.001
    need(number(src['duration']) and abs(src['duration']-m['duration_s'])<=.08,'REA duration does not match local frame clock')
    need(doc['shots']==len(doc['cuts'])+1,'REA shot tally inconsistent')
    cuts=[]; skipped=[]; busy=[]; prior=0
    for i,c in enumerate(doc['cuts']):
        fr=c['frame']; t=c['t']; kind=c['kind']; by=c['by']; p=c.get('p')
        need(type(fr) is int and prior<fr<len(clock) and number(t) and span(c['span']) and type(kind) is str and type(by) is str and (p is None or number(p) and 0<=p<=1), 'invalid REA boundary')
        prior=fr; native=float(clock[fr]['elapsed_s'])
        if abs(t-native)>.002:
            skipped.append({'index':i,'frame':fr,'delta_s':t-native,'reason':'indices do not align to local decoded PTS'}); continue
        cuts.append(dict(frame=fr,elapsed_s=native,pts_tick=int(clock[fr]['pts_tick']),kind=kind,upstream_span_s=c['span'],upstream_by=by, upstream_probability=p,status='candidate',evidence={'json_pointer':f'/cuts/{i}','clock_row':fr}))
    for i,s in enumerate(doc.get('busy',[])):
        need(span(s),'invalid REA busy span'); busy.append(dict(span_s=s,status='candidate',evidence={'json_pointer':f'/busy/{i}'}))
    result=dict(schema=1, upstream='JuneYaooo/rea-video', adapter='survey-v4', source_id=m['source_id'], survey_sha256=sha(timeline), survey_path=str(timeline.resolve()), cuts=cuts, busy=busy, skipped=skipped, limitation='External observations are never promoted automatically; inspect the local evidence before Review.')
    put(dest,result); return result


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ('timeline','manifest','measurements','binding','dest'): ap.add_argument(name)
    try:
        v=convert(**vars(ap.parse_args())); print(f"{len(v['cuts'])} cut candidates, {len(v['busy'])} visual intervals, {len(v['skipped'])} time mismatches")
    except (OSError,ValueError,KeyError,TypeError) as e: ap.exit(2,f'{e}\n')
