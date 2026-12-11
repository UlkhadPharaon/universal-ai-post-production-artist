"""Local metadata and project coordination; this CLI never executes a workflow."""
import argparse
import ast
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unicodedata

from workflow import compose, validate, project, transition, read, save, check

HERE = Path(__file__).resolve().parents[1]
PROFILE = Path(os.environ.get('HERMES_HOME', HERE.parent.parent)).resolve()
DEFAULT = PROFILE / 'workspace' / 'capability-orchestrator'
RULES = HERE / 'references' / 'sources.json'
SKIP = {'.git', 'node_modules', '.venv', '__pycache__', 'backups', 'vendor', 'venv'}
SUPPORT = {'scripts', 'references', 'assets', 'templates', 'examples', 'tests', 'docs'}
STOP = set('a an the to and or of in with for on my i into from without un une les des de du et pour avec en dans sur'.split())
EDGE_TYPES = {'requires', 'depends_on', 'produces', 'consumes', 'complements', 'extends', 'can_substitute', 'can_evaluate', 'conflicts_with', 'delegates_to', 'routes_to', 'implemented_by', 'related', 'bundles', 'member_of'}


def now():
    return datetime.now(timezone.utc).isoformat()


def tokens(value):
    value = unicodedata.normalize('NFKD', value.casefold()).encode('ascii', 'ignore').decode()
    return [re.sub(r'(?<=.{4})s$', '', t) for t in re.findall('[a-z0-9]+', value) if t not in STOP]


def homepath(value):
    return Path(os.path.expandvars(value.replace('{home}', str(Path.home())).replace('{profile}', str(PROFILE))))


def walk(root, depth=8):
    for base, dirs, files in os.walk(root, followlinks=False):
        base = Path(base)
        dirs[:] = sorted(d for d in dirs if d.casefold() not in SKIP and not (base/d).is_symlink()
                         and not getattr(base/d, 'is_junction', lambda: False)()) if len(base.relative_to(root).parts) < depth else []
        for name in sorted(files):
            p = base / name
            if not p.is_symlink():
                yield p


def metadata(p):
    from ruamel.yaml import YAML
    text = p.read_text(encoding='utf-8-sig')
    parts = re.split(r'^---\s*$', text, maxsplit=2, flags=re.M)
    try:
        fm = YAML(typ='safe').load(parts[1]) if len(parts) == 3 else {}
    except Exception:
        # Match the runtime's tolerant parser for legacy metadata.
        from agent.skill_utils import parse_frontmatter
        fm, _ = parse_frontmatter(text)
    fm = fm if isinstance(fm, dict) else {}
    h = fm.get('metadata') or {}
    h = (h.get('hermes') or {}) if isinstance(h, dict) else {}
    def strings(x):
        return [i for i in x if isinstance(i, str)] if isinstance(x, (list, tuple)) else []
    desc = ' '.join(str(fm.get('description') or '').split())[:600]
    return dict(name=str(fm.get('name') or p.parent.name), description=desc, version=str(fm.get('version') or ''),
                tags=strings(h.get('tags')), related=strings(h.get('related_skills')), declared_requires=strings(fm.get('dependencies')),
                headings=re.findall(r'^#{1,3}\s+(.+)$', parts[-1], re.M)[:14],
                triggers=strings(fm.get('when_to_use'))[:8], platforms=strings(fm.get('platforms')), revision=hashlib.sha256(text.encode()).hexdigest())


def candidates(base, manual=False):
    if manual:
        return []
    from tools import skills_tool as s
    from agent import skill_utils as u
    rows = []
    # Reuse Hermes's resolved catalog (including platform/disabled gates), but only
    # re-run it when the cheap filesystem/config signature changes.
    for row in s._skill_catalog():
        if row['load_name']:
            rows.append({**row, 'path': str(row['path']), 'root': str(row['root'])})
    return rows


