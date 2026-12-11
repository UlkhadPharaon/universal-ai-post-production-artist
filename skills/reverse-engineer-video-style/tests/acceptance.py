"""Exercise the live core against the inspected two-clip calibration corpus only."""
import argparse
import copy
import json
import shutil
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from style_lab import cmd, ingest, measure, read, put, need, review, evaluate, validate_dna, sha
from import_rea import convert
from factory import packet
from plan import plan


def exercise(root, orch, registry, empty_reference, out):
    root, out = Path(root), Path(out); out.mkdir()
    outputs={}
    def check(n,x):
        need(bool(x),n); outputs[n]='passed'
    def rejects(n,fn):
        try: fn()
        except (ValueError,KeyError,TypeError): check(n,True)
        else: check(n,False)
    def o(*args): return json.loads(cmd(sys.executable,orch,*args).stdout)
    def bad_o(*args): return cmd(sys.executable,orch,*args)
    def w(name,obj): dest=out/name; put(dest,obj); return dest
    rejects('real-reference discovery correctly blocks without media',lambda:ingest(empty_reference,out/'real-discovery'))
    m=read(out/'real-discovery/reference-manifest.json'); check('actual empty reference manifest persisted',not m['references'] and bool(m['skipped']))
    source=root/'fixtures/nested/calibration.mkv'
    (out/'discovery-sources/nested').mkdir(parents=True)
    shutil.copy2(source,out/'discovery-sources/nested/a.mkv'); shutil.copy2(source,out/'discovery-sources/b.mkv')
    (out/'discovery-sources/b.en.srt').write_text('1\n00:00:00,000 --> 00:00:01,000\nTEST\n',encoding='utf8')
    (out/'discovery-sources/corrupt.mp4').write_bytes(b'corrupt sample')
    s=ingest(out/'discovery-sources',out/'discovery-proof'); ds=read(s['manifest'])['references'][0]
    check('recursive content-hash dedup + invalid media + sidecar',s['unique']==1 and s['rejected']==1 and len(ds['sources'])==2 and len(ds['subtitle_sidecars'])==1)
    packages=[]
    for label, tag in [('ref','measure-v2'),('pilot','measure')]:
        base=root/label; folder=base/tag; manifest=base/'reference-manifest.json'; m=read(folder/'measurements.json'); row=read(manifest)['references'][0]
        ci=read(folder/'shot-timeline.json')['boundaries']; ei=read(folder/'visual-events.json')['events']; uid=m['source_id']; off=0 if label=='ref' else 2000
        check(f'{label}: source unchanged, decoded frame clock and duration',sha(row['sources'][0])==row['sha256'] and m['origin_pts']==off and m['duration_s']==2 and m['frame_count']==24)
        check(f'{label}: f6 local event, f12 hard cut, original timestamps',[x['frame'] for x in ei]==[6] and [x['frame'] for x in ci]==[12] and ei[0]['pts_tick']==off+500 and ci[0]['pts_tick']==off+1000)
        check(f'{label}: 24 saved evidence frames after sampling fix',m['image_evidence_count']==24)
        dec=dict(source_id=uid,mode='active_image_review',full_sequence_checked=True,visual_event_inventory_checked=True,rejected_cut_frames=[],uncertainties=['Synthetic static panels only; no semantic audio/production inference.'],observations=[
           dict(id='obs-cut',kind='cut',status='observed',start_frame=12,end_frame=12,note='Between f11 and f12, whole background changes and rectangle is gone.',evidence=['cut-edges-000-001.png']),
           dict(id='obs-insert',kind='visual',status='observed',start_frame=6,end_frame=11,note='White local box appears at f6 while background remains; holds through f11. Upper left in reference, lower right in alternate.',evidence=['event-edges-000-001.png','overview-001.png'])])
        decisions=w(f'{label}-decisions.json',dec); target=out/f'{label}-verified.json'
        rev=review(folder,decisions,target); check(f'{label}: review metric separates shot and event rates',rev['shots_reviewed'] and rev['metrics']['shot_count']==2 and rev['metrics']['visual_events_per_min']==30)
        if label=='ref':
            bad=copy.deepcopy(dec); bad['observations'][0]['evidence']=['../../fixtures/nested/calibration.mkv']; rejects('evidence must remain inside evidence root',lambda:review(folder,w('bad-path.json',bad),out/'rejected.json'))
            bad=copy.deepcopy(dec); bad['mode']='measured_only'; rejects('measured-only mode cannot claim visual review',lambda:review(folder,w('bad-vision.json',bad),out/'rejected.json'))
        packages.append((manifest,folder,target,uid))
    manifest,folder,ref,sid=packages[0]; _,_,pilot,pid=packages[1]
    check('EBU R128 mix and explicitly absent alternate audio',read(folder/'audio-events.json')['status']=='mix_measured' and read(packages[1][1]/'audio-events.json')['status']=='absent' and 'LUFS' in (folder/'audio-ebur128.txt').read_text())
    row=read(manifest)['references'][0]; rea=dict(version=4,source=dict(path='calibration.mkv',size=[320,180],duration=2.,fps=12.),shots=2,cuts=[dict(frame=12,t=1.,span=[1.,1.],kind='cut',by='tool',p=.7)],busy=[[.5,.917]])
    export=w('surrogate-rea-v4.json',rea)
    def bind(n,e): return w(n,dict(source_id=sid,source_sha256=row['sha256'],survey_sha256=sha(e)))
    con=convert(export,manifest,folder,bind('binding.json',export),out/'rea-import.json'); check('REA contract fixture isolates cut and busy with native PTS',con['cuts'][0]['pts_tick']==1000 and len(con['busy'])==1 and con['cuts'][0]['status']=='candidate')
    rea['cuts'][0]['t']=.97; wrong=w('rea-timing-drift.json',rea); check('REA refuses to promote mismatched clock',len(convert(wrong,manifest,folder,bind('binding-drift.json',wrong),out/'rea-drift.json')['skipped'])==1)
    rejects('REA digest binding rejects replaced exports',lambda:convert(wrong,manifest,folder,out/'binding.json',out/'rejected.json'))
    domains='narrative editing pacing visual_events cinematography composition typography color motion transitions sound av_sync'.split()
    ev={'source_id':sid,'observation_id':'obs-insert'}
    rubric=[dict(id='event-rate',dimension='visual_events',required=True,criterion='Event count stays independent of cut count.',rules=['local-signal'],metric='visual_events_per_min',absolute_tolerance=0),dict(id='local-first',dimension='coherence',required=True,criterion='An overlay does not replace the plane before the cut.',rules=['local-signal'])]
    dna=dict(schema=1,id='fixture-local-before-cut',name='Calibration only',description='Test-only schema fixture; never register as a production style.',sources=[sid],family_rationale='Single fabricated diagnostic; not a reference family.',creative_philosophy='Test local vs global perception.',dominant_discipline='Editing',supporting_disciplines=[],aesthetic_spine='A local event retains the frame, a cut replaces it.',style_vs_content=dict(intrinsic=['Local then global'],subject_matter=['None'],source_footage=['Synthetic'],source_narrative=[],brand_assets=[],context_dependent=['Location varies'],transferable=['Local/global order']),domains={k:dict(status='unknown',summary='Out of test scope.',evidence=[]) for k in domains},devices=[],rules=[dict(id='local-signal',intent='Local signal must read as local.',status='situational',confidence='low',trigger='Calibration middle',actions=['Reveal a local region'],constraints=[],avoid_when=[],variation=['Change box corner'],devices=[],evidence=[ev])],acceptable_variation=['Swap corner'],constraints=['Only a test fixture'],anti_patterns=['Reusing its pixel colors as a requirement'],adaptation=['Change corner and palette'],rubric=rubric,limitations=['Do not register.'])
    dna['domains']['visual_events']=dict(status='supported',summary='One localized event, directly observed.',evidence=[ev]); d=w('fixture-dna.json',dna)
    check('Style DNA schema plus cross-file evidence',validate_dna(d,[ref])['id']==dna['id'])
    invalid=copy.deepcopy(dna); invalid['rules'][0]['evidence'][0]['observation_id']='made-up'; rejects('DNA rejects unresolvable evidence',lambda:validate_dna(w('invalid-dna.json',invalid),[ref]))
    route={'routes':[dict(scope='Calibration assembly',devices=[],capabilities=['cli:ffmpeg'],fallbacks=[],rationale='Lossless lavfi diagnostic, not a creative engine commitment.',probe_evidence='The two FFV1 fixtures were rendered and decoded locally.')]}
    receipt=packet(d,w('route.json',route),registry,out/'factory-staging',[ref]); check('factory emits experimental isolated bundle',receipt['status']=='experimental_staged' and (out/'factory-staging/SKILL.md').is_file())
    other=copy.deepcopy(route); other['routes'][0]['capabilities']=['engine:nonexistent']; rejects('factory rejects unavailable engine route',lambda:packet(d,w('route-invalid.json',other),registry,out/'bad-stage',[ref]))
    q=w('qualitative.json',{'local-first':dict(status='pass',layer1='Signal changes attention without a scene change.',layer2='Spatial continuity holds through the box; palette and corner change independently.',evidence=[ev,{'source_id':pid,'observation_id':'obs-insert'}])})
    r=w('rubric.json',rubric); check('same reviewed measures and qualitative evidence compare',evaluate([ref],pilot,r,out/'evaluation.json',q)['verdict']=='pass')
    check('missing required critique blocks evaluation',evaluate([ref],pilot,r,out/'evaluation-missing.json',None)['verdict']=='not_passed')
    drift=read(pilot); drift['thresholds']['block']=99; check('mismatched methods/settings cause no pass',evaluate([ref],w('drift.json',drift),r,out/'evaluation-drift.json',q)['verdict']=='not_passed')
    caps={'ingest':['cli:ffmpeg'],'measure':['cli:ffmpeg','skill:shortform-reference-lab'],'review':['skill:shortform-reference-lab'],
          'study':['skill:creative-intelligence-layer1','skill:creative-intelligence-layer2'],'build':['skill:layer3-production-studio'],
          'test':['skill:delivery-qc','cli:ffmpeg'],'improve':['skill:creative-intelligence-layer1','skill:creative-intelligence-layer2']}
    selections=dict(id='video-style-fixture',stages={s:dict(capabilities=c,rationale='Calibration plan: route source evidence and separate later human gates.') for s,c in caps.items()},runtime_features={'image_review_observed':True})
    selections['stages']['measure']['fallbacks']=['skill:shortform-reference-lab']
    plan(w('selections.json',selections),out/'plan-draft.json'); composed=o('compose',out/'plan-draft.json'); pp=w('plan.json',composed['plan']); work=out/'workflow'
    check('seven actual orchestrator waves',o('validate',pp)['waves']==[[x] for x in caps]); o('init',pp,work)
    check('orchestrator ready starts at ingest',o('ready',work)['ready']==['ingest'])
    for stage, artifact, file in [('ingest','reference-manifest.json',manifest),('measure','measure-index.json',folder/'measurements.json')]:
        o('record',work,stage,w('running.json',dict(status='running',evidence='Calibration run, evidence separately inspected.')))
        shutil.copy2(file,work/artifact); o('record',work,stage,w('passed.json',dict(status='passed',evidence='Fixture evidence reconciled with inspected source and decoded clock.')))
    check('orchestrator read-back after ingest and measure',o('ready',work)['ready']==['review'])
    (work/'measure-index.json').write_text('{}',encoding='utf8'); check('orchestrator detects artifact drift', 'measure' in o('ready',work)['drift'])
    o('retry',work,'measure',w('retry.json',dict(evidence='Calibration drift injected; switch to declared fallback.',capabilities=['skill:shortform-reference-lab'])))
    ready=o('ready',work); check('orchestrator retries affected stages only',ready['ready']==['measure'] and ready['statuses']['ingest']=='passed' and ready['statuses']['test']=='pending')
    check('Test contract explicitly gated',next(n for n in composed['plan']['nodes'] if n['id']=='test')['approval'].startswith('Real user approval'))
    report=dict(scope='Two synthetic diagnostics with reviewed frames, not a learned user style.',checks=outputs,passed_count=len(outputs),untested=['real style family and generalization','upstream REA execution','native video/audio understanding','delegate/independent production','production skill registration and approval','creative pilot and native editable production sources'])
    put(out/'acceptance.json',report); return report


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ('root','orch','registry','empty_reference','out'): ap.add_argument(name)
    print(json.dumps(exercise(**vars(ap.parse_args())),indent=2))
