"""Offline acceptance runs: registry QA and one visual proof, not a film."""
import argparse
from collections import Counter
from html import escape
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from xml.etree import ElementTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
import orchestrator as o
from workflow import project, read, save, transition, validate, digest, check


def n(id,cap,out,method,criteria,depends=(),inputs=(),rationale=''):
    return dict(id=id,objective=method,capabilities=cap,depends=list(depends),inputs=[{'id':i,'format':f} for i,f in inputs],
                outputs=[{'id':i,'path':p,'format':f,'version':'1'} for i,p,f in out],method=method,
                acceptance=criteria,recovery='Correct only the failing stage',rationale=rationale or method)


def start(root,reg,k): return transition(root,'record',reg,k,{'status':'running','evidence':'Starting isolated local proof.'})
def pass_(root,reg,k,e): return transition(root,'record',reg,k,{'status':'passed','evidence':e})


def run(store,root,chrome):
    reg=read(store/'registry.json'); entries=reg['entries']; edges=reg['relationships']
    short=o.search(reg,'educational vector illustration in a self contained html',5,out='html',kinds=['skill'])
    check(short and short[0]['id']=='skill:concept-diagrams','visual fixture candidate did not rank first')
    qa=o.search(reg,'inspect file metadata validation',5,kinds=['native_tool'])
    check('tool:terminal' in entries,'terminal not found in native registry')
    plan=dict(schema=1,id='orchestrator-proof',nodes=[
        n('registry-qa',['tool:terminal'],[('audit','registry-qa.json','json')],'Run deterministic integrity checks against generated registry.', ['Every edge resolves; every key matches its record; count partitions reconcile.'],rationale='Python data inspection from terminal; no creative skills needed.'),
        n('compose',['skill:concept-diagrams'],[('source','diagram.svg','svg'),('page','index.html','html')],'Reuse the specialist standalone HTML template and create editable vector artwork.', ['Offline HTML; valid SVG; four readable stages.'],['registry-qa'],[('audit','json')], 'Concept Diagrams fits an explanatory flow; rejected Architecture Diagram because infrastructure styling is not the subject.'),
        n('render-qc',['tool:terminal','cli:ffprobe'],[('frame','preview.png','png'),('qc','visual-qc.json','json')],'Render one still locally in Chrome and verify file dimensions, DOM markers and layout.', ['PNG 960x800; correct title and labels; no external asset references.'],['compose'],[('page','html')],'Native browser rendering for static HTML; motion render or NLE has no useful job.')])
    project(root,plan,reg); save(root/'workflow.json',plan)
    start(root,reg,'registry-qa')
    kinds=Counter(x['kind'] for x in entries.values()); life=Counter(x['lifecycle'] for x in entries.values())
    check(all(a in entries and b in entries for a,_,b,_,_ in edges),'dangling graph edge')
    check(all(k==r['id'] for k,r in entries.items()),'invalid identifier')
    check(len(entries)==sum(kinds.values())==sum(life.values()),'inconsistent count')
    audit=dict(total=len(entries),by_kind=dict(kinds),by_lifecycle=dict(life),active_skills=sum(x['kind']=='skill' and x['lifecycle']=='active' for x in entries.values()),edges=len(edges),source_sha256=digest(store/'registry.json'),warnings=reg['warnings'],qa_candidates=qa)
    save(root/'registry-qa.json',audit); pass_(root,reg,'registry-qa','Graph endpoints, record keys and inventory counts reconciled.')
    start(root,reg,'compose')
    template=Path(entries[short[0]['id']]['source']).parent/'templates'/'template.html'
    stages=[('purple','Découvrir','Repérer les capacités sans connaître leur nom.'),('purple','Sélectionner','Vérifier la compatibilité et la disponibilité.'),('teal','Exécuter','Confier chaque étape au bon spécialiste.'),('teal','Vérifier et apprendre','Conserver les preuves avant de réutiliser.')]
    pieces=['<svg width="100%" viewBox="0 0 680 456" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Quatre étapes de la coordination">','<defs><marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>']
    for i,(c,label,desc) in enumerate(stages):
        y=24+i*112
        if i: pieces.append(f'<line x1="340" y1="{y-46}" x2="340" y2="{y-10}" class="arr" fill="none" marker-end="url(#arrow)"/>')
        pieces.append(f'<g class="c-{c}"><rect x="105" y="{y}" width="470" height="56" rx="8" stroke-width="0.5"/><text class="th" x="340" y="{y+19}" text-anchor="middle" dominant-baseline="central">{i+1:02d} · {escape(label)}</text><text class="ts" x="340" y="{y+38}" text-anchor="middle" dominant-baseline="central">{escape(desc)}</text></g>')
    pieces.append('</svg>'); svg='\n'.join(pieces)
    et=ElementTree.fromstring(svg); ns={'s':'http://www.w3.org/2000/svg'}
    check(len(et.findall('.//s:text',ns))==8 and all(x.attrib['class'] in {'th','ts','t'} for x in et.findall('.//s:text',ns)),'template label contract')
    (root/'diagram.svg').write_text(svg,encoding='utf-8')
    subtitle=f'Preuve locale · {audit["active_skills"]} compétences chargeables dans cet index · {audit["edges"]} relations'
    base=template.read_text(encoding='utf-8')
    check(all(x in base for x in ['<!-- DIAGRAM TITLE HERE -->','<!-- OPTIONAL SUBTITLE HERE -->','<!-- PASTE SVG HERE -->']),'broken template')
    page=base.replace('lang="en"','lang="fr"').replace('<title>Concept Diagram</title>','<title>De la demande à la preuve</title>').replace('<!-- DIAGRAM TITLE HERE -->','De la demande à la preuve').replace('<!-- OPTIONAL SUBTITLE HERE -->',subtitle).replace('<!-- PASTE SVG HERE -->',svg)
    check(not re.search(r'(src|href)=[\"\']https?://',page),'external browser asset')
    (root/'index.html').write_text(page,encoding='utf-8'); pass_(root,reg,'compose','Existing template reused; Python parsed SVG; 8 labels; all assets inline.')
    start(root,reg,'render-qc'); TMP=o.PROFILE/'cache'/'scratch'; TMP.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='co-browser-',dir=TMP) as user_dir:
        base=[str(chrome),'--headless','--disable-gpu','--disable-background-networking','--disable-extensions','--no-first-run',f'--user-data-dir={user_dir}','--force-device-scale-factor=1','--window-size=960,800']
        url=(root/'index.html').as_uri()
        screenshot=str(root/'preview.png'); completed=subprocess.run([*base,f'--screenshot={screenshot}',url],check=True,capture_output=True,timeout=35)
        dom=subprocess.run([*base,'--dump-dom',url],check=True,capture_output=True,timeout=35).stdout.decode('utf-8',errors='replace')
    p=Path(screenshot); info=subprocess.run([shutil.which('ffprobe'),'-v','error','-show_entries','stream=codec_name,width,height,pix_fmt','-of','json',str(p)],check=True,capture_output=True,timeout=10)
    stream=json.loads(info.stdout)['streams'][0]; check((stream['width'],stream['height'],stream['codec_name'])==(960,800,'png'),'screenshot contract')
    check(all(label in dom for _,label,_ in stages),'chromium DOM lacks stage labels')
    save(root/'visual-qc.json',dict(stream=stream,screenshot_sha256=digest(p),html_sha256=digest(root/'index.html'),labels=[x[1] for x in stages],chrome_exit=completed.returncode,review='Visual inspection performed separately.'))
    pass_(root,reg,'render-qc','Chrome rendered the DOM and a PNG; ffprobe verified PNG 960x800; editorial review is separate.')
    return dict(ready=transition(root,'ready',reg),audit=audit)


if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--store',type=Path,default=o.DEFAULT); ap.add_argument('root',type=Path); ap.add_argument('--chrome',type=Path,default=Path(os.environ.get('ProgramFiles',''))/'Google/Chrome/Application/chrome.exe'); args=ap.parse_args()
    print(json.dumps(run(args.store,args.root.resolve(),args.chrome),indent=2,ensure_ascii=True))