def refresh(store, fixture=None):
    cfg = read(RULES)
    old = read(store/'registry.json', {})
    old_cache = old.get('cache', {})
    cache, warnings, entries, edges = {}, [], {}, []
    stats = Counter()
    def parse(p, parser, namespace):
        st = p.stat()
        sig = [st.st_size, st.st_mtime_ns, st.st_ctime_ns, st.st_ino]
        key = namespace + ':' + str(p)
        row = old_cache.get(key)
        if row and row['signature'] == sig:
            stats['reused'] += 1
        else:
            try:
                value = parser(p)
            except Exception as e:
                warnings.append(f'{p}: {type(e).__name__}')
                return None
            row = {'signature': sig, 'value': value}
            stats['parsed'] += 1
        cache[key] = row
        return row['value']
    def domains(text):
        query = set(tokens(text))
        hits = [(len(query & set(tokens(v))), k) for k,v in cfg['taxonomy'].items()]
        return [k for n,k in sorted(hits, reverse=True) if n][:4] or ['general']
    def add(id, kind, name, description='', **vals):
        r = dict(id=id, kind=kind, name=name, description=description, status='documented', lifecycle='active',
                 aliases=[], tags=[], inputs=[], outputs=[], dependencies=[], cost='unknown', license='unknown', **{})
        r.update(vals)
        r['domains'] = vals.get('domains', domains(' '.join([name,description,r.get('category') or '',*r['tags']])) )
        entries[id] = r
    root = fixture or PROFILE/'skills'
    roots = [root]
    if not fixture:
        from tools import skills_tool as s
        roots = list(dict.fromkeys([root, *[p for _,p in s.skill_search_dirs()[0]]]))
    files = sorted(set(p for r in roots for p in walk(r) if p.name == 'SKILL.md'))
    pathstats = [(str(p),p.stat().st_size,p.stat().st_mtime_ns,p.stat().st_ctime_ns) for p in files]
    conf = PROFILE/'config.yaml'
    if not fixture and conf.is_file():
        pathstats.append((str(conf),conf.stat().st_mtime_ns))
    cat_sig = hashlib.sha256(json.dumps(pathstats).encode()).hexdigest()
    # Environment gates can change without a file edit. Do not persist environment values.
    env_sig = hashlib.sha256(json.dumps(sorted(os.environ.items())).encode()).hexdigest()
    cat_sig = hashlib.sha256((cat_sig+env_sig+str(sys.platform)).encode()).hexdigest()
    if fixture:
        catalog = [dict(path=str(p),root=str(root),load_name=p.parent.name,category=p.parent.parent.name,status='unique')
                   for p in files if not any(x in SUPPORT or x.startswith('.') for x in p.relative_to(root).parts[:-2]) and not any(x.startswith('.') for x in p.relative_to(root).parts)]
    else:
        catalog = old.get('catalog', []) if old.get('catalog_sig') == cat_sig else candidates(root)
    found = {Path(r['path']).resolve():r for r in catalog}
    files = sorted(set(files) | set(found))
    for p in files:
        m = parse(p, metadata, 'skill')
        if not m:
            continue
        owner_root = next((r for r in roots if p.is_relative_to(r)), p.parent.parent)
        rel = p.relative_to(owner_root)
        view = found.get(p.resolve())
        state = ('archived' if any(t.casefold() in {'.archive','archive','archived'} for t in rel.parts[:-1]) else
                 'nested' if any(t in SUPPORT for t in rel.parts[:-2]) else
                 'active' if view else
                 'nested' if any((a/'SKILL.md').is_file() for a in p.parent.parents if a != owner_root and a.is_relative_to(owner_root)) else 'not_loadable')
        cid = 'skill:'+view['load_name'] if view and state == 'active' else 'copy:'+p.as_posix()
        data = dict(m)
        name, desc = data.pop('name'), data.pop('description')
        add(cid,'skill', name, desc, **data, source=str(p), lifecycle=state, category=(view or {}).get('category'),
            aliases=[rel.parent.as_posix(),p.parent.name], invoke={'tool':'skill_view','name':view['load_name']} if view and state=='active' else None,
            resolution=(view or {}).get('status'), status='implemented' if state=='active' else 'documented', baseline=str((view or {}).get('description',desc)))
        if state != 'active' or fixture:
            continue
        for support in SUPPORT - {'docs','tests','references'}:
            for sub in walk(p.parent/support,depth=2):
                if sub.suffix.casefold() not in {'.py','.js','.mjs','.ts','.html','.css','.json','.tmpl','.svg','.png','.wav','.md','.glsl','.blend'}:
                    continue
                kind = {'scripts':'script','templates':'template','assets':'component','examples':'component'}[support]
                sid = f'{kind}:{view["load_name"]}/{sub.relative_to(p.parent).as_posix()}'
                add(sid,kind,sub.stem,f'{kind} bundled with {name}',source=str(sub),owner=cid,status='implemented',
                    revision=f'{sub.stat().st_size}:{sub.stat().st_mtime_ns}')
                edges.append([cid,'bundles',sid,'observed',str(sub)])
    if not fixture:
        # Schema literals are read as data from the installed runtime; no import of the dispatch stack or MCP startup.
        from tools import skills_tool as s
        tools = Path(s.__file__).parent
        def literals(p):
            tree = ast.parse(p.read_text(encoding='utf-8-sig'))
            out = []
            for n in ast.walk(tree):
                if not isinstance(n, ast.Dict):
                    continue
                fields = {k.value:v for k,v in zip(n.keys,n.values) if isinstance(k,ast.Constant) and isinstance(k.value,str)}
                if not {'name','description','parameters'} <= fields.keys():
                    continue
                name = fields['name']; desc = fields['description']
                if isinstance(name,ast.Constant) and isinstance(name.value,str):
                    try: desc = ast.literal_eval(desc)
                    except (ValueError,TypeError): desc = ''
                    out.append([name.value,str(desc)[:480],n.lineno])
            return out
        for p in sorted(tools.glob('*.py')):
            for name,desc,line in parse(p,literals,'tool') or []:
                if re.fullmatch('[a-z][a-z0-9_]+', name) and not name.startswith('mcp__'):
                    add('tool:'+name,'native_tool',name,desc,source=f'{p}:{line}',invoke={'tool':name},status='implemented')
        def servers(p):
            from ruamel.yaml import YAML
            g = YAML(typ='safe').load(p.read_text(encoding='utf-8-sig')) or {}
            return {str(k): bool(v.get('lazy',False)) for k,v in (g.get('mcp_servers') or {}).items() if isinstance(v,dict)}
        for n,lazy in (parse(conf,servers,'mcp') or {}).items() if conf.is_file() else []:
            add('mcp:'+n,'mcp_server',n,'Configured MCP server',status='conditional',source=str(conf),lazy=lazy,invoke={'discover':'hermes_tool_search'})
        # Read Hermes' cached public schemas without starting lazy servers. Cache
        # metadata is historical; invocation always resolves against the session.
        mcp_cache = PROFILE/'cache'/'mcp_schema_cache.json'
        def cached_tools(p):
            return {n: {'written_at':v.get('written_at'), 'tools':[
                [t['name'],str(t.get('description') or '')[:480]]
                for t in v.get('tools',[]) if isinstance(t,dict) and isinstance(t.get('name'),str)]}
                for n,v in read(p).items() if isinstance(v,dict)}
        for n,section in (parse(mcp_cache,cached_tools,'mcp-tools') or {}).items() if mcp_cache.is_file() else []:
            parent='mcp:'+n
            if parent not in entries:
                continue
            for name,desc in section['tools']:
                cid=f'mcp_tool:{n}:{name}'
                add(cid,'mcp_tool',name,desc,status='conditional',source=str(mcp_cache),
                    observed_at=section['written_at'],invoke={'discover':f'{n} {name}'})
                edges.append([cid,'member_of',parent,'observed',str(mcp_cache)])
        # Allow metadata exports from the live catalog, without storing tokens or provider settings.
        for row in read(store/'tool-observations.json', []):
            name, desc = row['name'], row.get('description','')
            if not re.fullmatch('[a-z][a-z0-9_]+',name):
                continue
            parts = name.split('__',2)
            mcp = len(parts)==3 and parts[0]=='mcp'
            add(('mcp_tool:' if mcp else 'tool:')+name, 'mcp_tool' if mcp else 'native_tool',name,desc[:480],
                source='session catalog observation', status='conditional',invoke={'describe':name},observed_at=row.get('observed_at'))
            if mcp:
                parent='mcp:'+parts[1]
                if parent not in entries:
                    add(parent,'mcp_server',parts[1],'Reported MCP tool family',status='conditional',source='session catalog observation')
                edges.append(['mcp_tool:'+name,'member_of',parent,'observed','session catalog observation'])
        for v in cfg['resources']:
            r=dict(v); cid=r.pop('id'); kind=r.pop('kind'); name=r.pop('name'); desc=r.pop('description',''); loc=r.pop('path','')
            p = homepath(loc) if loc else (Path(shutil.which(r['command'])) if r.get('command') and shutil.which(r['command']) else None)
            exists = p is not None and p.exists()
            add(cid,kind,name,desc,source=str(p) if p else None,status='installed' if exists else 'unknown',**r)
            if exists and p.is_dir() and r.get('index'):
                for sub in walk(p,depth=r.get('depth',2)):
                    ext=sub.suffix.lower().lstrip('.')
                    if ext not in r['index']:
                        continue
                    aid='resource:'+cid.split(':',1)[1]+'/'+sub.relative_to(p).as_posix()
                    st=sub.stat()
                    add(aid,'resource',sub.stem,desc,source=str(sub),outputs=[ext],revision=f'{st.st_size}:{st.st_mtime_ns}',owner=cid)
                    edges.append([cid,'bundles',aid,'observed',str(sub)])
        for cid, attrs in cfg['annotations'].items():
            if cid in entries:
                entries[cid].update(attrs)
        edges.extend(e for e in cfg['edges'] if e[0] in entries and e[2] in entries)
    for cid,r in list(entries.items()):
        if r['lifecycle'] != 'active': continue
        for name in r.get('related',[]):
            target='skill:'+name
            if target in entries and target != cid:
                edges.append([cid,'related',target,'declared',r['source']])
        for name in r.get('declared_requires',[]):
            target='skill:'+name
            if target in entries and target != cid:
                edges.append([cid,'requires',target,'declared',r['source']])
    edges = sorted(set(tuple(e) for e in edges))
    check(all(e[1] in EDGE_TYPES and e[0] in entries and e[2] in entries for e in edges),'invalid edge')
    from graphlib import TopologicalSorter
    deps={}
    for a,k,b,confidence,_ in edges:
        if k in {'requires','depends_on'} and confidence in {'declared','observed','verified'}:
            deps.setdefault(a,set()).add(b)
    list(TopologicalSorter(deps).static_order())
    prev=old.get('entries',{}); added=sorted(entries.keys()-prev.keys()); removed=sorted(prev.keys()-entries.keys()); changed=sorted(k for k in prev.keys() & entries.keys() if prev[k]!=entries[k])
    out=dict(schema=1,refreshed_at=now(),entries=entries,relationships=edges,taxonomy=cfg['taxonomy'],cache=cache,catalog=catalog,catalog_sig=cat_sig,
             delta=dict(added=added,removed=removed,changed=changed),warnings=warnings)
    save(store/'registry.json',out)
    return {'entries':len(entries),'kinds':dict(Counter(x['kind'] for x in entries.values())),'lifecycle':dict(Counter(x['lifecycle'] for x in entries.values())),
            'relationships':len(edges),'delta':{k:len(v) for k,v in out['delta'].items()},'cache':dict(stats),'warnings':warnings}


