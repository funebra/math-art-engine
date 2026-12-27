(() => {
  const $ = id=>document.getElementById(id);
  const names={geometry98:'va12 · Editable BN',motion:'va12 · WebGL',pixels:'va12 · Canvas 2D',baseline:'va11 · Editable BN',basegl:'va11 · WebGL',atari:'FUNEBRA Atari',three:'Three.js',p5:'p5.js',geogebra:'GeoGebra'};
  const versions={geometry98:'Geometry98 · Paint frame',motion:'Geometry98 · point preview',pixels:'Geometry98 · point preview',baseline:'Fresh run · Paint frame',basegl:'Fresh run · point preview',atari:'va12 · mvx',three:'r188 · WebGL 2',p5:'2.4.0 · Canvas 2D',geogebra:'Classic · 5.4.940.0'};
  const pct=x=>x.toFixed(2)+'%';
  let n=600, roundMode='data', mode='data', reference='published', kind='geometry98';
  const signed=x=>(x>.005?'+':x<-.005?'−':'')+Math.abs(x).toFixed(2);
  const diff=x=>'<span class="'+(x===0?'neutral':x>0?'plus':'minus')+'">'+signed(x)+' pp</span>';
  const list=['geometry98','motion','pixels','three'];
  const labels={geometry98:'Editable BN',motion:'WebGL 2',pixels:'Canvas 2D',three:'Three.js'};
  const modes=['data','canvas'];
  const balanced=snapshot.balanced;
  const total=id=>[0,1,2].map(j=>modes.reduce((s,k)=>s+balanced[k][id].rounds[j],0));
  function rounds(){
    const a=balanced[roundMode];
    const label=roundMode==='data'?'Default':'CPU Canvas 2D';
    const winners=list.slice(0,3).filter(id=>total(id)[0]===6);
    $('verdict').textContent=(winners.length?winners.map(id=>labels[id]).join(' and ')+' won all six comparisons.':'No Geometry98 renderer beat Three.js in all six comparisons.')+
      ' A win means meeting more 20 ms deadlines than Three.js in one round. The standard test checked 1,598,400 Geometry98 positions against a tolerance of 0.001 px per axis.';
    $('summary').innerHTML=list.slice(0,3).map(id=>{
      const [w,t,l]=total(id);
      const points=modes.map(mode=>balanced[mode][id].runs.map((r,j)=>{
        const net=r.count-balanced[mode].three.runs[j].count;
        const key=net>0?'win':net===0?'tie':'loss';
        return '<span class="'+key+'" title="'+(mode==='data'?'Default':'CPU Canvas')+' · round '+(j+1)+' · '+key+'">'+(net>0?'+':'')+net+'</span>';
      }).join('')).join('');
      return '<div class="panel tally"><h3>'+labels[id]+'</h3><div class="wins">'+w+' <small>wins out of 6</small></div><div class="results">'+points+'</div><p>'+t+' tied · '+l+' lost</p></div>';
    }).join('');
    for(const b of document.querySelectorAll('[data-roundmode]'))b.setAttribute('aria-pressed',String(b.dataset.roundmode===roundMode));
    const sum=(id,field)=>modes.reduce((s,k)=>s+balanced[k][id].current[field],0);
    const web=sum('motion','count'),three=sum('three','count'),den=sum('three','total');
    $('pooled').textContent='Across both settings, WebGL met '+web.toLocaleString('en-US')+' of '+den.toLocaleString('en-US')+' deadlines ('+pct(100*web/den)+'). Three.js met '+three.toLocaleString('en-US')+' ('+pct(100*three/den)+'). The two WebGL losses outweighed its four wins.';
    $('repeatMode').textContent=label+' · On-time percentage by round';
    $('paired').innerHTML=list.map(id=>{
      const row=a[id],m=row.current;
      return '<tr><td>'+labels[id]+'</td>'+row.runs.map(r=>'<td title="'+r.count+' / 288">'+pct(r.onTime)+'</td>').join('')+
        '<td><b>'+pct(m.onTime)+'</b></td><td>'+(id==='three'?'—':diff(row.vsThree.pp))+'</td><td>'+diff(row.vsPrevious.pp)+'</td><td>'+m.submit.toFixed(2)+' ms</td></tr>';
    }).join('');
    const best=list.filter(id=>a[id].current.count===Math.max(...list.map(x=>a[x].current.count)));
    const lead=a[best[0]].current;
    const time=a.motion.vsThree.saved;
    $('repeatText').textContent=best.map(id=>labels[id]).join(' and ')+' reached '+lead.count+' of 864 deadlines in this setting.'+
      (time==null?'':' The WebGL preview took '+pct(Math.abs(time))+(time>=0?' less':' more')+' time than Three.js to submit a median update.');
    $('previous').innerHTML=list.map(id=>{
      const item=a[id],p=item.previous,c=item.current,v=item.vsPrevious;
      return '<tr><td>'+labels[id]+'</td><td>'+pct(p.onTime)+'</td><td>'+pct(c.onTime)+'</td><td>'+diff(v.pp)+'</td><td>'+signed(v.rateGain)+'%</td><td>'+p.submit.toFixed(2)+' → '+c.submit.toFixed(2)+' ms</td><td>'+(v.saved===null?'—':signed(v.saved)+'%')+'</td></tr>';
    }).join('');
    $('blocks').innerHTML=list.map(id=>a[id].runs.map((r,j)=>'<tr><td>'+labels[id]+'</td><td>'+(j+1)+'</td><td>'+r.blocks.join(' · ')+'</td><td>'+(288-r.count)+'</td><td>'+(id==='three'?'—':diff(r.onTime-a.three.runs[j].onTime))+'</td><td>'+r.fps.toFixed(3)+'</td><td>'+r.submit.toFixed(2)+' ms</td></tr>').join('')).join('');
  }
  function followup(){
    const gs=snapshot.latency;
    const label=k=>k==='data'?'Default':'CPU Canvas 2D';
    const [w,t,l]=[0,1,2].map(j=>modes.reduce((s,k)=>s+gs[k].motion.rounds[j],0));
    $('followup').innerHTML=modes.map(k=>{
      const a=gs[k].motion,b=gs[k].three;
      const cells=a.runs.map((r,j)=>{
        const net=r.count-b.runs[j].count;
        return '<td>'+(net>0?'+':'')+net+'</td>';
      }).join('');
      return '<tr><td>'+label(k)+'</td>'+cells+'<td>'+pct(a.current.onTime)+'</td><td>'+pct(b.current.onTime)+'</td><td>'+diff(a.vsThree.pp)+'</td></tr>';
    }).join('');
    $('extraResult').textContent='Low-latency WebGL vs Three.js · '+w+' won, '+t+' tied, '+l+' lost.';
    $('extraTable').innerHTML=modes.map(k=>list.map(id=>{
      const r=gs[k][id],m=r.current;
      return '<tr><td>'+label(k)+'</td><td>'+(id==='motion'?'WebGL low latency':labels[id])+'</td>'+r.runs.map(q=>'<td>'+pct(q.onTime)+'</td>').join('')+'<td>'+pct(m.onTime)+'</td><td>'+m.fps.toFixed(2)+'</td><td>'+m.submit.toFixed(2)+' ms</td></tr>';
    }).join('')).join('');
  }
  followup();
  function graph(){
    const f=Number($('phase').value),t=Math.PI*f/18;
    $('deg').textContent=f*10+'°';
    $('curve').setAttribute('aria-label','Reference curve with '+n+' points at '+f*10+' degrees');
    let body='<defs><pattern id="grid" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="8" cy="3" r="1" fill="#435167"/></pattern></defs><rect x="5" y="2" width="490" height="244" fill="url(#grid)"/><path d="M25 124H475 M250 10V238" stroke="#30455b" stroke-dasharray="3 5"/>';
    for(let i=n-1;i>=0;i--){
      const a=i*2*Math.PI/n;
      const x=250+190*Math.sin(a+t), y=124+142*Math.sin(2*t-2*a);
      // Uniform scaling preserves the X/Y ratio inside the plotting area.
      body+='<circle cx="'+(250+(x-250)*.77).toFixed(2)+'" cy="'+(124+(y-124)*.77).toFixed(2)+'" r="'+(i===0?6:n===36?3.7:n===201?2.45:1.55)+'" fill="'+(i===0?'#ffb161':i%3===0?'#9ae0fd':'#76f2c5')+'"/>';
    }
    $('curve').innerHTML=body;
  }
  function show(){
    const rows=snapshot[mode].rows.filter(r=>r.n===n).sort((a,b)=>b.onTime-a.onTime || b.fps-a.fps);
    for(const btn of document.querySelectorAll('[data-n]')) btn.setAttribute('aria-pressed',String(Number(btn.dataset.n)===n));
    for(const btn of document.querySelectorAll('[data-mode]')) btn.setAttribute('aria-pressed',String(btn.dataset.mode===mode));
    for(const btn of document.querySelectorAll('[data-ref]')) btn.setAttribute('aria-pressed',String(btn.dataset.ref===reference));
    for(const btn of document.querySelectorAll('[data-build]'))btn.setAttribute('aria-pressed',String(btn.dataset.build===kind));
    const a=snapshot[mode].changes[n][kind][reference], b=snapshot[mode].changes[n][kind].current;
    const label=mode==='data'?'Default Canvas 2D':'CPU Canvas 2D';
    $('compareTitle').textContent=a.title+' → '+names[kind]+' · '+n+' points · '+label;
    const card=(title,value,detail,positive)=>`<div class="panel stat"><span>${title}</span><strong class="${positive?'':'loss'}">${value}</strong><small>${detail}</small></div>`;
    $('delta').innerHTML=card('On time',signed(a.pp)+'<em> pp</em>',pct(a.onTime)+' → '+pct(b.onTime),a.pp>=0)+
      card('Callback rate',signed(a.rateGain)+'%',a.fps.toFixed(2)+' → '+b.fps.toFixed(2)+' calls/s',a.rateGain>=0)+
      card('Median update time',a.saved==null?'—':signed(-a.saved)+'%',a.submit.toFixed(2)+' → '+b.submit.toFixed(2)+' ms',a.saved>=0);
    const own=rows.find(t=>t.engine===kind);
    const match=kind==='geometry98'?'The editable coordinates matched va11 exactly.':kind==='pixels'?'Canvas 2D uses the va11 WebGL preview as its historical reference.':'WebGL buffer positions matched the Three.js coordinates exactly.';
    $('exact').textContent=own.positions.toFixed(0)+'% of '+(37*n).toLocaleString('en-US')+' positions passed. '+match+' On time went from '+a.count+' to '+b.count+' of 216 intervals.';
    $('selection').textContent=n+' points · '+(mode==='data'?'Default Canvas 2D':'CPU Canvas 2D');
    $('bars').innerHTML=rows.map(r=>`<div class="bargrid ${['geometry98','motion','pixels','atari'].includes(r.engine)?'owned':''}">
      <span><b>${names[r.engine]}</b><small>${versions[r.engine]}</small></span>
      <span class="rail" title="${r.onTimeCount} of 216"><i style="width:${r.onTime}%"></i></span>
      <strong>${pct(r.onTime)}</strong><span>${r.fps.toFixed(3)}</span><span>${r.heap.toFixed(2)} MiB</span></div>`).join('');
    
    const best=rows.filter(r=>r.onTimeCount===rows[0].onTimeCount).map(r=>names[r.engine]).join(' and ');
    $('insight').textContent='At '+n+' points, '+best+' reached '+rows[0].onTimeCount+' of 216 on-time intervals. The editable painter took '+rows.find(t=>t.engine==='geometry98').submit.toFixed(2)+' ms per median update, compared with '+rows.find(t=>t.engine==='baseline').submit.toFixed(2)+' ms for the va11 rerun.';
    $('trials').innerHTML=rows.map(r=>`<tr><td>${names[r.engine]}</td>${r.trialPct.map(q=>'<td>'+pct(q)+'</td>').join('')}<td>${r.p95.toFixed(1)} ms</td><td>${r.submit.toFixed(2)} ms</td></tr>`).join('');
    $('checks').textContent=(n*37).toLocaleString('en-US')+' positions per implementation';
    $('accuracy').innerHTML=rows.map(r=>{
      const obj=snapshot[mode].rows.find(t=>t.engine===r.engine && t.n===201).obj;
      return `<tr><td>${names[r.engine]}</td><td>${pct(r.positions)}</td><td>${pct(r.closure)}</td><td>${pct(r.screen)}</td><td>${r.maxError===0?'0':r.maxError.toExponential(2)}</td><td>${obj===null?'2D only':'<a href="'+mode+'/'+r.engine+'.obj" download>'+pct(obj)+' ↓</a>'}</td></tr>`;
    }).join('');
    $('captures').innerHTML=Object.entries(names).map(([id,title])=>`<figure><figcaption>${title}</figcaption>${[0,5].map(f=>`<a href="${mode}/${id}-${n}-${f}.png"><img loading="lazy" src="${mode}/${id}-${n}-${f}.png" alt="${title} at ${f*10} degrees"></a>`).join('')}</figure>`).join('');
    $('scoresLink').href=mode+'/scores.csv';$('framesLink').href=mode+'/frames.csv';$('obsLink').href=mode+'/observations.json';
    const waits=snapshot[mode].delays;
    $('delays').textContent='With original delays restored, one 36-point sweep took '+(waits.geometry98/1000).toFixed(3)+' s in Geometry98 and '+(waits.atari/1000).toFixed(3)+' s in Atari. They request 100 ms and 1 ms per point, respectively.';
    graph();
  }
  $('matrix').innerHTML=Object.entries(names).map(([id,title])=>{
    const values=['data','canvas'].flatMap(which=>[36,201,600].map(count=>
      snapshot[which].rows.find(r=>r.engine===id && r.n===count).onTime));
    return '<tr><td>'+title+'</td>'+values.map(value=>'<td>'+pct(value)+'</td>').join('')+'</tr>';
  }).join('')+'<tr><td>TouchDesigner</td><td colspan="6">Unmeasured</td></tr>';
  document.querySelectorAll('[data-roundmode]').forEach(b=>b.onclick=()=>{roundMode=b.dataset.roundmode;rounds()});
  rounds();
  $('phase').oninput=graph;
  document.querySelectorAll('[data-n]').forEach(b=>b.onclick=()=>{n=Number(b.dataset.n);show()});
  document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>{mode=b.dataset.mode;show()});
  document.querySelectorAll('[data-ref]').forEach(b=>b.onclick=()=>{reference=b.dataset.ref;show()});
  document.querySelectorAll('[data-build]').forEach(b=>b.onclick=()=>{kind=b.dataset.build;show()});
  show();
})();
