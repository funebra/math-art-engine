/* FUNEBRA™ Geometry98 va01 | 2026-12-27 | pLabs Entertainment
   Install after the RC-01.2 painter. No network, storage or clock changes. */
(() => {
  'use strict';
  function install() {
    const w=window, doc=document, original=w.mvx;
    if(w.G98RenderVA01 || typeof original!=='function' || typeof g98Cycles==='undefined')return;
    if(w.FN_RC012_STATUS && !w.FN_RC012_STATUS.installed)return;
    const ids='steps stpStart stpEnd scodeX scodeY scodeZ scodeZStatus clor itext oo eLoop chk'.split(' ');
    const f=Object.fromEntries(ids.map(k=>[k,doc.getElementById(k)]));
    if(ids.some(k=>!f[k]))return;
    const math=new Set('sin cos tan asin acos atan atan2 sinh cosh tanh exp log log2 log10 pow sqrt cbrt min max sign abs ceil floor round trunc hypot'.split(' '));
    const variables=new Set('o u iu zx xo yo zo x y i iCount ca cb cz uz ez phase pointCount ob rad sintheta costheta sweepDeg sweepOsc turnOsc deg2radians'.split(' '));
    const helpers=new Set('polygonX polygonY starX starY heart2D_x heart2D_y'.split(' '));
    // Parse a small arithmetic subset once. No new evaluation of arbitrary JS.
    // Unknown expressions continue through the existing, unmodified painter.
    function expression(input,allowUnit){
      let src=input.trim();
      if(src.length>1200 || /\+\+|--|\/\/|\/\*/.test(src))throw Error('legacy expression');
      const unit=allowUnit&&/\+\s*(?:"px"|'px')$/.test(src);
      if(unit)src=src.replace(/\+\s*(?:"px"|'px')$/,'').trim();
      const parts=[], token=/\s*((?:0|[1-9]\d*)(?:\.\d*)?(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?|(?:Math\.)?[a-zA-Z_]\w*|[-+*/%(),])/y;
      let j=0;
      while(j<src.length){
        token.lastIndex=j;
        const match=token.exec(src);
        if(!match || parts.length>250)throw Error('legacy token');
        parts.push(match[1]);j=token.lastIndex;
      }
      let at=0;
      function take(c){if(parts[at]!==c)throw Error('expression');at++}
      function atom(){
        const t=parts[at++];
        if(!t)throw Error('expression');
        if(t==='('){const v=sum();take(')');return v}
        if(t==='-'||t==='+'){const v=atom();return t==='-'?()=>-v():()=>+v()}
        if(/^[.0-9]/.test(t)){const v=Number(t);return ()=>v}
        if(variables.has(t)){
          if(typeof w[t]!=='number')throw Error('variable');
          return ()=>w[t];
        }
        const key=t.replace(/^Math\./,'');
        if(key==='PI'||key==='E')return ()=>Math[key];
        if(!math.has(key)&&!helpers.has(t))throw Error('function');
        const host=helpers.has(t)?w:Math;
        if(typeof host[key]!=='function')throw Error('helper unavailable');
        take('(');
        const args=[sum()];
        while(parts[at]===','){at++;args.push(sum())}
        take(')');
        if(args.length===1)return ()=>host[key](args[0]());
        if(args.length===2)return ()=>host[key](args[0](),args[1]());
        return ()=>host[key](...args.map(arg=>arg()));
      }
      function term(){
        let v=atom();
        while(['*','/','%'].includes(parts[at])){
          const op=parts[at++],a=v,b=atom();
          v=op==='*'?()=>a()*b():op==='/'?()=>a()/b():()=>a()%b();
        }
        return v;
      }
      function sum(){
        let v=term();
        while(parts[at]==='+'||parts[at]==='-'){
          const op=parts[at++],a=v,b=term();
          v=op==='+'?()=>a()+b():()=>a()-b();
        }
        return v;
      }
      const result=sum();
      if(at!==parts.length)throw Error('extra tokens');
      return unit?()=>result()+'px':result;
    }
    let previous=null, plan=null, busy=false, accelerated=0, fallback=0;
    let lastBatch=null;
    // Keep textures only when the exact same nodes still hold their previously painted dots.
    // Other brushes, changed text or colors, and external paint hooks get the regular sphere pass.
    function reusable(nodes,p){
      const last=lastBatch;
      if(!last||!p.letter||last.nodes.length!==nodes.length||last.letter!==p.letter||
        last.color!==p.color||last.paint!==w.g98BallPaint||w.g98BeforeBNPaint)return false;
      if(doc.getElementsByClassName('g98ball').length!==nodes.length)return false;
      return nodes.every((el,j)=>el===last.nodes[j]&&el.classList.contains('g98ball')&&
        el.style.color===p.color&&!el.childElementCount&&el.textContent===p.letter&&
        el.style.getPropertyValue('--g98ball')===last.textures[j]&&last.textures[j]);
    }
    const colorProbe=doc.createElement('span').style;
    const values=()=>[f.steps.value,f.stpStart.value,f.stpEnd.value,f.scodeX.value,f.scodeY.value,f.scodeZ.value,f.clor.value,f.itext.value];
    function compile(v){
      if(!v.slice(0,3).every(a=>/^(?:0|[1-9]\d{0,3})$/.test(a)))return null;
      const step=Number(v[0]),stride=step+Number(v[1]),limit=Math.floor(Number(v[2])/step);
      if(step<1||stride>600||limit>600)return null;
      const text=/^"([^"\\&<>\r\n]*)"$|^'([^'\\&<>\r\n]*)'$/.exec(v[7].trim());
      const literal=v[6].trim().replace(/^["']|["']$/g,'');
      if(!text||!CSS.supports('color',literal))return null;
      colorProbe.color=literal;
      return {step,stride,limit,letter:text[1]??text[2],color:colorProbe.color,
        y:expression(v[4],true),x:expression(v[3],true),z:v[5].trim()?expression(v[5],false):null};
    }
    function prepare(){
      if(!f.chk.checked||!f.steps.isConnected||!f.scodeX.isConnected)return null;
      if(previous&&previous[0]===f.steps.value&&previous[1]===f.stpStart.value&&previous[2]===f.stpEnd.value&&
        previous[3]===f.scodeX.value&&previous[4]===f.scodeY.value&&previous[5]===f.scodeZ.value&&
        previous[6]===f.clor.value&&previous[7]===f.itext.value)return plan;
      previous=values();
      try{plan=compile(previous)}catch{plan=null}
      return plan;
    }
    function reset(){w.o=0;w.x=0;w.i=600;w.y=0;w.ob=0;w.u=0;w.iu=600;w.zx=0}
    function advance(p,point,frameMode,reuse=false){
      const from=w.o, next=from+p.stride;
      w.o=next;w.m=point.id;if(!frameMode)f.oo.textContent=String(next);w.ob++;w.isId++;w.u++;w.iu=w.u*3;w.zx+=2;
      g98Cycles.paint(from,next,p.limit);
      w.i-=p.step; w.iCount+=3.1415; w.rad=w.iCount*w.deg2radians;
      w.costheta=Math.cos(w.rad);w.sintheta=Math.sin(w.rad);
      w.x+=w.costheta;w.y+=w.sintheta;
      const style=point.style;
      if(style.zIndex!==String(next))style.zIndex=String(next);
      if(point.childElementCount||point.textContent!==p.letter)point.textContent=p.letter;
      if(style.fontSize!=='14pt')style.fontSize='14pt';
      if(style.color!==p.color)style.color=p.color;
      style.top=p.y();style.left=p.x();
      let z;
      if(p.z){
        try{
          z=Number(p.z());
          if(!Number.isFinite(z))throw Error('Z must be finite');
          point.dataset.z=String(z);
        }catch(e){
          delete point.dataset.z;f.scodeZStatus.textContent='Z error at BN'+next+': '+e.message;
          reset();return false;
        }
      } else {
        if(point.hasAttribute('data-z'))delete point.dataset.z;
        z=Math.round(Number(style.left.slice(0,-2)));
      }
      if(f.scodeZStatus.firstChild)f.scodeZStatus.textContent='';
      if(typeof w.g98BeforeBNPaint==='function')z=w.g98BeforeBNPaint(point,w.ob===1,true,z);
      if(w.g98BallPaint&&!reuse)w.g98BallPaint(point,w.ob===1,true);
      // Read back serialized CSS so rounded legacy records stay bit-for-bit compatible.
      const yy=Math.round(Number(style.top.slice(0,-2))),xx=Math.round(Number(style.left.slice(0,-2)));
      w.isIndex[w.isId]=yy+','+xx+','+z;

      accelerated++;
      return true;
    }
    function progress(){
      lastBatch=null;
      const p=prepare();
      if(!p||!Number.isSafeInteger(w.o)||w.o<0){fallback++;return original.call(w)}
      if(w.o>p.limit){f.eLoop.checked=true;w.status=w.x;reset();return}
      const node=doc.getElementById('bn'+(w.o+p.stride));
      if(!node){fallback++;return original.call(w)}
      f.eLoop.checked=true;w.status=w.x;
      if(advance(p,node,false))w.setTimeout('mvx()',100);
    }
    // Complete a user-requested sweep in one task. The regular button keeps its timer.
    function frame(){
      if(busy||w.o!==0)return {ok:false,reason:'Wait for the current sweep.'};
      const p=prepare();
      if(!p)return {ok:false,reason:'Use PaintV..X for this expression or brush.'};
      const count=Math.floor(p.limit/p.stride)+1;
      if(count*p.stride>600)return {ok:false,reason:'The last point would exceed bn600.'};
      const nodes=Array.from({length:count},(_,j)=>doc.getElementById('bn'+(j+1)*p.stride));
      if(nodes.some(el=>!el))return {ok:false,reason:'The BN pool is incomplete.'};
      busy=true;
      try{
        f.eLoop.checked=true;
        const reuse=!!w.g98BallPaint && reusable(nodes,p);
        for(const node of nodes)if(!advance(p,node,true,reuse))return {ok:false,reason:f.scodeZStatus.textContent};
        f.oo.textContent=String(w.o);w.status=w.x;reset();
        if(!reuse && w.g98BallPaint)lastBatch={nodes,letter:p.letter,color:p.color,paint:w.g98BallPaint,
          textures:nodes.map(el=>el.style.getPropertyValue('--g98ball'))};
      }catch(err){reset();lastBatch=null;throw err}finally{busy=false}
      return {ok:true,count};
    }
    w.mvx=progress;
    w.G98RenderVA01=Object.freeze({version:'va01',paintFrame:frame,
      stats:()=>({accelerated,fallback}),original});
    const paint=doc.querySelector('input[value="PaintV..X"]');
    if(paint){
      const btn=doc.createElement('button'),msg=doc.createElement('output');
      btn.type='button';btn.id='g98FrameVA01';btn.textContent='Paint frame';
      btn.title='Paint a complete compatible sweep now · Geometry98 va01';
      btn.style.cssText='font-size:11px;padding:3px 6px;border:1px solid #65d8ad;color:#a6f4ce';
      msg.id='g98FrameStatus';msg.setAttribute('role','status');msg.style.cssText='font:11px Arial;color:#b9f4d0;padding-left:4px;overflow-wrap:anywhere';
      btn.onclick=()=>{const r=frame();msg.textContent=r.ok?r.count+' BN · va01':r.reason};
      const row=doc.createElement('div');row.dataset.g98Ui='';row.style.gridColumn='1/-1';row.append(btn,msg);
      (doc.getElementById('lgQuick')||paint.parentElement).insertAdjacentElement('beforeend',row);
    }
  }
  if(document.readyState==='complete')install();else addEventListener('load',install,{once:true});
})();