def search(reg, query, limit=6, domain=None, inp=None, out=None, related=None, baseline=False, kinds=None, local=False):
    if baseline and not kinds: kinds=['skill']
    population=[r for r in reg['entries'].values() if r['lifecycle']=='active' and (not kinds or r['kind'] in kinds)]
    qs=set(tokens(query)); docs=[]; df=Counter()
    glossary=read(RULES)['synonyms'] if not baseline else {}
    extra=set().union(*(set(tokens(v)) for phrase,v in glossary.items() if ' '+phrase+' ' in ' '+query.casefold()+' '))
    linked={e[2] if e[0]==related else e[0] for e in reg['relationships'] if related in (e[0],e[2])}
    for r in population:
        main=r['name']+' '+ (r.get('baseline',r['description']) if baseline else r['description'])
        primary=set(tokens(main)); depth=set() if baseline else set(tokens(' '.join(r['tags']+r['aliases']+r.get('headings',[])+r.get('triggers',[])+r['inputs']+r['outputs'])))
        df.update(primary|depth); docs.append((r,primary,depth))
    scores=[]
    for r,p,d in docs:
        if domain and domain not in r['domains'] or inp and inp not in r['inputs'] or out and out not in r['outputs'] or local and r.get('requires_network') is True:
            continue
        idf=lambda t: 1+math.log((len(docs)+1)/(df[t]+1))
        score=sum(idf(t)*(2 if t in p else .55) for t in qs&(p|d))
        score+=.65*sum(idf(t)*(1 if t in p else .5) for t in (extra-qs)&(p|d))
        if query.casefold() in {r['id'].casefold(),r['name'].casefold(),*(x.casefold() for x in r['aliases'])}: score+=30
        if r['id'] in linked: score+=5
        if score:
            scores.append((score,r))
    scores.sort(key=lambda t:(-t[0],t[1]['id']))
    return [dict(id=r['id'],score=round(s,2),description=r['description'][:200],status=r['status'],source=r.get('source'),invoke=r.get('invoke')) for s,r in scores[:limit]]


