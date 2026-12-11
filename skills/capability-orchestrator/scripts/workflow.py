"""DAG contracts and durable local checkpoints. One writer per project."""
from datetime import datetime, timezone
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

MISSING=object()


def read(path, default=MISSING):
    try: return json.loads(path.read_text(encoding='utf-8-sig'))
    except FileNotFoundError:
        if default is MISSING: raise
        return default


def save(path, value):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix='.checkpoint-',dir=path.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as f:
            json.dump(value,f,ensure_ascii=False,indent=2); f.write('\n'); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        Path(tmp).unlink(missing_ok=True)


def check(condition, message):
    if not condition: raise ValueError(message)


def digest(path):
    with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()


def schema(kind,value):
    from jsonschema import Draft202012Validator
    doc=read(Path(__file__).resolve().parents[1]/'references'/'contracts.schema.json')
    v=Draft202012Validator({'$ref':'#/$defs/'+kind,'$defs':doc['$defs']})
    errors=sorted(v.iter_errors(value),key=lambda e:str(e.path))
    if errors: raise ValueError(f'{kind} {list(errors[0].path)}: {errors[0].message}')


def files(plan):
    return {a['id']:(n['id'],a) for n in plan['nodes'] for a in n['outputs']}


def compose(plan, reg):
    """Add producer dependencies from declared handoffs; never choose a tool implicitly."""
    nodes=plan['nodes']; outputs=files(plan)
    for n in nodes:
        deps=set(n.get('depends',[]))
        for item in n['inputs']:
            check(item['id'] in outputs,f'{n["id"]}: no producer for {item["id"]}')
            deps.add(outputs[item['id']][0])
        n['depends']=sorted(deps)
    return {'plan':plan,'waves':validate(plan,reg)}


def validate(plan,reg):
    schema('workflow',plan)
    nodes={n['id']:n for n in plan['nodes']}
    check(len(nodes)==len(plan['nodes']),'duplicate node')
    paths=set(); outputs={}
    conflicts={frozenset((a,b)) for a,k,b,c,_ in reg['relationships'] if k=='conflicts_with' and c in {'verified','observed','declared'}}
    for n in nodes.values():
        observed=plan.get('runtime_features',{})
        for feature in n.get('requires_features',[]):
            check(observed.get(feature) is True,f'{n["id"]}: runtime feature not confirmed: {feature}')
        for cid in n['capabilities']+n.get('fallbacks',[]):
            check(reg['entries'].get(cid,{}).get('lifecycle')=='active',f'{n["id"]}: inactive or missing capability {cid}')
        for cid in n['capabilities']:
            check(reg['entries'][cid]['status']!='unavailable',f'{n["id"]}: unavailable capability {cid}')
        combo=set(n['capabilities']); check(not any(x <= combo for x in conflicts),f'{n["id"]}: conflicting capabilities')
        for a,k,b,c,_ in reg['relationships']:
            if k in {'requires','depends_on'} and c in {'verified','observed','declared'} and a in combo:
                check(b in combo,f'{n["id"]}: missing declared capability dependency {b}')
        check(set(n['depends'])<=nodes.keys(),f'{n["id"]}: unknown dependency')
        for a in n['outputs']:
            path=Path(a['path']); key=a['path'].replace('\\','/').casefold()
            check(a['id'] not in outputs and key not in paths,'duplicate artifact id or path')
            check(not path.is_absolute() and not path.drive and '\\' not in a['path'] and ':' not in a['path'] and '..' not in path.parts and path.name not in {'','.','workflow-state.json','.workflow.lock'},'unsafe output location')
            check(path.suffix.lower().lstrip('.')==a['format'],f'{a["id"]}: path extension disagrees with format')
            outputs[a['id']]=(n['id'],a); paths.add(key)
    waves=[]; done=set(); ancestors={}
    while len(done)<len(nodes):
        wave=sorted(k for k,n in nodes.items() if k not in done and set(n['depends'])<=done)
        check(wave,'workflow dependency cycle')
        for k in wave:
            n=nodes[k]; deps=set(n['depends']); ancestors[k]=deps.union(*(ancestors[d] for d in deps))
            for item in n['inputs']:
                producer,out=outputs.get(item['id'],(None,{}))
                check(producer in ancestors[k],f'{k}: no upstream producer for {item["id"]}')
                check(item['format']==out['format'],f'{k}: incompatible artifact {item["id"]} (add an adapter)')
        waves.append(wave); done.update(wave)
    return waves


