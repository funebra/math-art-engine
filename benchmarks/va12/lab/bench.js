// FUNEBRA Engine Benchmark va12. Fixed inputs only, on a private loopback origin.
(() => {
  'use strict';
  const stage = document.querySelector('#stage');
  const radians = f => Math.PI * 2 * f / 36;
  const raf = () => new Promise(resolve => requestAnimationFrame(resolve));
  async function settle(){await raf();await raf();await raf()}
  async function load(url){
    const tag = document.createElement('script');
    const complete = new Promise((ok,fail)=>{tag.onload=ok;tag.onerror=()=>fail(Error(url))});
    tag.src=url; document.head.appendChild(tag); await complete;
  }

  // The expressions and DOM are the fixture. The mvx paint functions are source excerpts.
  async function funebra(name,n) {
    const isG98=name!=='atari',preview=['motion','basegl','pixels'].includes(name);
    const previous=['baseline','basegl'].includes(name);
    const nodes=Array.from({length:n},(_,i)=>{
      const dot=document.createElement('div'); dot.id='bn'+(i+1);dot.className='bn';if(preview)dot.hidden=true;stage.appendChild(dot);return dot;
    });
    function field(id,value,kind='text'){
      const input=document.createElement('input'); input.id=id;input.type=kind;input.value=String(value);
      input.hidden=true; document.body.appendChild(input);return input;
    }
    const a='(2*Math.PI*(o-1)/pointCount)';
    field('eLoop','', 'checkbox');field('chk','', 'checkbox').checked=true;
    field('steps',1);field('stpStart',0);field('stpEnd',n-1);field('xtimer',1);
    field('scodeX','(256+190*Math.sin('+a+'+phase))+"px"');
    field('scodeY','(256+142*Math.sin(2*phase-2*'+a+'))+"px"');
    const z=field('scodeZ','');field('clor','"rgb(0,0,0)"');field('itext','""');
    for(const id of ['oo','scodeZStatus']){
      const el=document.createElement('span');el.hidden=true;el.id=id;document.body.appendChild(el);
    }
    Object.assign(window,{phase:0,pointCount:n,isIndex:[],o:0,x:0,y:0,i:600,iCount:0,ob:0,isId:0,
                           u:0,iu:600,zx:0,deg2radians:Math.PI/180});
    await load('/native/'+(isG98?'geometry98':'atari')+'.js.txt');
    if(isG98){
      await load('/native/render-va01.js');
      if(!window.G98RenderVA01)throw Error('va01 failed to initialize');
    }
    if(isG98)await load('/native/render-'+(previous?'va11':'va12')+'.js');
    const api=previous?window.G98RenderVA11:window.G98RenderVA12;
    if(isG98&&!api)throw Error('Renderer failed to initialize');
    if(preview){
      const c=document.createElement('canvas');c.width=c.height=512;stage.appendChild(c);
      const make=()=>name==='pixels'?api.createPixels(c):api.createMotion(c);
      const motion=make();
      if(motion.count!==n)throw Error('Wrong point count');
      const read=()=>motion.read().map(v=>v.slice(0,2));
      return {draw:motion.draw,read,version:api.version+(name==='pixels'?' · Canvas 2D':' · WebGL 2'),stats:motion.stats,rendererInfo:motion.renderer,
        xyz:()=>{z.value='60*Math.cos(3*'+a+')';motion.destroy();const cloud=make();cloud.draw(0);const xyz=cloud.read();cloud.destroy();return xyz}};
    }
    const nativeTimer=window.setTimeout;
    let pending;
    function enqueue(job) {
      if(job!=='mvx()'||pending) throw Error('Unexpected queued paint');
      pending=true; return 1;
    }
    function draw(phi) {
      window.phase=phi; window.isId=0; window.isIndex.length=0;
      if(isG98){
        const report=api.paintFrame();
        if(!report.ok||report.count!==n||window.isId!==n||window.o!==0)throw Error('Incomplete frame');
        return;
      }
      // Replace the intentional wait, retaining all original steps and the final reset.
      window.setTimeout=enqueue;
      let calls=0;
      try{
        do {
          pending=false;window.mvx();
          if(++calls>n+1) throw Error('Paint overrun');
        } while(pending);
      } finally {window.setTimeout=nativeTimer}
      if(calls!==n+1 || window.o!==0 || window.isId!==n)throw Error('Incomplete sweep');
    }
    const read=()=>nodes.map(d=>[parseFloat(d.style.left),parseFloat(d.style.top)]);
    async function nativeSweep(){
      // Single supplemental observation with the original requested waits.
      window.phase=0; window.isId=0; window.isIndex.length=0;
      const start=performance.now();window.mvx();
      while(window.o!==0) {if(performance.now()-start>20000)throw Error('Native sweep timeout');await raf()}
      if(window.isId!==n)throw Error('Incomplete native sweep');
      return {elapsedMs:performance.now()-start,points:n,delayMs:isG98?100:1};
    }
    return {draw,read,nativeSweep,version:isG98?api.version+' · editable BN':'va12 mvx',
      xyz:isG98?()=>{z.value='60*Math.cos(3*'+a+')'; draw(0);return nodes.map((d,i)=>[...readOne(d),Number(d.dataset.z)])}:null};
    function readOne(d){return [parseFloat(d.style.left),parseFloat(d.style.top)]}
  }

  async function p5scene(n){
    await load('/node_modules/p5/lib/p5.min.js');
    const p=await new Promise(ok=>new window.p5(s=>{
      s.setup=()=>{s.pixelDensity(1);s.createCanvas(512,512);s.noLoop();s.stroke(0);s.strokeWeight(3);ok(s)};
      s.draw=()=>{};
    },stage));
    const vectors=Array.from({length:n},()=>p.createVector());
    function draw(phi) {
      p.background(255);
      for(let j=0;j<n;j++){
        const a=p.TWO_PI*j/n, v=vectors[j];
        v.set(256+190*p.sin(a+phi),256+142*p.sin(2*phi-2*a),0);p.point(v.x,v.y);
      }
    }
    return {draw,read:()=>vectors.map(v=>[v.x,v.y]),version:p.VERSION||window.p5.VERSION,
      xyz:()=>{draw(0);return vectors.map((v,j)=>{v.z=60*p.cos(3*p.TWO_PI*j/n);return v.array()})}};
  }

  async function threeScene(n){
    const T=await import('/node_modules/three/build/three.module.js');
    const renderer=new T.WebGLRenderer({antialias:false});renderer.setSize(512,512);renderer.setClearColor(0xffffff);
    stage.appendChild(renderer.domElement);
    const gl=renderer.getContext(), dbg=gl.getExtension('WEBGL_debug_renderer_info');
    const rendererInfo=dbg?gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER);
    const camera=new T.OrthographicCamera(0,512,0,512,0.1,1000);camera.position.z=250;
    const scene=new T.Scene(), geom=new T.BufferGeometry();
    const data=new T.BufferAttribute(new Float32Array(3*n),3).setUsage(T.DynamicDrawUsage);
    geom.setAttribute('position',data);
    const dots=new T.Points(geom,new T.PointsMaterial({color:0,size:3,sizeAttenuation:false}));
    dots.frustumCulled=false;scene.add(dots);
    function draw(phi){
      for(let j=0;j<n;j++){
        const a=2*Math.PI*j/n;
        data.setXYZ(j,256+190*Math.sin(a+phi),256+142*Math.sin(2*phi-2*a),0);
      }
      data.needsUpdate=true;renderer.render(scene,camera);
      if(renderer.info.render.points!==n||gl.isContextLost())throw Error('WebGL draw incomplete');
    }
    const read=()=>Array.from({length:n},(_,j)=>[data.getX(j),data.getY(j)]);
    return {draw,read,rendererInfo,version:'r'+T.REVISION,xyz:()=>{
      draw(0);return read().map((p,j)=>{data.setZ(j,60*Math.cos(6*Math.PI*j/n));return [...p,data.getZ(j)]});
    }};
  }

  async function geoScene(n){
    await load('/.cache/GeoGebra/deployggb.js');
    stage.style.cssText='position:absolute;left:-1px;top:-1px';
    const g=await new Promise((resolve,reject)=>{
      const timer=setTimeout(()=>reject(Error('GeoGebra applet timeout')),45000);
      const applet=new GGBApplet({width:515,height:515,disableAutoScale:true,scale:1,appName:'classic',perspective:'G',language:'en',
        showToolBar:false,showAlgebraInput:false,showMenuBar:false,enableRightClick:false,borderColor:'#ffffff',
        appletOnLoad:api=>{clearTimeout(timer);resolve(api)}},true);
      applet.setHTML5Codebase(location.origin+'/.cache/GeoGebra/HTML5/5.0/web3d/',true);
      applet.inject('stage');
    });
    g.setPerspective('G'); await settle();
    g.setCoordSystem(0,512,0,512);g.setAxesVisible(false,false);g.setGridVisible(false);
    const names=Array.from({length:n},(_,i)=>'P_{'+(i+1)+'}');
    function command(j,withZ){
      const a='(2*pi*'+j+'/'+n+')';
      return '(256+190 sin('+a+'+k),256-142 sin(2*k-2*'+a+')'+(withZ?',60 cos(3*'+a+')':'')+')';
    }
    g.setRepaintingActive(false);
    if(!g.evalCommand('k=0\n'+names.map((q,j)=>q+'='+command(j,false)).join('\n')))throw Error('GeoGebra construction failed');
    for(const q of names){g.setLabelVisible(q,false);g.setColor(q,0,0,0);g.setPointSize(q,1)}
    g.setRepaintingActive(true);await settle();
    const view=JSON.parse(g.getViewProperties(1));
    const box=[...stage.querySelectorAll("canvas")].map(e=>e.getBoundingClientRect()).find(r=>r.width>400);
    if (!box || Math.abs(box.x)>1 || Math.abs(box.y)>1 || Math.abs(box.width-512)>2 || Math.abs(box.height-512)>2) throw Error("GeoGebra canvas alignment");
    if(g.getAllObjectNames('point').length!==n || Math.abs(view.width-512)>2 || Math.abs(view.height-512)>2)
      throw Error('GeoGebra view mismatch '+JSON.stringify(view));
    function draw(phi){g.setValue('k',phi)}
    const read=()=>names.map(q=>[g.getXcoord(q),512-g.getYcoord(q)]);
    return {draw,read,view,version:g.getVersion(),xyz:()=>{
      draw(0);
      const z=names.map((_,j)=>'Z_{'+(j+1)+'}');
      if(!g.evalCommand(z.map((q,j)=>q+'='+command(j,true)).join('\n')))throw Error('GeoGebra 3D failed');
      return z.map(q=>[g.getXcoord(q),512-g.getYcoord(q),g.getZcoord(q)]);
    }};
  }

  let scene;
  window.setupTest=async ({engine,n})=>{
    if(![36,201,600].includes(n))throw Error('Unknown point count');
    const factories={basegl:()=>funebra('basegl',n),pixels:()=>funebra('pixels',n),motion:()=>funebra('motion',n),baseline:()=>funebra('baseline',n),geometry98:()=>funebra('geometry98',n),atari:()=>funebra('atari',n),
      p5:()=>p5scene(n),three:()=>threeScene(n),geogebra:()=>geoScene(n)};
    if(!Object.hasOwn(factories,engine))throw Error('Unknown adapter');
    scene=await factories[engine]();scene.draw(0);await settle();
    return {version:scene.version,renderer:scene.rendererInfo,view:scene.view};
  };
  window.timed=async ({warm,frames})=>{
    const report=[];
    for(let i=-warm;i<0;i++){await raf();scene.draw(radians(i))}
    let t0=await raf();
    for(let i=0;i<frames;i++){
      const before=performance.now();scene.draw(radians(i%36));const dt=performance.now()-before;
      const t1=await raf();
      report.push([+(t1-t0).toFixed(4),+dt.toFixed(4)]);
      t0=t1;
    }
    return report;
  };
  window.positions=()=>Array.from({length:37},(_,i)=>{scene.draw(radians(i));return scene.read()});
  window.showFrame=async f=>{scene.draw(radians(f));await settle()};
  window.readXYZ=()=>scene.xyz?scene.xyz():null;
  window.motionStats=()=>scene.stats();
  window.checkDelay=()=>scene.nativeSweep();
})();