def probe(store, reg, ids):
    rules={r['id']:r for r in read(RULES)['resources']}
    result={}
    for cid in ids:
        r=reg['entries'][cid]; rule=rules.get(cid,{})
        row=dict(at=now(),status='unknown',scope='no live test',revision=r.get('revision'))
        if rule.get('probe') and r.get('source') and Path(r['source']).suffix.lower() not in {'.cmd','.bat','.ps1'}:
            try:
                run=subprocess.run([r['source'],*rule['probe']],capture_output=True,text=True,errors='replace',timeout=8,shell=False)
                row.update(status='verified' if run.returncode==0 else 'unavailable',scope='version only',code=run.returncode,output=(run.stdout or run.stderr).splitlines()[:2])
            except (OSError,subprocess.TimeoutExpired) as exc: row.update(status='unavailable',error=type(exc).__name__)
        elif r.get('source') and Path(r['source']).exists(): row.update(status='installed',scope='path exists only')
        result[cid]=row
    save(store/'runtime.json',dict(read(store/'runtime.json',{}),**result))
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--store',type=Path,default=DEFAULT)
    sp=p.add_subparsers(dest='cmd',required=True)
    f=sp.add_parser('refresh'); f.add_argument('--fixture-skills',type=Path)
    f=sp.add_parser('search'); f.add_argument('query'); f.add_argument('--limit',type=int,default=6); f.add_argument('--domain'); f.add_argument('--input'); f.add_argument('--output'); f.add_argument('--related'); f.add_argument('--baseline',action='store_true'); f.add_argument('--kind',action='append'); f.add_argument('--local',action='store_true')
    f=sp.add_parser('probe'); f.add_argument('ids',nargs='*'); f.add_argument('--disk',type=Path,default=PROFILE)
    for name in ('compose','validate'):
        f=sp.add_parser(name); f.add_argument('plan',type=Path)
    f=sp.add_parser('init'); f.add_argument('plan',type=Path); f.add_argument('project',type=Path)
    for cmd in ['ready','record','retry']:
        f=sp.add_parser(cmd); f.add_argument('project',type=Path)
        if cmd!='ready': f.add_argument('node'); f.add_argument('payload',type=Path)
    f=sp.add_parser('learn'); f.add_argument('file',type=Path)
    f=sp.add_parser('recall'); f.add_argument('query'); f.add_argument('--limit',type=int,default=5)
    a=p.parse_args(); store=a.store.resolve(); cmd=a.cmd
    if cmd=='refresh':
        check(not a.fixture_skills or store!=DEFAULT.resolve(),'fixture refresh requires an isolated --store'); return refresh(store,a.fixture_skills)
    if cmd=='learn':
        item=read(a.file); check(item.get('kind') in {'fact','preference','hypothesis','pattern'} and all(isinstance(item.get(k),str) and item[k].strip() for k in ['id','summary','evidence']), 'invalid learning record')
        check(bool(re.fullmatch('[a-z0-9][a-z0-9_-]{0,100}',item['id'])),'invalid learning id'); item['recorded_at']=now()
        dest=store/'learning'/(item['id']+'.json'); check(not dest.exists(),'use a new lesson id'); save(dest,item); return {'lesson':str(dest)}
    if cmd=='recall':
        qs=set(tokens(a.query)); hits=[]
        for file in (store/'learning').glob('*.json'):
            r=read(file); score=len(qs & set(tokens(' '.join([r['summary'],*r.get('tags',[])]))))
            if score: hits.append((score,r))
        return [r for _,r in sorted(hits,key=lambda t:(-t[0],t[1]['id']))[:a.limit]]
    reg=read(store/'registry.json')
    if cmd=='search': return search(reg,a.query,a.limit,a.domain,a.input,a.output,a.related,a.baseline,a.kind,a.local)
    if cmd=='probe':
        import platform
        return {'host':platform.platform(),'cpu_count':os.cpu_count(),'disk_free_bytes':shutil.disk_usage(a.disk).free,
                'python':sys.version.split()[0],'tools':probe(store,reg,a.ids),'model':'session observation required'}
    if cmd=='compose': return compose(read(a.plan),reg)
    if cmd=='validate': return {'waves':validate(read(a.plan),reg)}
    if cmd=='init': return project(a.project,read(a.plan),reg)
    return transition(a.project,cmd,reg,getattr(a,'node',None),read(a.payload) if hasattr(a,'payload') else None)


if __name__=='__main__':
    try: print(json.dumps(main(),ensure_ascii=True,indent=2))
    except (ValueError,KeyError,OSError,TypeError) as exc:
        print(json.dumps({'error':str(exc)},ensure_ascii=True),file=sys.stderr); sys.exit(2)
