"""Offline contract tests and a reproducible catalog benchmark."""
from collections import Counter
from pathlib import Path
import argparse
import json
import os
import sys
import tempfile
import time
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import orchestrator as o
from workflow import project, read, save, transition, validate

TMP=o.PROFILE/'cache'/'scratch'


def node(id,cap='skill:one',**kw):
    return dict(id=id,objective='Implement '+id,capabilities=[cap],depends=[],inputs=[],outputs=[],method='Hermes runs tested operation',acceptance=['Inspect output'],recovery='Retry only this branch',**{}) | kw


def output(id,fmt='json'):
    return dict(id=id,format=fmt,path=id+'.'+fmt,version='1')


class Tests(unittest.TestCase):
    def setUp(self):
        TMP.mkdir(parents=True,exist_ok=True)
        t=tempfile.TemporaryDirectory(prefix='cap-orch-test-',dir=TMP); self.addCleanup(t.cleanup); self.root=Path(t.name)
        self.reg={'entries':{f'skill:{x}':{'lifecycle':'active','status':'implemented'} for x in ['one','two','three']},'relationships':[]}

    def act(self,cmd,n=None,**kw): return transition(self.root/'run',cmd,self.reg,n,{'evidence':'Test fixture',**kw})
    def plan(self,*nodes): return dict(schema=1,id='test',nodes=list(nodes))

    def test_evolution(self):
        store=self.root/'state'; src=self.root/'skills'; file=src/'specialist'/'SKILL.md'; file.parent.mkdir(parents=True)
        file.write_text('---\nname: specialist\ndescription: Trace zircon calibration.\n---\n# Verify prism wavelength\n',encoding='utf-8')
        self.assertEqual(o.refresh(store,src)['delta']['added'],1)
        self.assertEqual(o.refresh(store,src)['cache'],{'reused':1})
        self.assertEqual(o.search(read(store/'registry.json'),'zircon')[0]['id'],'skill:specialist')
        file.write_text(file.read_text(encoding='utf-8').replace('zircon','tourmaline'),encoding='utf-8')
        self.assertEqual(o.refresh(store,src)['delta']['changed'],1)
        self.assertEqual(o.search(read(store/'registry.json'),'zircon'),[])
        archive=src/'.archive'/'specialist'; archive.mkdir(parents=True)
        moved=file.replace(archive/'SKILL.md'); self.assertEqual(o.refresh(store,src)['lifecycle'],{'archived':1})
        self.assertEqual(o.search(read(store/'registry.json'),'tourmaline'),[])
        moved.unlink(); self.assertEqual(o.refresh(store,src)['delta']['removed'],1)

    def test_nested_loadable_versus_support_copy(self):
        store=self.root/'state'; src=self.root/'skills'
        for path, name in [('hub','hub'),('hub/disciplines/specialist','specialist'),('hub/templates/bundled','bundled')]:
            p=src/path/'SKILL.md'; p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text(f'---\nname: {name}\ndescription: Verify reusable components.\n---\n# Test\n',encoding='utf-8')
        o.refresh(store,src); entries=read(store/'registry.json')['entries']
        self.assertIn('skill:specialist',entries)
        self.assertTrue(any(r['name']=='bundled' and r['lifecycle']=='nested' for r in entries.values()))

    def test_cycle(self):
        with self.assertRaisesRegex(ValueError,'cycle'): validate(self.plan(node('a',depends=['b']),node('b',depends=['a'])),self.reg)

    def test_contract_mismatch(self):
        with self.assertRaisesRegex(ValueError,'incompatible'):
            validate(self.plan(node('a',outputs=[output('x')]),node('b',depends=['a'],inputs=[{'id':'x','format':'wav'}])),self.reg)

    def test_missing_dependency_and_conflict(self):
        self.reg['relationships']=[['skill:one','requires','skill:two','declared','fixture']]
        with self.assertRaisesRegex(ValueError,'missing declared'): validate(self.plan(node('a')),self.reg)
        self.reg['relationships']=[['skill:one','conflicts_with','skill:two','declared','fixture']]
        with self.assertRaisesRegex(ValueError,'conflicting'): validate(self.plan(node('a',capabilities=['skill:one','skill:two'])),self.reg)

    def test_output_path_escape(self):
        with self.assertRaisesRegex(ValueError,'unsafe'): validate(self.plan(node('a',outputs=[output('x')|{'path':'../x.json'}])),self.reg)

    def test_gpu_and_approval(self):
        project(self.root/'run',self.plan(node('a',exclusive=['gpu'],approval='Stills'),node('b',exclusive=['gpu'])),self.reg)
        with self.assertRaisesRegex(ValueError,'approval'): self.act('record','a',status='running')
        self.act('record','a',status='running',approval_ref='Test yes')
        with self.assertRaisesRegex(ValueError,'resource busy'): self.act('record','b',status='running')

    def test_recovery_preserves_independent_artifact(self):
        plan=self.plan(node('left',outputs=[output('design')]),node('right','skill:two',fallbacks=['skill:three']),node('qc',depends=['left','right']))
        project(self.root/'run',plan,self.reg)
        self.act('record','left',status='running')
        with self.assertRaisesRegex(ValueError,'missing'): self.act('record','left',status='passed')
        save(self.root/'run'/'design.json',{'preserve':True}); self.act('record','left',status='passed')
        before=self.act('ready')['artifacts']['design']; self.act('record','right',status='running'); self.act('record','right',status='failed')
        self.reg['entries']['skill:two']['status']='unavailable'
        with self.assertRaisesRegex(ValueError,'unavailable capability'): self.act('retry','right')
        self.assertEqual(self.act('retry','right',capabilities=['skill:three'])['reset'],['qc','right'])
        self.act('record','right',status='running'); self.act('record','right',status='passed')
        self.assertEqual(self.act('ready')['artifacts']['design'],before)
        self.assertEqual(self.act('ready')['ready'],['qc'])
        save(self.root/'run'/'design.json',{'preserve':False})
        self.assertEqual(self.act('ready')['drift'],['left','qc']); self.assertEqual(self.act('ready')['ready'],[])

    def test_provider_agnostic(self):
        for flag in (False,True):
            plan=self.plan(node('a',requires_features=['vision'])) | {'runtime_features':{'vision':flag}}
            if flag: self.assertEqual(validate(plan,self.reg),[['a']])
            else:
                with self.assertRaisesRegex(ValueError,'not confirmed'): validate(plan,self.reg)

    def test_compose_infers_handoff(self):
        from workflow import compose
        plan=self.plan(node('a',outputs=[output('x')]),node('b',inputs=[{'id':'x','format':'json'}]))
        self.assertEqual(compose(plan,self.reg)['waves'],[['a'],['b']])


