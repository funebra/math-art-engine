"""Integration test for the full, pinned pLabs page in a disposable offline browser context.
Args: archived or updated index.htm, directory with the original JS dependencies, output JSON.
No requests reach a public website. Prepare the browser as in run.py.
"""
import json, sys, hashlib
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
from editor import root, upgrade, src
sys.path.insert(0,str(root))
from run import chrome, ARGS
html=upgrade(Path(sys.argv[1]).read_bytes())
assets=Path(sys.argv[2])
output=Path(sys.argv[3])
base='https://plabsfill.com/engine/geometry98/'
script=root/'native'/'render-va12.js'
record={'build':'va12','page_sha256':hashlib.sha256(html).hexdigest(),
        'painter_sha256':hashlib.sha256(script.read_bytes()).hexdigest(),'offline':True,'assets':{}}
def serve(r):
    url=r.request.url
    if url==base:return r.fulfill(body=html,content_type='text/html; charset=utf-8')
    path=script if url==src else assets/Path(urlparse(url).path).name
    if url==src.replace('va12','va01'):path=root/'native'/'render-va01.js'
    if path.suffix=='.js' and path.is_file() and (path.parent==root/'native' or path.resolve().parent==assets.resolve()):
        data=path.read_bytes()
        record['assets'][path.name]=hashlib.sha256(data).hexdigest()
        return r.fulfill(body=data,content_type='application/javascript; charset=utf-8',headers={'Access-Control-Allow-Origin':'*'})
    r.fulfill(status=404,body='')
def check(name,value):
    print(name,value,flush=True)
    if not value:raise ValueError(name)
    record[name]=value

