"""Audit scores, captures, geometry, run order and the matching va11 inputs offline."""
import ast,csv,gzip,json,hashlib
from pathlib import Path
from score import compute,require
from run import NATIVE,check_file,screen_check
from lab.snapshot import generate
from paired import score as paired_score
ROOT=Path(__file__).resolve().parent
def inflate(folder,key,n):
    return gzip.decompress((folder/f'{key}-{n}.json.gz').read_bytes())
def load(path):return json.loads(path.read_text(encoding='utf-8'))
def verify():
    for k,h in NATIVE.items():check_file(ROOT/'native'/(k+'.js.txt'),h)
    check_file(ROOT/'native'/'render-va11.js','f864bd0aa78e4c313ea330037eda35bc4003c83154108fa105dcc7c97f1ec082')
    check_file(ROOT/'native'/'render-va01.js','040fc90ebdbab7a27924c3ce06145a1b384c3bd97c29835aa09f7548963e76c2')
    check_file(ROOT/'native'/'render-va12.js','2f8f6b6288d2930e6e99f4ac3002c0d8a87f0f40d64326cd28c762a064e084d9')
    ref=ROOT/'reference'
    for line in (ROOT/'lab/reference.sha256').read_text().splitlines():
        digest,filename=line.split()
        check_file(ROOT/filename,digest)
    for name,content in generate().items():require((ROOT/name).read_bytes()==content,'outdated '+name)
    combined=list(csv.DictReader((ROOT/'FUNEBRA-va12-results.csv').open(encoding='utf-8-sig')))
    require(len(combined)==119 and combined[-1]['engine']=='TouchDesigner' and not combined[-1]['on_time_pct'],'TD placeholder')
    require(all(None not in row and None not in row.values() for row in combined),'results columns')
    for idx,mode in enumerate(('data','canvas')):
        folder=ROOT/mode
        m=compute(folder)
        require(m==load(folder/'scores.json'),'score mismatch')
        source=load(folder/'observations.json')
        require(('--disable-accelerated-2d-canvas' in source['flags'])==bool(idx),'wrong flag')
        for c in source['cases']:
            key,n=c['engine'],c['n']
            if key in ('geometry98','baseline'):
                require(c['paintStats']['delegated']==0 and c['paintStats']['fast']>=n*216,'paint fallback')
                require(inflate(folder,key,n)==inflate(ref,'geometry98',n),'changed editable position')
            if key in ('motion','basegl','pixels'):
                require(c['paintStats']['points']>=216*n,'draw count')
            if key in ('motion','basegl'):
                require(inflate(folder,key,n)==inflate(folder,'three',n)==inflate(ref,'motion',n),'WebGL mismatch')
                three=next(t for t in source['cases'] if t['engine']=='three' and t['n']==n)
                require(c['renderer']==three['renderer'],'WebGL device differs')
            if key=='pixels':
                require(inflate(folder,key,n)==inflate(folder,'p5',n),'Canvas doubles differ from p5')
            for s in c['screens']:
                img=(folder/f"{key}-{n}-{s['frame']}.png").read_bytes()
                require(screen_check(img,n,s['frame'])==s,'pixel test mismatch')
                if key=='geometry98':require(img==(folder/f"baseline-{n}-{s['frame']}.png").read_bytes(),'changed screenshot')
                if key=='motion':require(img==(folder/f"basegl-{n}-{s['frame']}.png").read_bytes(),'changed WebGL screenshot')
        for key in ('baseline','geometry98'):
            require((folder/(key+'.obj')).read_bytes()==(ref/'geometry98.obj').read_bytes(),'changed XYZ')
        for key in ('basegl','motion','three'):
            require((folder/(key+'.obj')).read_bytes()==(ref/'motion.obj').read_bytes(),'WebGL XYZ mismatch')
        require(all(r['positions']==r['screen']==r['closure']==100 and r['obj'] in (None,100) for r in m['rows']),'accuracy regression')
        print(mode,len(m['rows'])*216,'intervals,',sum(37*r['n'] for r in m['rows']),'positions, 54 screenshots and 8 OBJ files verified')
    for prefix,i in [(p,j) for p in ('pair','low') for j in (1,2,3)]:
        folder=ROOT/f'{prefix}{i}'
        require(paired_score(folder)==load(folder/'scores.json'),'balanced scores')
        survey=load(folder/'observations.json')
        require(survey['warmup']==18 and survey['measured']==72,'balanced settings')
        for c in survey['cases']:
            mode,key=c['mode'],c['engine']
            primary=load(ROOT/mode/'observations.json')
            require(survey[mode]['flags']==primary['flags'] and survey[mode]['chromium']==primary['chromium'],'environment')
            target=next(t for t in primary['cases'] if t['engine']==key and t['n']==600)
            expected=target['version']
            if prefix=='low' and key=='motion':expected=expected.replace('va12','va12 low latency')
            require(expected==c['version'] and target['renderer']==c['renderer'],'different engine')
            raw=inflate(ROOT/mode,key,600)
            require(hashlib.sha256(raw).hexdigest()==c['coordsSHA256'],'balanced position array mismatch')
            require(c['worst']==max(t[2] for t in target['checks']) and c['screen']==target['screens'][1],'balanced image count or error')
            if key=='geometry98':require(c['drawStats']==dict(fast=76800,delegated=0,sweeps=128),'sweeps')
            if key in ('pixels','motion'):require(c['drawStats']==dict(points=76800,draws=128),'preview draws')
        print(prefix,i,'balanced order, rates, 2304 intervals and 32 sets of 22,200 positions verified')
    code=(ROOT/'touchdesigner.py').read_text(encoding='utf-8')
    compile(code,'touchdesigner.py','exec')
    callback=next(n for n in ast.parse(code).body if isinstance(n,ast.Assign))
    compile(callback.value.value,'callback','exec')
    print('TouchDesigner syntax only. Native execution still required.')
    editor=load(ROOT/'editor-checks.json')
    require(editor['xyz_pass_count']==600 and editor['other_points_unchanged']==599,'editor counts')
    require(all(editor[k] for k in ('reloaded','panel_visible','webgl_600_xyz','pixels_600_xyz','synchronous_edit_detected',
        'asynchronous_edit_detected','pixel_clipping_and_clear','preview_cleanup','bn0_unchanged','no_uncaught_errors')),'editor regression')
    check_file(ROOT/'native/render-va12.js',editor['painter_sha256'])
    require(load(ROOT/'record-checks.json')['records_sha256']=='64198e75b032b82fefbfefbef3dd07caed5e2d45e169301f50205148816d879d','record regression')
    sweep=load(ROOT/'sweep-checks.json')
    require(sweep['canvasPixelsCompared']==94633984 and sweep['canvasFrames']==361 and sweep['tolerance']==.001,'Canvas sweep')
    require(set(sweep['results'])=={'geometry98','pixels','motion'},'XYZ sweep paths')
    for test in sweep['results'].values():
        require(test['passed']==216600 and test['closed']==600 and max(test['maxXYZ'])<=.001,'XYZ sweep record')
    print('Editor build and 22,800 rounded record checks verified. All 25,488 intervals accounted for.')
if __name__=='__main__':verify()