@contextmanager
def lock(root):
    root.mkdir(parents=True,exist_ok=True)
    p=root/'.workflow.lock'
    fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    try:
        with os.fdopen(fd,'w') as f: f.write(str(os.getpid()))
        yield
    finally: p.unlink(missing_ok=True)


def project(root,plan,reg):
    waves=validate(plan,reg); root=root.resolve()
    with lock(root):
        target=root/'workflow-state.json'; check(not target.exists(),'project already initialized')
        state={'schema':1,'plan':plan,'statuses':{n['id']:'pending' for n in plan['nodes']},'artifacts':{},'events':[]}
        save(target,state)
    return {'project':str(root),'waves':waves}


def mismatch(root,state):
    bad=set()
    for aid,r in state['artifacts'].items():
        p=(root/r['path']).resolve()
        if not p.is_relative_to(root) or not p.is_file() or r['sha256']!=digest(p): bad.add(r['producer'])
    result=bad.copy()
    while more:=({n['id'] for n in state['plan']['nodes'] if result.intersection(n['depends'])}-result): result|=more
    return result


def transition(root,cmd,reg,node=None,payload=None):
    root=root.resolve(); target=root/'workflow-state.json'
    with lock(root):
        s=read(target); plan=s['plan']; ns={n['id']:n for n in plan['nodes']}; st=s['statuses']; bad=mismatch(root,s)
        def available(k):
            return st[k]=='pending' and all(st[d]=='passed' and d not in bad for d in ns[k]['depends']) and not bad.intersection(inputs(k))
        def inputs(k): return {files(plan)[a['id']][0] for a in ns[k]['inputs']}
        if cmd=='ready':
            running={x for k,n in ns.items() if st[k]=='running' for x in n.get('exclusive',[])}
            return {'ready':[k for k in ns if available(k) and not (set(ns[k].get('exclusive',[])) & running)],'statuses':st,'drift':sorted(bad),'artifacts':s['artifacts']}
        n=ns[node]; check(isinstance(payload,dict) and isinstance(payload.get('evidence'),str) and payload['evidence'].strip(),'checkpoint needs evidence text')
        stamp=datetime.now(timezone.utc).isoformat()
        event={'at':stamp,'node':node,'evidence':payload['evidence'],'action':cmd}
        if cmd=='retry':
            check(st[node] in {'failed','running'} or node in bad,'only failed, interrupted, or drifted nodes may be retried')
            next_ids=payload.get('capabilities',n['capabilities']); check(isinstance(next_ids,list) and bool(next_ids),'empty retry selection')
            check(set(next_ids)<=set(n['capabilities']+n.get('fallbacks',[])),'fallback not declared in plan')
            n['capabilities']=next_ids; validate(plan,reg)
            affected={node}
            while more:=(set(k for k,x in ns.items() if affected.intersection(x['depends']))-affected): affected|=more
            check(not any(st[k]=='running' for k in affected if k!=node),'descendant still running')
            for k in affected: st[k]='pending'
            s['artifacts']={a:r for a,r in s['artifacts'].items() if r['producer'] not in affected}
            event.update(reset=sorted(affected),capabilities=next_ids)
        elif cmd=='record':
            status=payload.get('status')
            if status=='running':
                validate(plan,reg); check(available(node),'upstream not ready, artifact drift, or stage already started')
                wanted=set(n.get('exclusive',[]))
                check(not any(wanted.intersection(x.get('exclusive',[])) for k,x in ns.items() if st[k]=='running'),'exclusive resource busy')
                if n.get('approval'): check(isinstance(payload.get('approval_ref'),str) and bool(payload['approval_ref'].strip()),'approval evidence required')
                event.update(approval_ref=payload.get('approval_ref'),capabilities=n['capabilities'])
            else:
                check(status in {'passed','failed'} and st[node]=='running','must start the stage before marking passed or failed')
                if status=='passed':
                    check(not bad.intersection(set(n['depends'])|inputs(node)),'upstream artifacts changed during execution')
                    for a in n['outputs']:
                        p=(root/a['path']).resolve()
                        check(p.is_relative_to(root) and p.is_file() and p.stat().st_size>0,f'{a["id"]}: missing, empty, or escapes project')
                        s['artifacts'][a['id']]={**a,'producer':node,'consumers':[k for k,x in ns.items() if any(i['id']==a['id'] for i in x['inputs'])],
                                                 'sha256':digest(p),'size':p.stat().st_size,'verified_at':stamp,'evidence':payload['evidence']}
            st[node]=status; event['status']=status
        else: raise ValueError('unknown checkpoint command')
        s['events'].append(event); save(target,s)
        return event