with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=chrome(),args=ARGS)
    record['chromium']=b.version
    ctx=b.new_context(viewport={'width':1450,'height':1000},service_workers='block')
    ctx.route('**/*',serve)
    pg=ctx.new_page()
    errors=[]
    pg.on('pageerror',lambda e: errors.append(str(e)))
    pg.on('console',lambda msg: print('console',msg.text[:130]) if 'sphere' in msg.text.lower() or 'integrity' in msg.text.lower() else None)
    pg.goto(base)
    ev=pg.evaluate
    for attempt in range(2):
        if attempt:pg.reload()
        print('boot',ev('()=>[document.compatMode,typeof G98RenderVA01,window.FN_RC012_STATUS?.installed,window.o,typeof polygonX,document.getElementById("lgPaint")?.id]'),errors[:3])
        check(['installed','reloaded'][attempt],pg.locator('#lgPaint #g98FrameVA01').is_visible() and pg.locator('#lgPaint input[value="PaintV..X"]').is_visible())
    check('bn0_to_bn600',ev("Array.from({length:601},(_,i)=>document.querySelectorAll('#bn'+i).length===1).every(Boolean)"))
    ev("window.keepBN0=document.getElementById('bn0').outerHTML")
    pg.locator('#g98FrameVA01').click()
    print('default',ev('[g98FrameStatus.textContent,bn3.style.left,bn3.style.top,steps.value,stpEnd.value,scodeX.value,scodeY.value,clor.value,itext.value,G98RenderVA01.stats()]'),errors[:5])
    check('default_sweep',ev("g98FrameStatus.textContent==='67 BN · va12'&&o===0&&isId===67"))
    pg.wait_for_function("document.querySelectorAll('.g98ball').length===67",timeout=12000)
    check('polygon67',ev("""Array.from({length:67},(_,i)=>3*i+3).every(j=>{
      const s=document.getElementById('bn'+j).style;
      return Math.abs(parseFloat(s.left)-polygonX(j,3,120,180,18))<.001&&Math.abs(parseFloat(s.top)-polygonY(j,3,120,240,18))<.001})"""))
    ev("""()=>{steps.value='1';stpStart.value='0';stpEnd.value='599';
    scodeX.value='(256+190*Math.sin(2*Math.PI*(o-1)/600))+"px"';
    scodeY.value='(256-142*Math.sin(4*Math.PI*(o-1)/600))+"px"';
    scodeZ.value='60*cos(6*PI*(o-1)/600)';isId=0; isIndex.length=0;
    window.readBN=()=>Array.from({length:600},(_,j)=>{
      const el=document.getElementById('bn'+(j+1));
      return [parseFloat(el.style.left),parseFloat(el.style.top),Number(el.dataset.z),el.textContent,el.style.color,el.classList.contains('g98ball')];
    })}""")
    pg.locator('#g98FrameVA01').click()
    pg.wait_for_function("document.querySelectorAll('.g98ball').length===600",timeout=12000)
    check('spheres',ev("g98FrameStatus.textContent==='600 BN · va12'&&isId===600&&readBN().filter(p=>p[5]&&p[3]==='☻'&&p[4]==='rgb(25, 180, 12)').length")==600)
    import math
    first=ev('readBN()')
    count=sum(max(abs(x-256-190*math.sin(math.tau*j/600)),abs(y-256+142*math.sin(2*math.tau*j/600)),abs(z-60*math.cos(3*math.tau*j/600)))<=.001 for j,(x,y,z,*_) in enumerate(first))
    check('xyz_pass_count',count if count==600 else False)
    check('frame_keeps_clocks_and_coordinates',ev("""()=>{const before=JSON.stringify(readBN()),clock=[cz,uz,ez,ca,cb].join();
     const r=G98RenderVA12.paintFrame();
     return r.ok&&r.count===600&&isId===1200&&JSON.stringify(readBN())===before&&[cz,uz,ez,ca,cb].join()===clock&&o===0&&xo===0&&yo===0&&zo===600&&sweepOsc===0}"""))
    check('phase_samples',ev("""async()=>{let samples=new Set();for(let j=0;j<20;j++){
     const d=Math.abs(2*uz%360-ez);if(Math.min(d,360-d)>1e-8||Math.abs(turnOsc-Math.sin(uz*Math.PI/180))>1e-9)return false;
     samples.add(uz);await new Promise(r=>setTimeout(r,25))}
     return samples.size>1?samples.size:false}"""))
    check('accelerated_600',ev("G98RenderVA12.stats().fast>=1200&&G98RenderVA12.stats().delegated===0"))
    ev("window.keepVA12=JSON.stringify(readBN())")
    check('rounded_records',ev('''()=>readBN().every(([x,y,z],i)=>isIndex[i+601]===Math.round(y)+','+Math.round(x)+','+z)'''))
    check('synchronous_edit_detected',ev('''()=>{
      bn103.textContent='external';bn103.style.color='red';bn103.dataset.z='-7';
      const r=G98RenderVA12.paintFrame();
      return r.ok&&JSON.stringify(readBN())===keepVA12}'''))
    ev("bn427.style.fontSize='22pt';bn427.style.zIndex='0';bn427.textContent='changed'")
    check('asynchronous_edit_detected',ev('''()=>{
      const r=G98RenderVA12.paintFrame();
      return r.ok&&bn427.style.zIndex==='427'&&bn427.style.fontSize==='14pt'&&JSON.stringify(readBN())===keepVA12}'''))
    open_preview=pg.locator('#g98MotionVA12')
    open_preview.click()
    pane=pg.locator('#g98PreviewVA12')
    check('preview_600',pane.is_visible() and '600 BN' in pane.locator('output').inner_text() and pane.locator('canvas').count()==1)
    pane.get_by_role('button',name='Pause').click()
    check('paused',pane.get_by_role('button',name='Resume').is_visible())
    pane.get_by_role('button',name='Resume').click()
    pane.get_by_role('button',name='Read X/Y/Z').click()
    check('preview_fields','600 BN' in pane.locator('output').inner_text() and 'current fields' in pane.locator('output').inner_text())
    for renderer in ['motion','pixels']:
        pane.get_by_role('combobox',name='Preview renderer').select_option(renderer)
        check('switch_to_'+renderer,pane.locator('canvas').count()==1 and '600 BN' in pane.locator('output').inner_text() and pg.locator('#lgPaint').is_visible())
        pane.get_by_role('button',name='Pause').click()
        check('pause_'+renderer,pane.get_by_role('button',name='Resume').is_visible())
        pane.get_by_role('button',name='Resume').click()
        pane.get_by_role('button',name='600 BN · 1:2').click()
        check('demo_'+renderer,'figure eight' in pane.locator('output').inner_text())
    pane.get_by_role('button',name='Close').click()
    open_preview.click()
    check('reopen_preview',pane.locator('canvas').count()==1)
    pg.keyboard.press('Escape')
    check('preview_cleanup',pane.count()==0 and ev("keepVA12===JSON.stringify(readBN())&&document.querySelectorAll('#g98MotionVA12').length===1"))
    check('webgl_600_xyz',ev('''()=>{
      const c=document.createElement('canvas');c.width=c.height=512;
      const v=G98RenderVA12.createMotion(c);v.draw(0);
      const points=v.read();v.destroy();
      return points.length===600&&points.every(([x,y,z],i)=>{
        const a=2*Math.PI*i/600;
        return Math.max(Math.abs(x-256-190*Math.sin(a)),Math.abs(y-256+142*Math.sin(2*a)),Math.abs(z-60*Math.cos(3*a)))<=.001
      })}'''))
    check('pixels_600_xyz',ev('''()=>{
      const c=document.createElement('canvas');c.width=c.height=512;
      const v=G98RenderVA12.createPixels(c);v.draw(0);
      const points=v.read();v.destroy();
      return points.length===600&&points.every(([x,y,z],i)=>{
        const a=2*Math.PI*i/600;
        return Math.max(Math.abs(x-256-190*Math.sin(a)),Math.abs(y-256+142*Math.sin(2*a)),Math.abs(z-60*Math.cos(3*a)))<=.001
      })}'''))
    check('pixel_clipping_and_clear',ev('''()=>{
      const c=document.createElement('canvas');c.width=c.height=9;
      const fields=['1','0','0','phase','phase',''];
      const view=G98RenderVA12.createPixels(c,{fields,rgb:[1,0,0]});
      const ink=()=>{const a=c.getContext('2d').getImageData(0,0,9,9).data;let k=0;
        for(let i=0;i<a.length;i+=4){if(a[i]!=255||a[i+3]!=255||a[i+1]!=a[i+2])return -1;if(a[i+1]===0)k++}
        return k};
      const counts=[0,5,8,19,-2,4].map(f=>{view.draw(f);return ink()});
      view.destroy();return counts.join()==='4,9,4,0,0,9';
    }'''))
    check('sensor_hook',ev("""()=>{let checks=0;const old=window.g98BeforeBNPaint;
     window.g98BeforeBNPaint=()=>{if(xo===o&&yo===2*o&&zo===3*o&&Math.abs(sweepOsc-Math.sin(2*Math.PI*(o-1)/600))<1e-10)checks++;return 60*Math.cos(6*Math.PI*(o-1)/600)};
     const r=G98RenderVA12.paintFrame();window.g98BeforeBNPaint=old;return r.ok&&checks===600}"""))
    ev("""()=>{steps.value='103'; stpEnd.value='0';itext.value='"X"';window.pre=isId}""")
    pg.locator('#lgPaint input[value="PaintV..X"]').click()
    pg.wait_for_function("o===0&&isId===window.pre+1",timeout=3000)
    second=ev('readBN()')
    check('bn103_only',second[102][3]=='X' and all(first[j]==second[j] for j in range(600) if j!=102))
    check('other_points_unchanged',sum(first[j]==second[j] for j in range(600)))
    check('bn0_unchanged',ev("keepBN0===document.getElementById('bn0').outerHTML"))
    ev("""()=>{scodeX.value='(o===103 ? 222 : 0)+"px"';window.beforeFallback=G98RenderVA01.stats().fallback}""")
    check('unsupported_frame_refused',ev("!G98RenderVA12.paintFrame().ok&&o===0"))
    pg.locator('#lgPaint input[value="PaintV..X"]').click()
    pg.wait_for_function("o===0&&bn103.style.left==='222px'",timeout=3000)
    check('fallback',ev("G98RenderVA01.stats().fallback>beforeFallback"))
    check('overrun_refused',ev("""()=>{steps.value='1';stpEnd.value='600';scodeX.value='o';return !G98RenderVA12.paintFrame().ok&&o===0}"""))
    check('panel_visible',pg.locator('#lgPaint').is_visible() and pg.locator('#lgPaint #g98FrameVA01').is_visible())
    print('page errors',errors[:10])
    check('no_uncaught_errors',not errors)
    ctx.close()
    b.close()
    output.write_text(json.dumps(record,indent=2)+'\n')
