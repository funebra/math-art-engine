"""Measure the nine browser configurations using a fresh Chromium page for each case."""
import argparse, csv, gzip, hashlib, io, json, math, os, platform
import subprocess, sys, threading, urllib.request, zipfile
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from datetime import datetime,timezone
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent
CACHE=ROOT/'.cache'
GGB_URL='https://download.geogebra.org/installers/5.4/geogebra-math-apps-bundle-5-4-940-0.zip'
GGB_SHA='6de9badf110cd868ab86ea2c78aba6ec7750ec094a44a2a8c414335a6d450202'
NATIVE={'geometry98':'97ecdd08d109c1588e552bb3999f8cbcefced97194a595175386baf7f07ed9bd',
        'atari':'44ab445328aaad19d8dfc2aabe843d7829f4cad1ba08fc52727ea0e257950cd3'}
ENGINES=['geometry98','p5','atari','three','geogebra','baseline','motion','basegl','pixels']
SIZES=[36,201,600]
ARGS=['--use-angle=swiftshader','--enable-unsafe-swiftshader']
def check_file(path,expected):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=expected:raise ValueError('Wrong source: '+str(path))
def prepare():
    for k,h in NATIVE.items(): check_file(ROOT/'native'/(k+'.js.txt'),h)
    check_file(ROOT/'native'/'render-va01.js','040fc90ebdbab7a27924c3ce06145a1b384c3bd97c29835aa09f7548963e76c2')
    check_file(ROOT/'native'/'render-va11.js','f864bd0aa78e4c313ea330037eda35bc4003c83154108fa105dcc7c97f1ec082')
    check_file(ROOT/'native'/'render-va12.js','2f8f6b6288d2930e6e99f4ac3002c0d8a87f0f40d64326cd28c762a064e084d9')
    CACHE.mkdir(exist_ok=True)
    bundle=CACHE/'geo.zip'
    if not bundle.is_file():
        with urllib.request.urlopen(GGB_URL,timeout=120) as resp: body=resp.read()
        if hashlib.sha256(body).hexdigest()!=GGB_SHA:raise ValueError('Unexpected GeoGebra bundle')
        bundle.write_bytes(body)
    check_file(bundle,GGB_SHA)
    with zipfile.ZipFile(bundle) as z: z.extractall(CACHE)
def chrome():
    if os.environ.get('CHROMIUM_PATH'):return os.environ['CHROMIUM_PATH']
    if sys.platform!='linux' or platform.machine()!='x86_64':return None
    work=CACHE/'runtime'
    work.mkdir(exist_ok=True)
    # Use a private extraction path for the pinned Linux headless binary.
    js="import c from '@sparticuz/chromium';console.log(await c.executablePath())"
    return subprocess.check_output(['node','--input-type=module','-e',js],cwd=ROOT,
                          text=True,env={**os.environ,'TMPDIR':str(work)}).strip()
class Server(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(ROOT),**kwargs)
    def log_message(self,*a):pass
    def do_GET(self):
        if self.path in ('/lab/en.json','/lab/en-US.json'):self.path='/node_modules/p5/translations/en/extracted.json'
        path=Path(self.translate_path(self.path)).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file() or path.relative_to(ROOT).parts[0] not in ('lab','native','node_modules','.cache'):
            self.send_error(404);return
        super().do_GET()
    def guess_type(self,path):
        if path.endswith(('.mjs','.js','.js.txt')):return 'text/javascript'
        return super().guess_type(path)
def stamp():return datetime.now(timezone.utc).isoformat(timespec='seconds')
def ref(i,n,f,depth=False):
    a=math.tau*i/n
    b=math.tau*f/36
    v=[256+190*math.sin(a+b),256+142*math.sin(2*(b-a))]
    return v+[60*math.cos(3*a)] if depth else v
def error(v,target):
    if len(v)!=len(target) or not all(isinstance(t,(float,int)) and math.isfinite(t) for t in v):
        raise ValueError('Missing or non-finite coordinate')
    return max(abs(a-b) for a,b in zip(v,target))
def accuracy(data,n):
    if len(data)!=37 or any(len(row)!=n for row in data): raise ValueError('Position count mismatch')
    rows=[]
    for f,row in enumerate(data):
        errs=[error(point,ref(i,n,f)) for i,point in enumerate(row)]
        rows.append([f,sum(v<=.001 for v in errs),max(errs)])
    return rows,sum(error(a,b)<=.001 for a,b in zip(data[0],data[-1]))
def screen_check(png,n,f):
    # Test presence around each reference, and also detect ink far from the curve.
    im=Image.open(io.BytesIO(png)).convert('L')
    if im.size!=(512,512):raise ValueError('Unexpected device pixel ratio')
    ink={idx for idx,x in enumerate(im.tobytes()) if x<128}
    found=0;allow=set()
    for i in range(n):
        x,y=ref(i,n,f)
        patch={(int(y)+dy)*512+int(x)+dx for dy in range(-4,5) for dx in range(-4,5)
             if (int(x)+dx+.5-x)**2+(int(y)+dy+.5-y)**2<=3**2}
        allow.update(patch)
        found+=bool(ink & patch)
    if not ink: raise ValueError('Blank render')
    return {'frame':f,'hits':found,'ink':len(ink),'outside':len(ink-allow)}
