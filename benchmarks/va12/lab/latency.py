"""Check whether Chromium supports low-latency WebGL *and* exposes visible results.
This optional diagnostic is separate from the scored run. No timing data collected.
"""
import json,sys,threading,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from run import chrome,ARGS,Server,ThreadingHTTPServer,sync_playwright,accuracy,screen_check
def probe():
    server=ThreadingHTTPServer(('127.0.0.1',0),Server)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url='http://127.0.0.1:%s'%server.server_port
    report={}
    with sync_playwright() as pw:
        for folder in ('data','canvas'):
            flags=ARGS+(['--disable-accelerated-2d-canvas'] if folder=='canvas' else [])
            b=pw.chromium.launch(executable_path=chrome(),args=flags,headless=True)
            ctx=b.new_context(viewport={'width':512,'height':512},device_scale_factor=1,locale='en-US',service_workers='block')
            ctx.route('**/*',lambda route:route.continue_() if route.request.url.startswith(url+'/') else route.abort())
            page=ctx.new_page()
            page.goto(url+'/lab/scene.html')
            page.evaluate("setupTest({engine:'geometry98',n:600})")
            result=page.evaluate("""()=>{
              const stage=document.getElementById('stage');
              for(const e of stage.querySelectorAll('.bn'))e.hidden=true;
              const c=document.createElement('canvas');c.width=c.height=512;stage.appendChild(c);
              const g=c.getContext('webgl2',{alpha:false,antialias:false,depth:false,stencil:false,desynchronized:true});
              if(!g)return {accepted:false};
              const a=g.getContextAttributes();
              window.cloud=G98RenderVA12.createMotion(c);
              return {accepted:a.desynchronized===true,attributes:a};
            }""")
            result['chromium']=b.version
            if result['accepted']:
                samples=page.evaluate("""()=>Array.from({length:37},(_,i)=>{
                    cloud.draw(2*Math.PI*i/36);return cloud.read().map(v=>v.slice(0,2))})""")
                check,closure=accuracy(samples,600)
                result.update(positions=sum(v[1] for v in check),closed=closure,screen=[],
                    coordsSHA256=hashlib.sha256(json.dumps(samples,separators=(',',':')).encode()).hexdigest())
                for f in (0,5,20):
                    page.evaluate("""async f=>{cloud.draw(2*Math.PI*f/36);
                       for(let j=0;j<3;j++)await new Promise(requestAnimationFrame)}""",f)
                    png=page.screenshot(type='png')
                    try:item=screen_check(png,600,f)
                    except ValueError as exc:item=dict(frame=f,hits=0,error=str(exc))
                    result['screen'].append(item)
            result['eligible']=result['accepted'] and result['positions']==22200 and result['closed']==600 and all(
                r['hits']==600 and r['outside']==0 for r in result['screen'])
            report[folder]=result
            b.close()
    server.shutdown()
    return report
if __name__=='__main__':print(json.dumps(probe(),indent=2))
