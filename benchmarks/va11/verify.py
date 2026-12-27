"""Recompute both published settings and the balanced repeat. No external requests."""
import ast,csv,gzip,json
from pathlib import Path
from score import compute,require
from run import NATIVE,check_file,screen_check
from lab.snapshot import generate
from paired import score as paired_score
ROOT=Path(__file__).resolve().parent
def verify():
    for k,h in NATIVE.items():check_file(ROOT/'native'/(k+'.js.txt'),h)
    check_file(ROOT/'native'/'render-va11.js','f864bd0aa78e4c313ea330037eda35bc4003c83154108fa105dcc7c97f1ec082')
    check_file(ROOT/'native'/'render-va01.js','040fc90ebdbab7a27924c3ce06145a1b384c3bd97c29835aa09f7548963e76c2')
    for line in (ROOT/'lab/reference.sha256').read_text().splitlines():
        digest,filename=line.split()
        check_file(ROOT/filename,digest)
    require(paired_score(ROOT/'paired')==json.loads((ROOT/'paired/scores.json').read_text()),'repeat scores')
    for name,content in generate().items():require((ROOT/name).read_bytes()==content,'outdated '+name)
    combined=list(csv.DictReader((ROOT/'FUNEBRA-va11-results.csv').open(encoding='utf-8-sig')))
    require(len(combined)==43 and combined[-1]['engine']=='TouchDesigner' and not combined[-1]['on_time_pct'],'TD placeholder')
    for idx,mode in enumerate(('data','canvas')):
        folder=ROOT/mode
        m=compute(folder)
        require(m==json.loads((folder/'scores.json').read_text(encoding='utf-8')),'score mismatch')
        source=json.loads((folder/'observations.json').read_text(encoding='utf-8'))
        require(('--disable-accelerated-2d-canvas' in source['flags'])==bool(idx),'wrong flag')
        for c in source['cases']:
            key,n=c['engine'],c['n']
            if key=='geometry98':
                require(c['paintStats']['delegated']==0 and c['paintStats']['fast']>=n*216,'paint fallback')
                for target in [ROOT/'reference'/f'geometry98-{n}.json.gz',folder/f'baseline-{n}.json.gz']:
                    require(gzip.decompress((folder/f'geometry98-{n}.json.gz').read_bytes())==gzip.decompress(target.read_bytes()),'changed DOM coordinates')
            if key=='motion':
                require(c['paintStats']['points']>=216*n,'WebGL draw count')
                require(gzip.decompress((folder/f'motion-{n}.json.gz').read_bytes())==gzip.decompress((folder/f'three-{n}.json.gz').read_bytes()),'WebGL readback disagrees with Three.js')
                three=next(t for t in source['cases'] if t['engine']=='three' and t['n']==n)
                require(c['renderer']==three['renderer'],'WebGL device differs')
            for s in c['screens']:
                img=(folder/f"{key}-{n}-{s['frame']}.png").read_bytes()
                require(screen_check(img,n,s['frame'])==s,'pixel test mismatch')
                if key=='geometry98':require(img==(folder/f"baseline-{n}-{s['frame']}.png").read_bytes(),'changed screenshot')
        for key in ('baseline','geometry98'):
            require((folder/(key+'.obj')).read_bytes()==(ROOT/'reference/va01.obj').read_bytes(),'changed XYZ')
        require((folder/'motion.obj').read_bytes()==(folder/'three.obj').read_bytes(),'WebGL XYZ mismatch')
        require(all(r['positions']==r['screen']==r['closure']==100 and r['obj'] in (None,100) for r in m['rows']),'accuracy regression')
        print(mode,len(m['rows'])*216,'intervals,',sum(37*r['n'] for r in m['rows']),'positions, 42 screenshots and 6 OBJ files verified')
    code=(ROOT/'touchdesigner.py').read_text(encoding='utf-8')
    compile(code,'touchdesigner.py','exec')
    callback=next(n for n in ast.parse(code).body if isinstance(n,ast.Assign))
    compile(callback.value.value,'callback','exec')
    print('TouchDesigner syntax only. Native execution still required.')
    editor=json.loads((ROOT/'editor-checks.json').read_text())
    require(editor['xyz_pass_count']==600 and editor['other_points_unchanged']==599 and editor['reloaded'] and editor['panel_visible'] and editor['webgl_600_xyz'] and editor['preview_cleanup'],'editor tests')
    check_file(ROOT/'native/render-va11.js',editor['painter_sha256'])
    print('Full editor check record matches the painter. 2,304 additional timing intervals verified.')
if __name__=='__main__':verify()
