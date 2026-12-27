"""Follow-up to the standard balanced tests. Only the va12 WebGL context hint changes.

Run from the benchmark root. The static server serves a documented alternative
initialization of the WebGL context for the motion case only. The painter, other
three cases, timing loop, Williams order, per-case browser settings and score are
the exact same files as in the main balanced runs. The follow-up stays separate.
"""
from pathlib import Path
import sys,json
import paired
from run import ROOT,check_file
fixture=ROOT/'lab'/'bench.js'
check_file(fixture,'789601f571258b7e8cfefc2f4e0007311ea241019f5a4012e236a91f5f2c95ab')
source=fixture.read_text()
marker='      const motion=make();'
if source.count(marker)!=1:raise ValueError('fixture changed')
context="""      if(name==='motion'){
        const gl=c.getContext('webgl2',{alpha:false,antialias:false,depth:false,stencil:false,desynchronized:true});
        if(!gl||gl.getContextAttributes().desynchronized!==true)throw Error('Low latency unavailable');
      }
"""
variant=source.replace(marker,context+marker).replace("version:api.version+(name==='pixels'?", "version:api.version+(name==='motion'?' low latency':'')+(name==='pixels'?").encode()
class LatencyServer(paired.Server):
    def do_GET(self):
        if self.path!='/lab/bench.js':return super().do_GET()
        self.send_response(200)
        self.send_header('Content-type','text/javascript; charset=utf-8')
        self.send_header('Content-length',str(len(variant)))
        self.end_headers()
        self.wfile.write(variant)
if __name__=='__main__':
    out=Path(sys.argv[1])
    if '--check' not in sys.argv:
        paired.Server=LatencyServer
        paired.collect(out)
    info=json.loads((out/'observations.json').read_text())
    for item in info['cases']:
        if ('low latency' in item['version'])!=(item['engine']=='motion'):raise ValueError('context setting')
    result=paired.score(out)
    if '--check' in sys.argv:
        if result!=json.loads((out/'scores.json').read_text()):raise ValueError('score mismatch')
    else:(out/'scores.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(result))
