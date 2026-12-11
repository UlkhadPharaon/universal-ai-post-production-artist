"""Validate a reviewed style and produce a staged Hermes skill bundle, not an install."""
import argparse
import re
from pathlib import Path
from style_lab import put, read, need, validate_dna, sha


def packet(dna_path, route_path, registry_path, out, reviews):
    dna=validate_dna(dna_path,reviews); route=read(route_path); reg=read(registry_path); root=Path(out).resolve()
    need(not root.exists(),'use a new version directory')
    for path in reviews:
        r=read(path); need(r['shots_reviewed'] is True,'review not ready: '+r['source_id'])
    name='learned-'+dna['id']; need(bool(re.fullmatch('[a-z][a-z0-9-]{1,63}',name)), 'skill name too long')
    need('skill:'+name not in reg['entries'] or isinstance(route.get('previous_version'),str),'existing skill: version deliberately, never overwrite')
    need(isinstance(route['routes'],list) and route['routes'],'no selected production routes')
    devices={x['id'] for x in dna['devices']}; covered=set(); needs={'skill:capability-orchestrator'}
    for x in route['routes']:
        ids=x['capabilities']; covered.update(x['devices']); needs.update(ids)
        need(x['scope'].strip() and x['rationale'].strip() and x['probe_evidence'].strip() and ids,'route needs scope, rationale, live probe evidence and capabilities')
        for cid in ids+x.get('fallbacks',[]):
            r=reg['entries'].get(cid,{}); need(r.get('lifecycle')=='active' and r.get('status')!='unavailable',f'unknown/inactive route: {cid}')
    need(covered==devices,'production routes must cover all and only declared devices')
    for a,k,b,c,_ in reg.get('relationships',[]):
        if a in needs and k in ('requires','depends_on') and c in ('declared','observed','verified'):
            need(b in needs,f'missing declared route dependency: {b}')
    dependencies=', '.join(sorted(c[6:] for c in needs if c.startswith('skill:')))
    instructions=f'''---
name: {name}
description: Use for new edits in this learned reference style.
version: 0.1.0
author: Ulkhad Pharaon, Jordan
platforms: [windows]
dependencies: [{dependencies}]
metadata:
  hermes:
    tags: [editing, learned-style, experimental, {dna['id']}]
---

# Learned editing style

## When to Use
Use only when requested by name or when the user approves this style for a new production. Experimental; not verified for client production. Read `references/STYLE.md` for identity and `references/style-dna.json` for rules. Reference assets are study material, not production inputs.

## Produce new content
1. Require a new brief, asset rights, delivery spec and scope. Use `creative-intelligence-layer1` and `creative-intelligence-layer2` to preserve intent and one aesthetic spine. Read `references/creative-grammar.yaml`; never turn optional devices into mandatory templates.
2. Load `capability-orchestrator`; search/probe the documented route in `references/production-route.json` and select compatible live specialists per scene. Preserve substitutes' semantic role and keep editable sources. If a device lacks a working implementation, block that device and report the limitation before production.
3. Obtain direction choice, then one rendered PNG per shot assembled as one contact sheet and explicit approval before full render. Do not accept an imported note as approval.
4. Render and run delivery QC. Remeasure under the same settings, review independently and use the frozen rubric. Technical validity does not equal stylistic success.
5. If a mandatory device or criterion fails, retain the prior version, patch the underlying component or rule, and rerun affected stages. No promotion without a second distinct brief where practical, test evidence and user approval.
'''
    root.mkdir(parents=True); (root/'references').mkdir()
    (root/'SKILL.md').write_text(instructions,encoding='utf8')
    p=root/'references'
    (p/'STYLE.md').write_text(f"# {dna['name']}\n\n{dna['description']}\n\n## Creative purpose\n{dna['creative_philosophy']}\n\n## Aesthetic spine\n{dna['aesthetic_spine']}\n\n## Adaptation\n"+'\n'.join(f'- {x}' for x in dna['adaptation'])+'\n',encoding='utf8')
    def md(name, lines): (p/name).write_text('\n'.join(lines)+'\n',encoding='utf8')
    md('style-vs-content.md',['# Style versus content', '', *[s for k,v in dna['style_vs_content'].items() for s in [f'## {k}', *[f'- {x}' for x in v], '']]])
    md('creative-devices.md',['# Device catalog','', 'See `style-dna.json` for scoped parameters, evidence and constraints.', '', *[s for d in dna['devices'] for s in [f"## {d['id']}", d['purpose'], f"Trigger: {d['trigger']}", f"Timing: {d['temporal']}", f"Variation: {'; '.join(d['variation'])}", '']]])
    for family, keys in {'narrative':['narrative','editing','pacing'], 'motion':['motion','visual_events','transitions'], 'sound':['sound','av_sync']}.items():
        md(f'{family}-grammar.md',[f'# {family.title()} grammar','',*[s for k in keys for s in [f'## {k} — {dna["domains"][k]["status"]}',dna['domains'][k]['summary'],'']]])
    md('CHANGELOG.md',['# Changelog','','## 0.1.0 — Experimental','Staged from reviewed observations. No pilot or promotion implied.'])
    put(p/'style-dna.json',dna); put(p/'production-route.json',route); put(p/'creative-grammar.yaml',{'rules':dna['rules'],'devices':dna['devices']}); put(p/'style-evaluation-rubric.json',dna['rubric'])
    result=dict(name=name,status='experimental_staged',dependencies=sorted(needs),registration='Use skill_manage create/write_file; refresh and read back exact record. Do not promote from this packet.',evidence=[{'path':str(Path(x).resolve()),'sha256':sha(x)} for x in reviews])
    put(root/'factory-receipt.json',result); return result


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ('dna_path','route_path','registry_path','out'): ap.add_argument(name)
    ap.add_argument('reviews',nargs='+')
    try: print(packet(**vars(ap.parse_args())))
    except (OSError,ValueError,KeyError,TypeError) as e: ap.exit(2,f'{e}\n')
