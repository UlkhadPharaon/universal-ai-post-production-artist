"""Compose, validate and save a plan-only creative benchmark; no render or approval writes."""
from pathlib import Path
from acceptance import n
from orchestrator import DEFAULT, search
from workflow import compose, read, save


def main():
    reg=read(DEFAULT/'registry.json')
    specs={
      'intent':'audience brand strategy cinematic storytelling product mechanism narrative',
      'art':'discipline arbitration visual aesthetic typography brand coherence',
      'assets':'licensed stock footage assets typography rights local media',
      'motion':'procedural animated kinetic typography branded product film',
      'product':'headless 3d product modeling camera physical materials lighting render',
      'sound':'licensed sound effects foley cue positioning mix',
      'finish':'format handoff composite encode edit lossless source intermediates',
      'qc':'perceived volume and black frames master checks color loudness codec'
    }
    choices={k:search(reg,q,5,kinds=['skill','cli','engine','pipeline']) for k,q in specs.items()}
    nodes=[
      n('intent',['skill:creative-intelligence-layer1','skill:product-storytelling'],[('brief','brief.md','md')],'25-second 16:9 launch fixture; sell the product by revealing its mechanism.', ['One explicit objective and audience; no invented product evidence.']),
      n('direction',['skill:creative-intelligence-layer2','skill:motion-graphics-router'],[('direction-lock','direction.json','json')],'Compare 2–3 visual directions with still examples, then obtain the user’s selection.', ['Explicit choice; single palette, type system and contrast hierarchy.'],inputs=[('brief','md')]),
      n('assets',['skill:media-use','skill:stock-media-library'],[('rights','asset-manifest.json','json')],'Inspect local libraries first; attach sources and rights to stock assets.', ['Unclear rights kept out of export; unknown title fonts remain conditional.'],inputs=[('brief','md')]),
      n('stills',['skill:layer3-production-studio','skill:motion-graphics-router'],[('contact','all-shots.png','png')],'Translate chosen direction to editable shot plan; capture one still per shot.', ['Contact sheet covers every intended shot; obtain explicit approval before full rendering.'],inputs=[('direction-lock','json'),('rights','json')]),
      n('hero',['engine:blender'],[('hero-plate','product.mov','mov')],'Produce the optics-sensitive product hero as a full-quality plate.', ['Physical lighting and actual materials justified; confirm plate color and frame bounds.'],inputs=[('contact','png')],rationale='Blender only where 3D surface and macro lens are material to the brief; no 3D cost for flat typography.'),
      n('type',['skill:hyperframes-core','skill:hyperframes-cli','engine:hyperframes'],[('type-plate','type.mov','mov')],'Build deterministic timed vector typography and export matching alpha plate after format verification.', ['Confirm target version supports the alpha route; use lossless PNG sequence adapter if not.'],inputs=[('contact','png')],rationale='HTML typography and exact timing beat a general 3D renderer for this overlay; alpha remains conditional.'),
      n('sound',['skill:sound-design-stack'],[('mix','mix.wav','wav')],'Build licensed cue sheet and WAV mix after timing lock; audio explicitly requested for this test brief.', ['Verified source rights, anchors, intelligibility and audio alignment.'],inputs=[('contact','png'),('rights','json')]),
      n('conform',['cli:ffmpeg'],[('master','master.mp4','mp4')],'Conform plates and audio, encode the delivery copy once.', ['Match timing and color before compositing; no lossy intermediates.'],inputs=[('hero-plate','mov'),('type-plate','mov'),('mix','wav')]),
      n('qc',['skill:delivery-qc','cli:ffprobe'],[('report','qc.json','json')],'Measure and inspect the complete cut.', ['Confirm duration FPS codec resolution color audio timing loudness true peak and visual continuity.'],inputs=[('master','mp4')])]
    for x in nodes:
        if x['id']=='direction': x['approval']='User-selected direction is required before locking the direction artifact.'
        if x['id'] in {'hero','type'}: x['approval']='All shot stills explicitly approved.'; x['exclusive']=['render-compute']
    composed=compose(dict(schema=1,id='premium-launch-planning-only',nodes=nodes),reg)
    save(DEFAULT/'evidence'/'premium-launch-plan.json',composed['plan']); save(DEFAULT/'evidence'/'premium-launch-routing.json',{'waves':composed['waves'],'candidates':choices,'status':'validated plan only; no customer assets or approvals'})
    print(composed['waves'])


if __name__=='__main__': main()
