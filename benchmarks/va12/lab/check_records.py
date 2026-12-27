"""Confirm the rounded legacy isIndex records against va01 and va11 outside timing trials."""
import json,sys,threading,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from run import chrome,ARGS,Server,ThreadingHTTPServer,sync_playwright
srv=ThreadingHTTPServer(('127.0.0.1',0),Server)
threading.Thread(target=srv.serve_forever,daemon=True).start()
origin='http://127.0.0.1:%s'%srv.server_port
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=chrome(),args=ARGS)
    ctx=b.new_context(viewport={'width':512,'height':512},device_scale_factor=1,locale='en-US',service_workers='block')
    ctx.route('**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort())
    page=ctx.new_page()
    page.goto(origin+'/lab/scene.html')
    page.evaluate("setupTest({engine:'geometry98',n:600})")
    page.add_script_tag(url=origin+'/native/render-va11.js')
    result=page.evaluate("""()=>{
      const rows=[];
      const run=api=>{
        window.isId=window.iCount=0;window.isIndex.length=0;
        const t=api.paintFrame();
        if(!t.ok||t.count!==600||isId!==600||o!==0)throw Error('Incomplete sweep');
        return [isIndex.slice(1),[iCount,rad,costheta,sintheta,m,i,ob,iu,x,y,zx,u]];
      };
      for(let f=0;f<=37;f++){
        window.phase=Math.PI*2*f/36;
        if(f===37){
          scodeX.value='(o-300+0.49999999)+"px"';
          scodeY.value='(1.50000001-o)+"px"';
          scodeZ.value='60*Math.cos(2*Math.PI*o/600)';
        }
        const a=run(G98RenderVA01),prev=run(G98RenderVA11),b=run(G98RenderVA12);
        if(JSON.stringify(a)!==JSON.stringify(b)||JSON.stringify(prev)!==JSON.stringify(b))throw Error('Legacy state changed at phase '+f);
        rows.push(b[0]);
      }
      if(G98RenderVA12.stats().delegated!==0||G98RenderVA11.stats().delegated!==0)throw Error('Unexpected fallback');
      return rows;
    }""")
    record=dict(chromium=b.version,phase_records=sum(map(len,result[:37])),half_pixel_cases=len(result[37]),
        matched=['va01','va11','va12'],legacy_state_equal=True,records_sha256=hashlib.sha256(json.dumps(result,separators=(',',':')).encode()).hexdigest())
    print(json.dumps(record,indent=2))
    ctx.close()
    b.close()
srv.shutdown()
