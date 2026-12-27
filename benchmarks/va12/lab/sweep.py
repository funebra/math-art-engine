"""Supplemental 1° accuracy test. Read all three Geometry98 paths outside all timings."""
import sys,json,math,threading,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from run import chrome,ARGS,Server,ThreadingHTTPServer,sync_playwright,check_file,ROOT
check_file(ROOT/'native'/'render-va12.js','2f8f6b6288d2930e6e99f4ac3002c0d8a87f0f40d64326cd28c762a064e084d9')
server=ThreadingHTTPServer(('127.0.0.1',0),Server)
threading.Thread(target=server.serve_forever,daemon=True).start()
url='http://127.0.0.1:%s'%server.server_port
keys=['geometry98','motion','pixels']
results={k:{'passed':0,'maxXYZ':[0,0,0],'closed':0} for k in keys}
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=chrome(),args=ARGS,headless=True)
    ctx=b.new_context(viewport={'width':512,'height':512},device_scale_factor=1,locale='en-US',service_workers='block')
    ctx.route('**/*',lambda route:route.continue_() if route.request.url.startswith(url+'/') else route.abort())
    p=ctx.new_page()
    p.goto(url+'/lab/scene.html')
    p.evaluate("setupTest({engine:'geometry98',n:600})")
    p.evaluate("""()=>{
      scodeZ.value='60*Math.cos(3*(2*Math.PI*(o-1)/pointCount))';
      const E=G98RenderVA12;
      const nodes=Array.from({length:600},(_,j)=>document.getElementById('bn'+(j+1)));
      const surface=()=>{const c=document.createElement('canvas');c.width=c.height=512;return c};
      const canvas=surface(),pix=E.createPixels(canvas),glView=E.createMotion(surface());
      const g=canvas.getContext('2d'),mask=new Uint8Array(512*512);
      window.readDegree=degree=>{
        const phi=Math.PI*degree/180;
        window.phase=phi;isId=0;isIndex.length=0;
        if(!E.paintFrame().ok||isId!==600||E.stats().delegated)throw Error('Missing sweep');
        pix.draw(phi);glView.draw(phi);
        const points=pix.read();
        // Recreate a clean 3 by 3 footprint for every center and compare every
        // color channel. Check the entire screen, including old and empty sites.
        mask.fill(255);
        for(const [x,y] of points){
          const u=Math.floor(x),v=Math.floor(y);
          for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++)mask[(v+i)*512+u+j]=0;
        }
        const data=g.getImageData(0,0,512,512).data;
        for(let i=0,k=0;i<mask.length;i++,k+=4){
          if(data[k]!==mask[i]||data[k+1]!==mask[i]||data[k+2]!==mask[i]||data[k+3]!==255)
            throw Error('Unexpected Canvas pixel at '+i+' for '+degree+' degrees');
        }
        return {geometry98:nodes.map(p=>[parseFloat(p.style.left),parseFloat(p.style.top),Number(p.dataset.z)]),
          pixels:points,motion:glView.read()};
      };
    }""")
    first=None
    hashes={k:hashlib.sha256() for k in keys}
    for lo in range(0,361,8):
        batch=p.evaluate("lo=>Array.from({length:Math.min(8,361-lo)},(_,j)=>readDegree(lo+j))",lo)
        for degree,row in enumerate(batch,start=lo):
            if degree==0:first=row
            phi=math.radians(degree)
            targets=[]
            for j in range(600):
                a=math.tau*j/600
                targets.append([256+190*math.sin(phi+a),256+142*math.sin(2*(phi-a)),60*math.cos(3*a)])
            for key in keys:
                if len(row[key])!=600:raise ValueError((key,degree,'wrong count'))
                hashes[key].update(json.dumps(row[key],separators=(',',':'),allow_nan=False).encode())
                r=results[key]
                for i,(pt,ref) in enumerate(zip(row[key],targets)):
                    err=[abs(x-y) for x,y in zip(pt,ref,strict=True)]
                    if not all(t<=.001 for t in err):raise ValueError((key,i,degree,err))
                    r['passed']+=1
                    r['maxXYZ']=[max(x,y) for x,y in zip(err,r['maxXYZ'])]
                    if degree==360:r['closed']+=int(all(abs(x-y)<=.001 for x,y in zip(pt,first[key][i])))
    for k in keys:
        if results[k]['passed']!=216600 or results[k]['closed']!=600:raise ValueError(k)
        results[k]['coordinateSHA256']=hashes[k].hexdigest()
    print(json.dumps(dict(chromium=b.version,points=600,start=0,end=360,step=1,tolerance=.001,
        canvasFrames=361,canvasPixelsCompared=361*512*512,results=results),indent=2))
    b.close()
server.shutdown()
