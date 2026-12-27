(() => {
  const $ = id=>document.getElementById(id);
  const names={geometry98:'va11 · Editable BN',motion:'va11 · WebGL',baseline:'Geometry98 va01',atari:'FUNEBRA Atari',three:'Three.js',p5:'p5.js',geogebra:'GeoGebra'};
  const versions={geometry98:'Geometry98 · Paint frame',motion:'Geometry98 · point preview',baseline:'Fresh run · Paint frame',atari:'va12 · mvx',three:'r188 · WebGL 2',p5:'2.4.0 · Canvas 2D',geogebra:'Classic · 5.4.940.0'};
  const pct=x=>x.toFixed(2)+'%';
  let n=600, mode='data', reference='published', kind='geometry98';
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
    $('compareTitle').textContent=({published:'Published va01',rerun:'Fresh va01',three:'Three.js r188'})[reference]+' → '+names[kind]+' · '+n+' points';
    const prefix=x=>x>0?'+':x<0?'−':'';
    const signed=x=>prefix(Math.abs(x)<.005?0:x)+Math.abs(x).toFixed(2);
    const card=(title,value,detail,positive)=>`<div class="panel stat"><span>${title}</span><strong class="${positive?'':'loss'}">${value}</strong><small>${detail}</small></div>`;
    $('delta').innerHTML=card('On time',signed(a.pp)+'<em> pp</em>',pct(a.onTime)+' → '+pct(b.onTime),a.pp>=0)+
      card('Callback rate',signed(a.rateGain)+'%',a.fps.toFixed(2)+' → '+b.fps.toFixed(2)+' calls/s',a.rateGain>=0)+
      card('Median update time',a.saved==null?'—':signed(-a.saved)+'%',a.submit.toFixed(2)+' → '+b.submit.toFixed(2)+' ms',a.saved>=0);
    const own=rows.find(t=>t.engine===kind);
    const match=kind==='geometry98'?'The editable coordinates matched va01 exactly.':'WebGL buffer positions matched the Three.js coordinates exactly.';
    $('exact').textContent=own.positions.toFixed(0)+'% of '+(37*n).toLocaleString('en-US')+' positions passed. '+match+' On time went from '+a.count+' to '+b.count+' of 216 intervals.';
    $('repeatMode').textContent=label+' · 600 points';
    const p=snapshot.paired[mode];
    $('paired').innerHTML=Object.entries(p).sort((a,b)=>b[1].count-a[1].count||b[1].rate-a[1].rate).map(([id,t])=>
      `<tr><td>${names[id]}</td><td>${pct(t.pct)}</td><td>${t.count}</td><td>${t.rate.toFixed(3)}</td><td>${t.median.toFixed(2)} ms</td><td>${t.mean.toFixed(3)} ms</td><td>${t.blocks.join(' · ')}</td></tr>`).join('');
    const comparison=(v,id)=>{const lead=v.pct-p.three.pct;return id+' '+(lead===0?'tied Three.js':(lead>0?'led':'trailed')+' Three.js by '+Math.abs(lead).toFixed(2)+' percentage points')};
    $('repeatText').textContent=comparison(p.geometry98,'Editable va11')+'. '+comparison(p.motion,'The va11 WebGL preview')+'.';
    $('selection').textContent=n+' points · '+(mode==='data'?'Default Canvas 2D':'CPU Canvas 2D');
    $('bars').innerHTML=rows.map(r=>`<div class="bargrid ${['geometry98','motion','atari'].includes(r.engine)?'owned':''}">
      <span><b>${names[r.engine]}</b><small>${versions[r.engine]}</small></span>
      <span class="rail" title="${r.onTimeCount} of 216"><i style="width:${r.onTime}%"></i></span>
      <strong>${pct(r.onTime)}</strong><span>${r.fps.toFixed(3)}</span><span>${r.heap.toFixed(2)} MiB</span></div>`).join('');
    const counts=k=>rows.find(r=>r.engine===k).onTimeCount;
    const best=rows.filter(r=>r.onTimeCount===rows[0].onTimeCount).map(r=>names[r.engine]).join(' and ');
    $('insight').textContent='At '+n+' points, '+best+' reached '+rows[0].onTimeCount+' of 216 on-time intervals. The editable painter took '+rows.find(t=>t.engine==='geometry98').submit.toFixed(2)+' ms per median update, compared with '+rows.find(t=>t.engine==='baseline').submit.toFixed(2)+' ms for the va01 rerun.';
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
  $('phase').oninput=graph;
  document.querySelectorAll('[data-n]').forEach(b=>b.onclick=()=>{n=Number(b.dataset.n);show()});
  document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>{mode=b.dataset.mode;show()});
  document.querySelectorAll('[data-ref]').forEach(b=>b.onclick=()=>{reference=b.dataset.ref;show()});
  document.querySelectorAll('[data-build]').forEach(b=>b.onclick=()=>{kind=b.dataset.build;show()});
  show();
})();
