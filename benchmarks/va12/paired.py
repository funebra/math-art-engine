"""600-BN repeat for three Geometry98 views and Three.js. This is separate from the primary run."""
from pathlib import Path
import csv, json, statistics, math, sys, threading
from collections import defaultdict
from run import ROOT,ARGS,Server,ThreadingHTTPServer,chrome,sync_playwright,accuracy,screen_check,stamp,check_file
# A four-treatment Williams design. Each implementation occurs once per slot,
# and every ordered pair occurs once in adjacent slots per mode.
KEYS=('pixels','geometry98','motion','three')
ORDERS=((0,1,3,2),(1,2,0,3),(2,3,1,0),(3,0,2,1))
def order(mode):
    return [[KEYS[i] for i in row] for row in (ORDERS if mode=='data' else ORDERS[::-1])]
def collect(out):
    check_file(ROOT/'native'/'render-va11.js','f864bd0aa78e4c313ea330037eda35bc4003c83154108fa105dcc7c97f1ec082')
    check_file(ROOT/'native'/'render-va12.js','2f8f6b6288d2930e6e99f4ac3002c0d8a87f0f40d64326cd28c762a064e084d9')
    from run import NATIVE
    check_file(ROOT/'native'/'geometry98.js.txt',NATIVE['geometry98'])
    check_file(ROOT/'native'/'render-va01.js','040fc90ebdbab7a27924c3ce06145a1b384c3bd97c29835aa09f7548963e76c2')
    out.mkdir(parents=True,exist_ok=False)
    srv=ThreadingHTTPServer(('127.0.0.1',0),Server)
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    origin='http://127.0.0.1:%s'%srv.server_port
    report={'start':stamp(),'warmup':18,'measured':72,'cases':[]}
    with sync_playwright() as pw, (out/'frames.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['mode','block','slot','engine','frame','raf_ms','submit_ms'])
        for mode in ('data','canvas'):
            flags=ARGS+(['--disable-accelerated-2d-canvas'] if mode=='canvas' else [])
            b=pw.chromium.launch(executable_path=chrome(),args=flags,headless=True)
            report[mode]={'flags':flags,'chromium':b.version}
            for block,engines in enumerate(order(mode),1):
                for slot,key in enumerate(engines,1):
                    print(stamp(),mode,block,slot,key,flush=True)
                    ctx=b.new_context(viewport={'width':512,'height':512},device_scale_factor=1,locale='en-US',service_workers='block')
                    ctx.route('**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort())
                    page=ctx.new_page()
                    errs=[]
                    page.on('pageerror',lambda e:errs.append(str(e)))
                    page.goto(origin+'/lab/scene.html')
                    meta=page.evaluate('o=>setupTest(o)',{'engine':key,'n':600})
                    frames=page.evaluate('o=>timed(o)',{'warm':18,'frames':72})
                    import hashlib
                    raw=page.evaluate('positions()')
                    checks,closure=accuracy(raw,600)
                    sha=hashlib.sha256(json.dumps(raw,separators=(',',':'),allow_nan=False).encode()).hexdigest()
                    if key=='geometry98':
                        stats=page.evaluate('G98RenderVA12.stats()')
                        if stats['delegated'] or stats['fast']!=128*600:raise ValueError((key,stats))
                    elif key!='three':
                        stats=page.evaluate('motionStats()')
                        if stats['points']!=128*600:raise ValueError((key,stats))
                    else:stats=None
                    page.evaluate('showFrame(5)')
                    sample=screen_check(page.screenshot(type='png'),600,5)
                    if errs or sum(t[1] for t in checks)!=22200 or closure!=600 or sample['hits']!=600:raise ValueError((key,errs[:2]))
                    report['cases'].append(dict(mode=mode,block=block,slot=slot,engine=key,xy=22200,
                        coordsSHA256=sha,drawStats=stats,worst=max(t[-1] for t in checks),closed=closure,screen=sample,**meta))
                    for i,(dt,work) in enumerate(frames):writer.writerow([mode,block,slot,key,i,dt,work])
                    f.flush()
                    ctx.close()
            b.close()
    srv.shutdown()
    report['end']=stamp()
    (out/'observations.json').write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')
def score(out):
    obs=json.loads((out/'observations.json').read_text())
    rows=list(csv.DictReader((out/'frames.csv').open()))
    if len(rows)!=2304 or len(obs['cases'])!=32 or not obs.get('end'):raise ValueError('incomplete paired test')
    groups=defaultdict(list)
    for i,c in enumerate(obs['cases']):
        mode=['data','canvas'][i//16]
        block=(i//4)%4
        slot=i%4
        key=order(mode)[block][slot]
        if (c['mode'],c['block'],c['slot'],c['engine'])!=(mode,block+1,slot+1,key):raise ValueError('order')
        if c['xy']!=22200 or c['closed']!=600 or c['screen']['hits']!=600 or not 0<=c['worst']<=.001:raise ValueError('accuracy')
        for j,r in enumerate(rows[i*72:(i+1)*72]):
            if (r['mode'],int(r['block']),int(r['slot']),r['engine'],int(r['frame']))!=(mode,block+1,slot+1,key,j):raise ValueError('missing or duplicate timing')
            dt,ms=float(r['raf_ms']),float(r['submit_ms'])
            if not math.isfinite(dt+ms) or dt<=0 or ms<0:raise ValueError('invalid timing')
            groups[mode,key].append((dt,ms))
    result={}
    for mode in ('data','canvas'):
        result[mode]={}
        for key in KEYS:
            dt,ms=zip(*groups[mode,key])
            counts=[sum(x<=20 for x in dt[j:j+72]) for j in range(0,288,72)]
            result[mode][key]=dict(count=sum(counts),pct=100*sum(counts)/288,blocks=counts,
                rate=288000/sum(dt),median=statistics.median(ms),mean=statistics.mean(ms))
    return result
if __name__=='__main__':
    out=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'measurements'/'paired'
    if '--check' not in sys.argv:collect(out)
    result=score(out)
    if '--check' in sys.argv:
        if result!=json.loads((out/'scores.json').read_text()):raise ValueError('paired scores differ')
    else:(out/'scores.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(result))
