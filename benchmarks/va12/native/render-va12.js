/* FUNEBRA™ Geometry98 va12 · pLabs Entertainment · 27 Dec 2026
   Three views of the same BN expressions. Requires the original pool and va01.
   No scene data, clocks, preferences or browser storage are replaced. */
(() => {
  'use strict';
  function install(){
    const w=window, doc=document, old=w.G98RenderVA01;
    if(!old||w.G98RenderVA12)return;
    const by=id=>doc.getElementById(id);
    const fields='steps stpStart stpEnd scodeX scodeY scodeZ clor itext chk oo eLoop scodeZStatus'.split(' ');
    const f=Object.fromEntries(fields.map(k=>[k,by(k)]));
    if(fields.some(k=>!f[k]))return;
    const ops=new Set('sin cos tan asin acos atan atan2 sinh cosh tanh exp log log2 log10 pow sqrt cbrt min max sign abs ceil floor round trunc hypot'.split(' '));
    const globals=new Set('ca cb cz uz ez phase pointCount turnOsc'.split(' '));
    const helpers=new Set('polygonX polygonY starX starY heart2D_x heart2D_y'.split(' '));
    const consts=doc.createElement('span').style;
    const bad=()=>{throw new Error('Use PaintV..X for this construction.')};
    // Compile a limited arithmetic grammar to closures. Only plain numbers, named
    // variables and the functions above are accepted. Never evaluate script text.
    function expression(input,unit,env){
      let src=input.trim();
      if(src.length>1200||/\+\+|--|\/\/|\/\*/.test(src))bad();
      if(unit)src=src.replace(/\+\s*(?:"px"|'px')$/,'').trim();
      const tokens=[],rx=/\s*((?:0|[1-9]\d*)(?:\.\d*)?(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?|(?:Math\.)?[a-zA-Z_]\w*|[-+*/%(),])/y;
      let j=0,i=0;
      while(j<src.length){
        rx.lastIndex=j;
        const m=rx.exec(src);
        if(!m||tokens.length>250)bad();
        tokens.push(m[1]);j=rx.lastIndex;
      }
      const take=t=>{if(tokens[i++]!==t)bad()};
      // Only pure arithmetic subexpressions of the BN index and constants can
      // be lifted out of a sweep. Preserve operator order and double precision.
      const fixed=fn=>Object.assign(fn,{fixed:true});
      function lift(fn,...operands){
        if(!operands.every(op=>op.fixed))return fn;
        const table=new Float64Array(env.n*env.stride+1);
        for(let o=env.stride;o<table.length;o+=env.stride)table[o]=fn(o);
        return fixed(o=>table[o]);
      }
      function atom(){
        const t=tokens[i++];if(!t)bad();
        if(t==='('){const v=sum();take(')');return v}
        if(t==='-'||t==='+'){const v=atom();return lift(t==='-'?o=>-v(o):o=>+v(o),v)}
        if(/^[.0-9]/.test(t)){const n=Number(t);return fixed(()=>n)}
        if(t==='o')return fixed(o=>o);
        if(t==='ob'||t==='u'||t==='xo')return o=>o/env.stride;
        if(t==='iu'||t==='zo')return o=>3*(o/env.stride);
        if(t==='zx'||t==='yo')return o=>2*(o/env.stride);
        if(t==='sweepDeg')return o=>360*(o/env.stride-1)/env.n;
        if(t==='sweepOsc')return o=>{const a=360*(o/env.stride-1)/env.n;return a===180?0:Math.sin(a*Math.PI/180)};
        if(globals.has(t)){env.vars.add(t);return t==='pointCount'?fixed(()=>env.n):()=>env[t]}
        const key=t.replace(/^Math\./,'');
        if(key==='PI'||key==='E'){const n=Math[key];return fixed(()=>n)}
        if(!ops.has(key)&&!helpers.has(t))bad();
        const fn=helpers.has(t)?w[t]:Math[key];if(typeof fn!=='function')bad();
        take('(');const args=[sum()];while(tokens[i]===','){i++;args.push(sum())}take(')');
        const [a,b]=args;
        const invoke=args.length===1?o=>fn(a(o)):args.length===2?o=>fn(a(o),b(o)):o=>fn(...args.map(arg=>arg(o)));
        return helpers.has(t)?invoke:lift(invoke,...args);
      }
      function term(){
        let v=atom();
        while(['*','/','%'].includes(tokens[i])){
          const op=tokens[i++],a=v,b=atom();
          v=lift(op==='*'?o=>a(o)*b(o):op==='/'?o=>a(o)/b(o):o=>a(o)%b(o),a,b);
        }
        return v;
      }
      function sum(){
        let v=term();
        while(tokens[i]==='+'||tokens[i]==='-'){
          const op=tokens[i++],a=v,b=term();
          v=lift(op==='+'?o=>a(o)+b(o):o=>a(o)-b(o),a,b);
        }
        return v;
      }
      const result=sum();if(i!==tokens.length)bad();return result;
    }
    function plan(v,brush){
      if(!v.slice(0,3).every(t=>/^(?:0|[1-9]\d{0,3})$/.test(t)))bad();
      const step=Number(v[0]),stride=step+Number(v[1]),limit=Math.floor(Number(v[2])/step);
      const n=Math.floor(limit/stride)+1;
      if(step<1||limit>600||n*stride>600||!Number.isInteger(n)||n<1)bad();
      const env={n,stride,vars:new Set()};
      const y=expression(v[4],true,env),x=expression(v[3],true,env),z=v[5].trim()?expression(v[5],false,env):null;
      let letter='',color='';
      if(brush){
        const m=/^"([^"\\&<>\r\n]*)"$|^'([^'\\&<>\r\n]*)'$/.exec(v[7].trim());
        const raw=v[6].trim().replace(/^["']|["']$/g,'');
        if(!m||!CSS.supports('color',raw))bad();
        consts.color=raw;color=consts.color;letter=m[1]??m[2];
      }
      const nodes=Array.from({length:n},(_,k)=>by('bn'+(k+1)*stride));
      if(nodes.some(p=>!p))bad();
      return {env,n,step,stride,limit,nodes,x,y,z,color,letter,coords:new Float64Array(3*n)};
    }
    // Compute a complete sweep into scratch memory before mutating a single BN.
    // Re-evaluate the X and Y expressions for every point at every phase.
    function sample(p,phi){
      const {env,n,stride,coords,x,y,z}=p;
      for(const v of env.vars){
        const t=v==='phase'?phi:v==='pointCount'?n:w[v];
        if(!Number.isFinite(t))return false;
        env[v]=t;
      }
      for(let j=0,o=stride;j<3*n;j+=3,o+=stride){
        const b=y(o),a=x(o),c=z?z(o):0;
        if(!Number.isFinite(a)||!Number.isFinite(b)||!Number.isFinite(c)||Math.max(Math.abs(a),Math.abs(b),Math.abs(c))>3.4028234e38)return false;
        coords[j]=a;coords[j+1]=b;coords[j+2]=c;
      }
      return true;
    }
    const settings=()=>fields.slice(0,8).map(k=>f[k].value);
    let active=null, key=null, busy=false, fast=0, delegated=0, sweeps=0;
    // External edits invalidate the brush cache, including same-task edits.
    // Disconnect for our synchronous writes so they do not generate records.
    const watch=new MutationObserver(()=>{if(active)active.clean=false});
    const config={subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:['class','style','id','data-z']};
    function delegate(){watch.disconnect();delegated++;key=active=null;return old.paintFrame()}
    // The editor stores rounded pixel records. Only the half-integer boundary
    // can change when Chromium serializes a position inside this 1024 px range.
    // Preserve the exact old CSS readback for boundaries and larger coordinates.
    function record(v,style,k){
      const r=Math.round(v);
      return Math.abs(v)<=1024&&Math.abs(v-r)<0.48?r:Math.round(Number(style[k].slice(0,-2)));
    }
    function frame(){
      if(busy)return {ok:false,reason:'Wait for the current sweep.'};
      if(w.o!==0||w.ob!==0||w.u!==0||w.zx!==0||!f.chk.checked||w.g98BeforeBNPaint||!f.scodeX.isConnected)return delegate();
      const v=settings();
      if(!key||key.some((t,j)=>t!==v[j])||!active||active.nodes.some((el,j)=>!el.isConnected||el.id!=='bn'+(j+1)*active.stride)){
        try{
          watch.disconnect();active=plan(v,true);key=v;
          const parent=active.nodes[0].parentNode;
          active.root=parent&&active.nodes.every(el=>el.parentNode===parent)?parent:null;
          active.styles=active.nodes.map(el=>el.style);
        }catch{return delegate()}
      }
      const p=active,{n,stride,step,nodes,coords,letter,color}=p;
      if(p.env.vars.has('pointCount')&&w.pointCount!==n)return delegate();
      if(!sample(p,w.phase))return delegate();
      const stable=p.clean&&!watch.takeRecords().length&&p.root&&p.root===nodes[0].parentNode&&p.brush===w.g98BallPaint;
      watch.disconnect();p.clean=false;
      busy=true;
      try{
        const records=w.isIndex,first=w.isId,deg=w.deg2radians;
        let acc=w.iCount,lx=w.x,ly=w.y,rad,co,si;
        let reuse=!!(w.g98BallPaint&&p.painter===w.g98BallPaint&&letter&&doc.getElementsByClassName('g98ball').length===n);
        for(let j=0,k=0;j<n;j++,k+=3){
          const el=nodes[j],style=p.styles[j];
          if(!stable){
            const label=el.childElementCount||el.textContent!==letter;
            if(label)el.textContent=letter;
            if(style.zIndex!==String((j+1)*stride))style.zIndex=String((j+1)*stride);
            if(style.fontSize!=='14pt')style.fontSize='14pt';
            if(reuse&&(label||style.color!==color||!el.classList.contains('g98ball')||style.getPropertyValue('--g98ball')!==p.textures[j]))reuse=false;
            if(style.color!==color)style.color=color;
          }
          style.top=coords[k+1]+'px';style.left=coords[k]+'px';
          if(p.z){const z=String(coords[k+2]);if(el.dataset.z!==z)el.dataset.z=z}
          else if(!stable&&el.hasAttribute('data-z'))delete el.dataset.z;
          const yy=record(coords[k+1],style,'top'),xx=record(coords[k],style,'left');
          records[first+j+1]=yy+','+xx+','+(p.z?coords[k+2]:xx);
          acc+=3.1415;rad=acc*deg;co=Math.cos(rad);si=Math.sin(rad);lx+=co;ly+=si;
        }
        // All layout writes precede the optional sphere texture pass.
        if(w.g98BallPaint&&!reuse){
          for(let j=0;j<n;j++)w.g98BallPaint(nodes[j],j===0,true);
          p.painter=w.g98BallPaint;
          p.textures=nodes.map(el=>el.style.getPropertyValue('--g98ball'));
          if(p.textures.some(t=>!t))p.painter=null;
        }
        w.m=nodes[n-1].id;w.isId=first+n;w.iCount=acc;w.rad=rad;w.costheta=co;w.sintheta=si;
        f.eLoop.checked=true;f.oo.textContent=String(n*stride);f.scodeZStatus.textContent='';w.status=lx;
        w.x=0;w.y=0;w.i=600;w.iu=600;
        p.brush=w.g98BallPaint;
        p.clean=!!p.root&&(!p.brush||p.painter===p.brush)&&nodes.every(el=>el.parentNode===p.root);
        if(p.clean)watch.observe(p.root,config);
        fast+=n;sweeps++;
        return {ok:true,count:n};
      }finally{busy=false}
    }
    // One retained WebGL2 point buffer. BN identities still come from the editor.
    // The preview has no per-point DOM writes and never changes the editable scene.
    function motion(canvas,options={}){
      const p=plan(options.fields||settings(),false),n=p.n;
      const gl=canvas.getContext('webgl2',{alpha:false,antialias:false,depth:false,stencil:false});
      if(!gl)throw Error('WebGL 2 unavailable. Use Paint frame.');
      const diameter=Number(options.diameter??3),rgb=options.rgb||[0,0,0];
      if(!(diameter>0&&diameter<=256)||rgb.length!==3||!rgb.every(Number.isFinite))bad();
      const prog=gl.createProgram();
      function attach(type,source){
        const s=gl.createShader(type);
        gl.shaderSource(s,source);gl.compileShader(s);
        if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)){const msg=gl.getShaderInfoLog(s);gl.deleteShader(s);throw Error(msg)}
        gl.attachShader(prog,s);gl.deleteShader(s);
      }
      attach(gl.VERTEX_SHADER,'#version 300 es\nlayout(location=0) in vec3 point;uniform vec2 size;uniform float diam;void main(){gl_Position=vec4(2.0*point.x/size.x-1.0,1.0-2.0*point.y/size.y,0.,1.);gl_PointSize=diam;}');
      attach(gl.FRAGMENT_SHADER,'#version 300 es\nprecision highp float;uniform vec3 ink;out vec4 frag;void main(){frag=vec4(ink,1.);}');
      gl.linkProgram(prog);
      if(!gl.getProgramParameter(prog,gl.LINK_STATUS)){gl.deleteProgram(prog);throw Error('WebGL program unavailable.')}
      const ab=gl.ARRAY_BUFFER,buf=gl.createBuffer(),stream=new Float32Array(3*n);
      // Narrow only at the upload boundary. No second 600-point copy.
      p.coords=stream;
      gl.disable(gl.DITHER);
      const debug=gl.getExtension('WEBGL_debug_renderer_info');
      const renderer=gl.getParameter(debug?debug.UNMASKED_RENDERER_WEBGL:gl.RENDERER);
      gl.useProgram(prog);
      gl.uniform2f(gl.getUniformLocation(prog,'size'),canvas.width,canvas.height);
      gl.uniform1f(gl.getUniformLocation(prog,'diam'),diameter);
      gl.uniform3fv(gl.getUniformLocation(prog,'ink'),rgb);
      gl.viewport(0,0,canvas.width,canvas.height);
      gl.bindBuffer(ab,buf);gl.bufferData(ab,stream.byteLength,gl.DYNAMIC_DRAW);
      gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.FLOAT,false,0,0);
      gl.clearColor(1,1,1,1);
      let disposed=false,draws=0;
      function draw(phi){
        if(disposed||gl.isContextLost())throw Error('Preview stopped.');
        if(!sample(p,phi))throw Error('Non-finite BN coordinate.');
        gl.bufferSubData(ab,0,stream);
        gl.clear(gl.COLOR_BUFFER_BIT);gl.drawArrays(gl.POINTS,0,n);draws++;
      }
      function read(){
        if(disposed||!draws||gl.isContextLost())throw Error('No current point buffer.');
        const actual=new Float32Array(stream.length);
        gl.getBufferSubData(ab,0,actual);
        if(gl.getError()!==gl.NO_ERROR)throw Error('WebGL readback failed.');
        return Array.from({length:n},(_,i)=>[actual[3*i],actual[3*i+1],actual[3*i+2]]);
      }
      function destroy(){
        if(disposed)return;disposed=true;
        gl.disableVertexAttribArray(0);gl.deleteBuffer(buf);gl.deleteProgram(prog);
      }
      return Object.freeze({draw,read,destroy,count:n,renderer,stats:()=>({draws,points:n*draws})});
    }
    // Keep a single opaque raster and upload the union of the last and
    // current ink bounds. Coordinates remain doubles until rasterization.
    function pixels(canvas,options={}){
      const p=plan(options.fields||settings(),false),n=p.n;
      const width=canvas.width,height=canvas.height;
      const rgb=options.rgb||[0,0,0],diam=Number(options.diameter??3);
      if(!(diam>0&&diam<=256)||rgb.length!==3||!rgb.every(Number.isFinite))bad();
      const ctx=canvas.getContext('2d',{alpha:false,willReadFrequently:true});
      if(!ctx)throw Error('Canvas 2D unavailable. Use Paint frame.');
      const image=ctx.createImageData(width,height),words=new Uint32Array(image.data.buffer);
      const rgba=new Uint8ClampedArray([255*rgb[0],255*rgb[1],255*rgb[2],255]);
      const ink=new Uint32Array(rgba.buffer)[0],d=Math.max(1,Math.round(diam)),half=d/2;
      let left=0,top=0,right=width,bottom=height,draws=0,disposed=false;
      function draw(phi){
        if(disposed||canvas.width!==width||canvas.height!==height)throw Error('Preview stopped.');
        if(!sample(p,phi))throw Error('Non-finite BN coordinate.');
        const a=p.coords;
        if(top<bottom)words.fill(0xffffffff,top*width,bottom*width);
        let x0=width,y0=height,x1=0,y1=0;
        for(let k=0;k<3*n;k+=3){
          const x=Math.round(a[k]-half),y=Math.round(a[k+1]-half);
          if(x>=width||y>=height||x+d<=0||y+d<=0)continue;
          const l=Math.max(0,x),r=Math.min(width,x+d),t=Math.max(0,y),b=Math.min(height,y+d);
          x0=Math.min(x0,l);y0=Math.min(y0,t);x1=Math.max(x1,r);y1=Math.max(y1,b);
          if(d===3&&x===l&&y===t&&x+3===r&&y+3===b){
            let j=y*width+x;
            words[j]=words[j+1]=words[j+2]=ink;j+=width;
            words[j]=words[j+1]=words[j+2]=ink;j+=width;
            words[j]=words[j+1]=words[j+2]=ink;
          }else for(let j=t;j<b;j++)words.fill(ink,j*width+l,j*width+r);
        }
        const l=Math.min(left,x0),t=Math.min(top,y0),r=Math.max(right,x1),b=Math.max(bottom,y1);
        if(l<r&&t<b)ctx.putImageData(image,0,0,l,t,r-l,b-t);
        left=x0;top=y0;right=x1;bottom=y1;draws++;
      }
      function read(){
        if(disposed||!draws)throw Error('No current point buffer.');
        const a=p.coords;
        return Array.from({length:n},(_,i)=>[a[3*i],a[3*i+1],a[3*i+2]]);
      }
      return Object.freeze({draw,read,destroy(){disposed=true},count:n,renderer:'Canvas 2D · ImageData',stats:()=>({draws,points:n*draws})});
    }
    w.G98RenderVA12=Object.freeze({version:'va12',paintFrame:frame,createMotion:motion,createPixels:pixels,stats:()=>({fast,delegated,sweeps})});
    const btn=by('g98FrameVA01'),msg=by('g98FrameStatus'),quick=by('lgQuick');
    if(!btn||!quick||!msg)return;
    btn.title='Paint a complete compatible sweep now · Geometry98 va12';
    btn.onclick=()=>{const r=frame();msg.textContent=r.ok?r.count+' BN · va12':r.reason};
    const make=(tag,label='',parent=null)=>{
      const el=doc.createElement(tag);el.textContent=label;
      if(tag==='button')el.type='button';
      if(parent)parent.appendChild(el);
      return el;
    };
    const open=make('button','BN preview · va12',quick);
    open.id='g98MotionVA12';open.style.gridColumn='1/-1';open.setAttribute('aria-expanded','false');
    let close=null;
    open.onclick=()=>{
      if(close){close();return}
      const panel=make('section','',doc.body);
      panel.id='g98PreviewVA12';panel.dataset.g98Ui='';panel.setAttribute('aria-label','Geometry98 motion preview');
      panel.style.cssText='position:fixed;right:12px;top:10px;width:min(460px,calc(100vw - 250px),65vh);box-sizing:border-box;z-index:1011;background:#111e26;border:1px solid #5cc998;border-radius:12px;padding:12px;color:#dcf7ed;font:13px/1.45 Arial;max-height:90vh;overflow:auto;box-shadow:0 12px 26px #0005';
      if(innerWidth<540)panel.style.cssText+=';top:auto;bottom:40px;width:calc(100vw - 24px);max-height:45vh';
      open.setAttribute('aria-expanded','true');
      const head=make('div','',panel);head.style.cssText='display:flex;justify-content:space-between;align-items:center;';
      make('b','Geometry98 · Preview',head);
      const mode=make('select','',head);mode.setAttribute('aria-label','Preview renderer');
      make('option','Canvas 2D',mode).value='pixels';
      make('option','WebGL 2',mode).value='motion';
      const exit=make('button','Close',head);
      const note=make('div','Point preview only. Your BN elements stay editable.',panel);
      note.style.cssText='margin:5px 0 8px;color:#b5cdd1';
      let canvas=make('canvas','',panel);canvas.width=canvas.height=512;
      canvas.style.cssText='width:100%;height:auto;display:block;background:white;border-radius:6px;margin-bottom:8px';
      const row=make('div','',panel);row.style.cssText='display:flex;flex-wrap:wrap;gap:6px';
      const demo=make('button','600 BN · 1:2',row),current=make('button','Read X/Y/Z',row),pause=make('button','Pause',row);
      const info=make('output','',panel);info.setAttribute('role','status');
      info.style.cssText='display:block;color:#9beaca;font-size:12px;margin-top:8px';
      for(const b of [demo,current,pause,exit])b.style.cssText='background:#213b47;border:1px solid #63818b;color:white;padding:5px 8px;border-radius:5px;cursor:pointer;font:12px Arial';
      const a='(2*Math.PI*(o-1)/pointCount)';
      const sampleFields=['1','0','599','(256+190*Math.sin('+a+'+phase))+"px"','(256+142*Math.sin(2*phase-2*'+a+'))+"px"',''];
      let job=0,view=null,phi=0,usingDemo=true;
      const halt=()=>{cancelAnimationFrame(job);job=0;pause.textContent='Resume'};
      const release=()=>{halt();if(view)view.destroy();view=null};
      const fail=err=>{release();info.textContent=err.message;pause.disabled=true};
      const tick=()=>{
        if(!view||!panel.isConnected){if(close)close();return}
        try{view.draw(phi);phi=(phi+Math.PI/180)%(Math.PI*2);job=requestAnimationFrame(tick)}
        catch(err){fail(err)}
      };
      const start=isDemo=>{
        release();phi=0;usingDemo=isDemo;
        const next=canvas.cloneNode(false);canvas.replaceWith(next);canvas=next;
        try{
          const values=isDemo?sampleFields:settings();
          const color=isDemo?'#087061':values[6].trim().replace(/^["']|["']$/g,'');
          if(!CSS.supports('color',color))throw Error('Choose a fixed RGB color.');
          const probe=make('span','',panel);probe.style.color=color;
          const val=getComputedStyle(probe).color;probe.remove();
          if(!/^rgba?\(/.test(val))throw Error('Choose a fixed RGB color.');
          const rgb=val.match(/[\d.]+/g).slice(0,3).map(v=>Number(v)/255);
          const engine=mode.value==='pixels'?pixels:motion;
          view=engine(canvas,{fields:values,rgb,diameter:isDemo?3:Number(by('g98Diameter')?.value||3)});
          pause.disabled=false;pause.textContent='Pause';
          info.textContent=view.count+' BN · '+(isDemo?'1:2 figure eight':'current fields')+' · 512 × 512 px · phase in radians';
          tick();
        }catch(e){fail(e)}
      };
      const escape=e=>{if(e.key==='Escape'&&close)close()};
      close=()=>{release();panel.remove();close=null;open.setAttribute('aria-expanded','false');doc.removeEventListener('keydown',escape);w.removeEventListener('pagehide',exit.onclick)};
      exit.onclick=close;doc.addEventListener('keydown',escape);w.addEventListener('pagehide',close);
      mode.onchange=()=>start(usingDemo);
      demo.onclick=()=>start(true);current.onclick=()=>start(false);
      pause.onclick=()=>{if(job)halt();else if(view){pause.textContent='Pause';tick()}};
      start(true);
    };
  }
  if(document.readyState==='complete')install();else addEventListener('load',install,{once:true});
})();