def obj_roundtrip(xyz,path,n):
    if xyz is None:return None
    if len(xyz)!=n: raise ValueError('XYZ count mismatch')
    with path.open('w',encoding='ascii',newline='\n') as stream:
        stream.write('# FUNEBRA va00 point cloud, screen X/Y with depth\n')
        for x,y,z in xyz:stream.write(f'v {x:.8f} {y:.8f} {z:.8f}\n')
        stream.write('p '+' '.join(str(i+1) for i in range(n))+'\n')
    lines=path.read_text().splitlines()
    vertices=[list(map(float,t.split()[1:])) for t in lines if t.startswith('v ')]
    indices=[int(t) for t in lines[-1].split()[1:]]
    if len(vertices)!=n or indices!=list(range(1,n+1)):raise ValueError('Invalid OBJ index stream')
    errs=[error(vertices[j-1],ref(j-1,n,0,True)) for j in indices]
    return {'passed':sum(v<=.001 for v in errs),'vertices':n,'maxError':max(errs)}
def heap(cdp):
    cdp.send('HeapProfiler.collectGarbage')
    return cdp.send('Runtime.getHeapUsage')['usedSize']
def measure(browser,origin,engine,n,out,smoke):
    ctx=browser.new_context(viewport={'width':512,'height':512},device_scale_factor=1,locale='en-US',service_workers='block')
    page=ctx.new_page()
    errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
    page.on('console',lambda msg:print('Browser:',msg.text[:180],flush=True) if msg.type in ('error','warning') else None)
    ctx.route('**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort())
    page.goto(origin+'/lab/scene.html')
    dev=ctx.new_cdp_session(page)
    before=heap(dev)
    meta=page.evaluate('o=>setupTest(o)',{'engine':engine,'n':n})
    meta.update(engine=engine,n=n,baselineBytes=before)
    trials=[]
    for r in range(1 if smoke else 3):
        data=page.evaluate('o=>timed(o)',{'warm':3 if smoke else 18,'frames':8 if smoke else 72})
        if any(t<=0 for t,c in data):raise ValueError('Invalid rAF time')
        trials.append(data)
    meta['retainedBytes']=heap(dev)
    samples=page.evaluate('positions()')
    meta['checks'],meta['closed']=accuracy(samples,n)
    encoded=json.dumps(samples,separators=(',',':'),allow_nan=False).encode()
    (out/f'{engine}-{n}.json.gz').write_bytes(gzip.compress(encoded,mtime=0))
    meta['screens']=[]
    for f in [0,5]:
        page.evaluate('f=>showFrame(f)',f)
        png=page.screenshot(type='png')
        meta['screens'].append(screen_check(png,n,f))
        (out/(engine+'-'+str(n)+'-'+str(f)+'.png')).write_bytes(png)
    if n==201:meta['export']=obj_roundtrip(page.evaluate('readXYZ()'),out/(engine+'.obj'),n)
    if n==36 and (engine in NATIVE or engine=='baseline') and not smoke:meta['paced']=page.evaluate('checkDelay()')
    if engine in ('geometry98','baseline'):
        stats=page.evaluate('G98RenderVA12.stats()' if engine=='geometry98' else 'G98RenderVA11.stats()')
        meta['paintStats']=stats
        if stats['delegated'] or stats['fast']<n*len(trials)*len(trials[0]): raise ValueError('BN fast path not active')
    if engine in ('motion','basegl','pixels'):
        stats=page.evaluate('motionStats()')
        meta['paintStats']=stats
        if stats['points']!=stats['draws']*n or stats['draws']<len(trials)*len(trials[0]): raise ValueError('preview draw missing')
    if errs:raise RuntimeError('Browser errors: '+str(errs[:2]))
    ctx.close()
    return meta,trials
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--smoke',action='store_true',help='201-point startup test without publishable timings')
    parser.add_argument('--out',type=Path,default=Path('measurements'))
    parser.add_argument('--engine',choices=ENGINES,help='Limit smoke check to one adapter')
    parser.add_argument('--cpu-canvas',action='store_true',help='Sensitivity run with accelerated 2D canvas disabled')
    args=parser.parse_args()
    if args.cpu_canvas:ARGS.append('--disable-accelerated-2d-canvas')
    if args.engine and not args.smoke:parser.error('--engine requires --smoke')
    out=args.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    prepare()
    srv=ThreadingHTTPServer(('127.0.0.1',0),Server)
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    origin='http://127.0.0.1:%s'%srv.server_port
    report={'protocol':'va12','smoke':args.smoke,'start':stamp(),'platform':platform.system()+' '+platform.machine(),
            'python':platform.python_version(),'cpuCount':os.cpu_count(),'flags':ARGS,'cases':[]}
    if sys.platform=='linux':
        report['cpu']=next((l.split(':')[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),'unknown')
    with sync_playwright() as pw, (out/'frames.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['engine','n','trial','frame','raf_ms','submit_ms'])
        b=pw.chromium.launch(executable_path=chrome(),args=ARGS,headless=True)
        report['chromium']=b.version
        for j,n in enumerate([201] if args.smoke else SIZES):
            order=ENGINES[2*j:]+ENGINES[:2*j]
            # Keep the six comparisons adjacent. Reverse their order in the repeat.
            group=['baseline','geometry98','basegl','motion','pixels','three']
            group=group[j:]+group[:j]
            if args.cpu_canvas:group.reverse()
            others=[k for k in order if k not in group]
            order=others[:j]+group+others[j:]
            for k in ([args.engine] if args.engine else order):
                print(stamp(),k,n,flush=True)
                m,trials=measure(b,origin,k,n,out,args.smoke)
                for r,rows in enumerate(trials):
                    for i,(dt,work) in enumerate(rows):writer.writerow([k,n,r+1,i,dt,work])
                f.flush()
                report['cases'].append(m)
                (out/'observations.json').write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')
                print(m['version'],sum(q[1] for q in m['checks']),m['screens'],m.get('export'),flush=True)
        b.close()
    srv.shutdown()
    report['end']=stamp()
    (out/'observations.json').write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')
    if not args.smoke:subprocess.run([sys.executable,str(ROOT/'score.py'),str(out)],check=True)
if __name__=='__main__':main()
