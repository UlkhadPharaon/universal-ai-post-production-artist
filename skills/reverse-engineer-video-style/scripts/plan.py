"""Emit handoffs; delegate discovery, DAG validation and execution state to the orchestrator."""
import argparse
from pathlib import Path
from style_lab import read, put, need

STAGES={
 'ingest':('Inventory and fingerprint authorized media','reference-manifest.json','Probe streams and sidecars; retain absolute originals.','At least one usable source; reconcile ignored and rejected files.','Ask for actual reference if empty. Do not substitute fixture.'),
 'measure':('Preserve decoded clock and generate independent candidate tracks','measure-index.json','Run selected analysis backend on each separate style candidate.','Index underlying measurement files and hashes for every source.','Repeat only affected inputs with recovered adapter or tool.'),
 'review':('Verify and correct timecoded observations','review-index.json','Use observed vision or human review; preserve uncertainties.','Verified observations and semantic gaps recorded; no unsupported visual assertions.','Resample suspicious spans, verify missing events and record scope.'),
 'study':('Translate evidence into engine-neutral DNA','style-dna.json','Invoke Layers 1 and 2 and arbitrate disciplines.','Valid DNA with sourced rules, devices, style/content separation and frozen rubric.','Revisit Review if key evidence is missing.'),
 'build':('Prepare independently invocable experimental skill','build-receipt.json','Probe production routes, reuse components and register experimentally.','Bundle and production routes verified; read back registry; preserve editable components.','Choose compatible fallback or stop with unsupported device.'),
 'test':('Produce new-topic pilot and compare against frozen rubric','evaluation.json','Choose direction, approve shot stills, render, QC and rerun Ingest/Measure/Review.','Verify actual render, comparison and QC; document independent invocation status.','Recover individual failed branches and reapprove changes as required.'),
 'improve':('Fix reusable mechanics and verify improvement','improvement.json','Diagnose gaps, version reusable changes, test and gauge second-brief transfer.','Record prior/new revision, before/after evidence, rollback and promotion decision.','Retain experimental state or restore prior working version.'),
}


def plan(bundle, dest):
    d=read(bundle); chosen=d['stages']; need(set(chosen)==set(STAGES),'provide exactly seven stage selections from the orchestrator')
    out=[]
    for name,(objective,path,method,acceptance,recovery) in STAGES.items():
        c=chosen[name]; need(c['capabilities'] and c['rationale'].strip(),f'{name}: no capability decision')
        prev=out[-1]['id'] if out else None
        node=dict(id=name,objective=objective,capabilities=c['capabilities'],fallbacks=c.get('fallbacks',[]),depends=[],
                  inputs=[dict(id=prev,format='json')] if prev else [],outputs=[dict(id=name,path=path,format='json',version='1')],
                  method=method,acceptance=[acceptance],recovery=recovery,rationale=c['rationale'])
        if name in ('study','test'):
            node['inputs'] += [dict(id=k,format='json') for k in (('measure',) if name=='study' else ('study','review','measure'))]
        if name=='test': node['approval']='Real user approval of direction and all shot stills before the full render.'
        out.append(node)
    for cid in ('skill:creative-intelligence-layer1','skill:creative-intelligence-layer2'):
        need(cid in chosen['study']['capabilities'],f'Study must invoke {cid}')
    result=dict(schema=1,id=d['id'],nodes=out,runtime_features=d.get('runtime_features',{}))
    put(dest,result); return len(out)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('bundle');p.add_argument('dest')
    try: print(f'{plan(**vars(p.parse_args()))} stage contracts; run orchestrator compose before init')
    except (OSError,ValueError,TypeError,KeyError) as e: p.exit(2,f'{e}\n')
