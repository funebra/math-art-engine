"""Audit the archived results and their links to the chart, CSV and screen captures."""
import json, csv, gzip, hashlib, sys, ast
from pathlib import Path
from score import compute,require
from run import NATIVE, check_file, screen_check
ROOT=Path(__file__).resolve().parent
def verify():
    for k,h in NATIVE.items():check_file(ROOT/'native'/(k+'.js.txt'),h)
    snapshot=json.loads((ROOT/'snapshot.js').read_text(encoding='utf-8').strip().removeprefix('const snapshot = ').removesuffix(';'))
    combined=list(csv.DictReader((ROOT/'FUNEBRA-va00-results.csv').open(encoding='utf-8-sig')))
    require(len(combined)==31 and combined[-1]['engine']=='TouchDesigner' and not combined[-1]['on_time_pct'],'TD placeholder')
    names={'geometry98':'FUNEBRA Geometry98','atari':'FUNEBRA Atari','three':'Three.js','p5':'p5.js','geogebra':'GeoGebra Classic'}
    for idx,mode in enumerate(('data','canvas')):
        folder=ROOT/mode
        m=compute(folder)
        require(m==json.loads((folder/'scores.json').read_text(encoding='utf-8')),'score mismatch')
        delays=snapshot[mode].pop('delays')
        require(m==snapshot[mode],'report differs from verified scores')
        source=json.loads((folder/'observations.json').read_text(encoding='utf-8'))
        require(('--disable-accelerated-2d-canvas' in source['flags'])==bool(idx),'wrong flag')
        for c in source['cases']:
            key=c['engine']
            if 'paced' in c: require(delays[key]==c['paced']['elapsedMs'],'paced wait')
            if c['n']==201:
                for s in c['screens']:
                    img=(folder/(key+'-'+str(s['frame'])+'.png')).read_bytes()
                    require(screen_check(img,201,s['frame'])==s,'pixel test mismatch')
        for r in m['rows']:
            line,=[v for v in combined[15*idx:15*idx+15] if v['engine']==names[r['engine']] and int(v['points'])==r['n']]
            require(float(line['on_time_pct'])==r['onTime'] and float(line['xy_pass_pct'])==r['positions'] and int(line['on_time_count'])==r['onTimeCount'],'CSV mismatch')
        print(mode,len(m['rows'])*216,'intervals,',sum(37*r['n'] for r in m['rows']),'positions, 10 screenshots and 4 OBJ files verified')
    code=(ROOT/'touchdesigner.py').read_text(encoding='utf-8')
    compile(code,'touchdesigner.py','exec')
    callback=next(n for n in ast.parse(code).body if isinstance(n,ast.Assign))
    compile(callback.value.value,'callback','exec')
    print('TouchDesigner syntax only. Native execution still required.')
if __name__=='__main__':verify()
