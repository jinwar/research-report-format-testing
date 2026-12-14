(() => {
  "use strict";
  const {x,t,c,stats,strain} = /*DATA*/;
  const data = new Float64Array(Uint8Array.from(atob(strain), s => s.charCodeAt(0)).buffer);
  const $ = id => document.getElementById(id);
  const ink = '#112f43', teal = '#007772', orange = '#c44316', gray = '#647b8e';
  const clamp = (v,a,b) => Math.max(a,Math.min(b,v));
  const mid = t.indexOf(c.center_s), initial = c.windows.indexOf(c.samples);
  const spans = c.windows.map(n=>(n-1)*c.dt_s);
  const guard = Math.floor(Math.max(...c.windows)/2);
  let time = mid, win = initial, limit = 120, zoom = 1, pan = 0, hover = null;
  const range = (id,min,max,value) => `<input type="range" id="${id}" min="${min}" max="${max}" value="${value}">`;
  const timebar = id => `<label>Time ${range(id,guard,t.length-1-guard,mid)}<b class="seconds"></b></label>`;
  const legend = (color,text,dot=false)=>`<span class="${dot?'dot':''}" style="--swatch:${color}">${text}</span>`;
  const graph = id => `<canvas id="${id}Canvas" role="img" aria-label="${$(id).getAttribute('aria-label')}"></canvas>`;
  $('record').innerHTML = `<div class="bar">${timebar('slice')}<label>Color limit ${range('clip',40,180,120)}<b id="scale"></b></label><button id="reset">Reset all</button></div>
    ${graph('record')}<div class="tip" id="point"></div><div class="read" id="strip"></div>`;
  $('profile').innerHTML = `<div class="bar">${timebar('profileTime')}<label>Average <select id="samples">${c.windows.map((n,i)=>`<option value="${i}">${n} sample${n===1?'':'s'} · ${spans[i]} s</option>`).join('')}</select></label><button id="center">60 s</button></div>
    <div class="legend">${legend('#b6c5cf','Single sample')}${legend(teal,'Selected profile')}${legend(orange,'Picks',true)}<label>Zoom <select id="zoom"><option value="1">1×</option><option value="2">2×</option><option value="4">4×</option></select></label><label id="panLabel">Pan ${range('pan',-112,112,0)}</label></div>
    ${graph('profile')}<div class="tip" id="trace"></div><div class="read" id="picks" aria-live="polite"></div>`;
  $('sensitivity').innerHTML = `<div class="bar"><b>500 trials at 60 s</b><label>Window ${range('choice',0,stats.length-1,initial)}<b id="selected"></b></label></div>
    <div class="legend">${legend(teal,'Mean absolute error')}${legend(gray,'90th percentile')}</div>
    ${graph('sensitivity')}<div class="tip" id="trial"></div><div class="read" id="bench"></div>`;
  const rows = Array.from(document.querySelectorAll('tbody tr'));
  const base = 'https://github.com/jinwar/research-report-format-testing/blob/review/average-10s/reports/';
  for(const a of document.querySelectorAll('a[href]')){
    const link = a.getAttribute('href');
    if(!link.startsWith('#') && !link.includes(':')){
      a.href = new URL(link,base).href;
      a.target = '_blank'; a.rel = 'noopener';
    }
  }
  document.querySelectorAll('p').forEach(p=>{
    if(/^Figure [123]\./.test(p.innerText)) p.classList.add('caption');
  });
  function profile(){
    const n = c.windows[win], h = (n-1)/2;
    const raw = data.slice(time*x.length,(time+1)*x.length);
    const avg = x.map((_,i)=>{
      let v=0;
      for(let j=time-h;j<=time+h;j++) v+=data[j*x.length+i];
      return v/n;
    });
    const picks = [-1,1].map(sign=>x.reduce((best,v,i)=>
      v*sign>0 && (best<0||avg[i]>avg[best])?i:best,-1));
    return {raw,avg,picks,d:x[picks[1]]-x[picks[0]]};
  }
  const boxes = {};
  function axes(id,x0,x1,y0,y1,xt,yt,xlabel,ylabel){
    const canvas=$(id+'Canvas'), g=canvas.getContext('2d');
    const w=canvas.clientWidth,h=canvas.clientHeight,ratio=window.devicePixelRatio||1;
    canvas.width=Math.round(w*ratio); canvas.height=Math.round(h*ratio);
    g.scale(ratio,ratio);
    const L=w<500?42:58,R=w-(id==='record'?66:25),T=37,B=h-50;
    const X=v=>L+(v-x0)/(x1-x0)*(R-L), Y=v=>B-(v-y0)/(y1-y0)*(B-T);
    function line(a,b,u,v,color,width=1,dash=[]){
      g.beginPath(); g.setLineDash(dash);g.strokeStyle=color;g.lineWidth=width;
      g.moveTo(a,b);g.lineTo(u,v);g.stroke();g.setLineDash([]);
    }
    function label(txt,a,b,align='center',color=ink,bold=false){
      g.fillStyle=color;g.textAlign=align;g.font=(bold?'600 ':'')+(w<500?11:13)+'px system-ui';
      g.fillText(txt,a,b);
    }
    function dot(a,b,color,r=5,edge='white'){
      g.beginPath();g.arc(a,b,r,0,Math.PI*2);g.fillStyle=color;g.fill();
      g.lineWidth=2;g.strokeStyle=edge;g.stroke();
    }
    for(const v of yt){
      line(L,Y(v),R,Y(v),'#dfe8ea');label(v,L-9,Y(v)+4,'right');
    }
    for(const v of xt)label(v,X(v),B+19);
    label(xlabel,(L+R)/2,h-9); label(ylabel,L,23,'left',ink,true);
    boxes[id]={L,R,T,B,atX:px=>x0+(px-L)/(R-L)*(x1-x0),atY:py=>y0+(B-py)/(B-T)*(y1-y0)};
    return {g,L,R,T,B,X,Y,line,label,dot,w};
  }
  const source = document.createElement('canvas');
  source.width=x.length;source.height=t.length;
  let cachedLimit=0;
  const colors=[[19,53,83],[92,155,188],[250,249,244],[245,177,109],[168,48,32]];
  function rgb(v){
    const f=clamp((v/limit+1)*2,0,4),i=Math.min(3,Math.floor(f));
    return colors[i].map((k,j)=>Math.round(k+(f-i)*(colors[i+1][j]-k)));
  }
  function record(){
    const {g,L,R,T,B,X,Y,line,label,w}=axes('record',-151,151,120.25,-.25,
      $('record').clientWidth<520?[-100,0,100]:[-150,-100,-50,0,50,100,150],
      [0,20,40,60,80,100,120],'Position along fiber (m)','Time (s)');
    if(cachedLimit!==limit){
      const ctx=source.getContext('2d'), frame=ctx.createImageData(x.length,t.length);
      data.forEach((v,i)=>frame.data.set([...rgb(v),255],i*4));
      ctx.putImageData(frame,0,0); cachedLimit=limit;
    }
    g.imageSmoothingEnabled=false;g.drawImage(source,L,T,R-L,B-T);
    const gradient=g.createLinearGradient(0,B,0,T);
    colors.forEach((col,i)=>gradient.addColorStop(i/4,`rgb(${col})`));
    g.fillStyle=gradient;g.fillRect(R+11,T,10,B-T);
    label('nε',R+16,T-10);[limit,0,-limit].forEach((v,i)=>label(v,R+25,T+4+i*(B-T)/2,'left'));
    const y=Y(t[time]), a=Y(t[time]-spans[win]/2), b=Y(t[time]+spans[win]/2);
    g.fillStyle='rgba(10,45,60,.12)';g.fillRect(L,a,R-L,b-a);
    if(win>0){line(L,a,R,a,teal);line(L,b,R,b,teal)}
    line(L,y,R,y,'white',3,[6,4]);line(L,y,R,y,ink,1.6,[6,4]);
    g.fillStyle=ink;g.fillRect(R-62,y-10,62,20);label(t[time]+' s',R-31,y+4,'center','white',true);
    let msg='Select a time on the record or use the slider. The shaded band shows the averaging window.';
    if(hover?.id==='record'){
      const j=clamp(Math.round(hover.y/c.dt_s),0,t.length-1),i=clamp(Math.round((hover.x-x[0])/c.dx_m),0,x.length-1);
      line(X(x[i]),T,X(x[i]),B,ink,1,[3,3]);
      msg=`${x[i]} m  ·  ${t[j]} s  ·  ${data[j*x.length+i].toFixed(1)} nε`;
    }
    $('point').textContent=msg;
  }
  function trace(p){
    const half=150/zoom, lo=pan-half, hi=pan+half;
    const step=($('profile').clientWidth<500?100:50)/zoom;
    const ticks=Array.from({length:30},(_,i)=>(Math.ceil(lo/step)+i)*step).filter(v=>v<=hi);
    const {g,L,R,T,B,X,Y,line,dot,label}=axes('profile',lo,hi,-100,180,ticks,[-100,-50,0,50,100,150],'Position along fiber (m)','Strain (nε)');
    g.save();g.beginPath();g.rect(L,T,R-L,B-T);g.clip();
    for(const v of [-c.peak_spacing_m/2,c.peak_spacing_m/2])line(X(v),T,X(v),B,ink,1,[5,4]);
    for(const [series,color,weight] of [[p.raw,'#b6c5cf',1.4],[p.avg,teal,2.2]]){
      g.beginPath();series.forEach((v,i)=>g.lineTo(X(x[i]),Y(v)));
      g.strokeStyle=color;g.lineWidth=weight;g.stroke();
    }
    p.picks.forEach(i=>dot(X(x[i]),Y(p.avg[i]),orange,6));g.restore();
    p.picks.forEach(i=>{if(x[i]>=lo&&x[i]<=hi)label(x[i]+' m',clamp(X(x[i]),L+17,R-17),Y(p.avg[i])-13,'center',orange,true)});
    let msg='Hover for channel values. Zoom and pan to inspect either peak.';
    if(hover?.id==='profile'){
      const i=clamp(Math.round((hover.x-x[0])/c.dx_m),0,x.length-1);
      line(X(x[i]),T,X(x[i]),B,gray,1,[2,2]);dot(X(x[i]),Y(p.avg[i]),teal);
      msg=`${x[i]} m  ·  Raw ${p.raw[i].toFixed(1)} nε  ·  Selected ${p.avg[i].toFixed(1)} nε`;
    }
    $('trace').textContent=msg;
  }
  function nearest(v){return spans.reduce((j,s,i)=>Math.abs(s-v)<Math.abs(spans[j]-v)?i:j,0)}
  function sensitivity(){
    const {X,Y,T,B,line,dot}=axes('sensitivity',-1,21,0,18,spans,[0,3,6,9,12,15,18],'Averaging span (s)','Absolute spacing error (m)');
    const k=hover?.id==='sensitivity'?nearest(hover.x):win;
    line(X(spans[k]),T,X(spans[k]),B,gray,1,[3,4]);
    for(const [field,color] of [['p90_m',gray],['mae_m',teal]]){
      stats.forEach((s,i)=>{if(i)line(X(spans[i-1]),Y(stats[i-1][field]),X(spans[i]),Y(s[field]),color,2)});
      stats.forEach((s,i)=>dot(X(spans[i]),Y(s[field]),i===win?'white':color,i===win?7:5,i===win?orange:'white'));
    }
    $('trial').textContent=`${spans[k]} s  ·  Mean ${Number(stats[k].mae_m).toFixed(2)} m  ·  90th percentile ${Number(stats[k].p90_m)} m. Select a point to change the window.`;
  }
  function display(){
    const p=profile();
    for(const id of ['slice','profileTime']) $(id).value=time;
    document.querySelectorAll('.seconds').forEach(el=>el.textContent=t[time]+' s');
    $('samples').value=win;$('choice').value=win;$('clip').value=limit;
    $('scale').textContent='±'+limit+' nε';$('zoom').value=zoom;
    $('panLabel').style.display=zoom===1?'none':'flex';
    $('pan').max=Math.floor(150-150/zoom);$('pan').min=-Number($('pan').max);$('pan').value=pan;
    $('selected').textContent=spans[win]+' s';
    const error=p.d-c.peak_spacing_m;
    $('strip').textContent=`Time ${t[time]} s  ·  ${c.windows[win]} samples  ·  Spacing ${p.d} m`;
    $('picks').textContent=`Picks at ${p.picks.map(i=>x[i]).join(' and ')} m  ·  Spacing ${p.d} m  ·  Error ${error>0?'+':''}${error} m`;
    $('bench').textContent=`At 60 s  ·  ${c.windows[win]} samples  ·  Mean error magnitude ${Number(stats[win].mae_m).toFixed(2)} m  ·  90th percentile ${Number(stats[win].p90_m)} m`;
    rows.forEach((tr,i)=>tr.classList.toggle('active',i===win));
    record();trace(p);sensitivity();
  }
  for(const id of ['slice','profileTime','samples','choice','clip','zoom','pan']){
    $(id).oninput=e=>{
      const v=Number(e.target.value);hover=null;
      if(id==='samples'||id==='choice')win=v;
      else if(id==='clip')limit=v;
      else if(id==='zoom'){zoom=v;pan=0}
      else if(id==='pan')pan=v;
      else time=v;
      display();
    };
  }
  $('reset').onclick=()=>{time=mid;win=initial;limit=120;zoom=1;pan=0;hover=null;display()};
  $('center').onclick=()=>{time=mid;display()};
  rows.forEach((row,i)=>{row.onclick=()=>{win=i;display()};row.title='Select '+c.windows[i]+' samples'});
  for(const id of ['record','profile','sensitivity']){
    const cv=$(id+'Canvas');
    function position(e){
      const r=cv.getBoundingClientRect(),b=boxes[id],px=e.clientX-r.left,py=e.clientY-r.top;
      if(px<b.L||px>b.R||py<b.T||py>b.B)return null;
      return {id,x:b.atX(px),y:b.atY(py)};
    }
    const repaint=()=>id==='record'?record():id==='profile'?trace(profile()):sensitivity();
    cv.onpointermove=e=>{hover=position(e);repaint()};
    cv.onpointerleave=()=>{hover=null;repaint()};
    cv.onclick=e=>{
      const pt=position(e);if(!pt)return;
      if(id==='record')time=clamp(Math.round(pt.y/c.dt_s),guard,t.length-1-guard);
      if(id==='sensitivity')win=nearest(pt.x);
      hover=pt;display();
    };
  }
  window.addEventListener('resize',display);
  display();
})();