BENCH=[
 ('speech to text, timestamped sidecar, not burned-in','skill:subtitle-edit'),
 ('keep footage intact and add graphic overlays timed to interview','skill:talking-head-recut'),
 ('perceived volume and black frames master delivery checks','skill:delivery-qc'),
 ('structural match source code tree without regex','skill:ast-grep'),
 ('source attribution evidence with exact citations for claims','skill:grounded-citations'),
 ('editable brand tokens portable file format and lint','skill:design-md'),
 ('educational vector illustration in a self contained html','skill:concept-diagrams'),
 ('keep record of feed changes and avoid repeats','skill:watchers'),
 ('word timing animation anchored to exact spoken moments','skill:word-locked-motion'),
 ('hands free input landmarks to control an interactive app','skill:mediapipe-hand-tracking-pipeline'),
 ('licensed sound effects and foley placed on a timeline','skill:sound-design-stack'),
 ('remove backdrop while keeping the photographed subject','skill:background-removal'),
]


def bench(store):
    reg=read(store/'registry.json'); rows=[]
    for query,expected in BENCH:
        row=dict(query=query,expected=expected)
        for k,base in [('metadata_only',True),('enriched',False)]:
            start=time.perf_counter(); found=o.search(reg,query,5,kinds=['skill'],baseline=base)
            row[k]=dict(ids=[x['id'] for x in found],bytes=len(json.dumps(found,ensure_ascii=False).encode()),ms=round((time.perf_counter()-start)*1000,2))
        rows.append(row)
    summary={}
    for k in ('metadata_only','enriched'):
        summary[k]=dict(top1=sum(r['expected'] in r[k]['ids'][:1] for r in rows),top5=sum(r['expected'] in r[k]['ids'] for r in rows),bytes=sum(r[k]['bytes'] for r in rows),ms=round(sum(r[k]['ms'] for r in rows),2))
    data=dict(method='Paired deterministic skill-only retrieval; not live model A/B. Small authored non-blind set; some synonyms overlap terminology.',cases=rows,summary=summary)
    save(store/'evidence'/'benchmark.json',data); print(json.dumps(summary,indent=2)); return data


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--bench',action='store_true'); p.add_argument('--store',type=Path,default=o.DEFAULT); a=p.parse_args()
    if a.bench: bench(a.store)
    else: unittest.main(argv=[sys.argv[0]],verbosity=2)
