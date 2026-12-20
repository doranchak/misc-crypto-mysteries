// ---------- geometry helpers
function bbox(s){
  if(s.t==="rect") return {x:s.x,y:s.y,w:s.w,h:s.h};
  if(s.t==="ell") return {x:s.cx-s.rx,y:s.cy-s.ry,w:2*s.rx,h:2*s.ry};
  let xs=s.pts.map(p=>p[0]), ys=s.pts.map(p=>p[1]);
  let x0=Math.min(...xs),y0=Math.min(...ys); return {x:x0,y:y0,w:Math.max(...xs)-x0,h:Math.max(...ys)-y0};
}
function area(s){
  if(s.t==="rect") return s.w*s.h;
  if(s.t==="ell") return s.ring? 2*Math.PI*Math.max(s.rx,s.ry)*14 : Math.PI*s.rx*s.ry;
  let a=0; const p=s.pts; for(let i=0;i<p.length;i++){const j=(i+1)%p.length; a+=p[i][0]*p[j][1]-p[j][0]*p[i][1];} return Math.abs(a/2);
}
function hit(s,x,y){
  if(s.t==="rect") return x>=s.x&&x<=s.x+s.w&&y>=s.y&&y<=s.y+s.h;
  if(s.t==="ell"){const dx=(x-s.cx)/s.rx, dy=(y-s.cy)/s.ry, q=Math.sqrt(dx*dx+dy*dy);
    return s.ring? Math.abs(q-1)*Math.min(s.rx,s.ry)<14 : q<=1;}
  let c=false; const p=s.pts;
  for(let i=0,j=p.length-1;i<p.length;j=i++){
    if(((p[i][1]>y)!==(p[j][1]>y)) && (x < (p[j][0]-p[i][0])*(y-p[i][1])/(p[j][1]-p[i][1])+p[i][0])) c=!c;}
  return c;
}
const NS="http://www.w3.org/2000/svg";
function shapeEl(s,cls){
  let el;
  if(s.t==="rect"){el=document.createElementNS(NS,"rect");el.setAttribute("x",s.x);el.setAttribute("y",s.y);el.setAttribute("width",s.w);el.setAttribute("height",s.h);el.setAttribute("rx",3);}
  else if(s.t==="ell"){el=document.createElementNS(NS,"ellipse");el.setAttribute("cx",s.cx);el.setAttribute("cy",s.cy);el.setAttribute("rx",s.rx);el.setAttribute("ry",s.ry);}
  else {el=document.createElementNS(NS,"polygon");el.setAttribute("points",s.pts.map(p=>p.join(",")).join(" "));}
  if(cls) el.setAttribute("class",cls);
  return el;
}

// ---------- state
const img=document.getElementById("page"), svg=document.getElementById("ov");
const outlines=document.getElementById("outlines"), activeg=document.getElementById("activeg");
const dim=document.getElementById("dim"), spothole=document.getElementById("spothole");
const loupe=document.getElementById("loupe"), stage=document.getElementById("stage");
const opts={outlines:true, spotlight:true, loupe:false};
let active=null, pinned=false, flipUser=null;

function enabled(r){return GROUPS[r.g].on;}
function ordered(){return REG.filter(enabled);}

// ---------- toolbar
const tb=document.getElementById("toolbar");
function mkCheck(label,checked,onchange,sw){
  const l=document.createElement("label"); const c=document.createElement("input"); c.type="checkbox"; c.checked=checked;
  c.addEventListener("change",()=>onchange(c.checked)); l.appendChild(c);
  if(sw){const s=document.createElement("span");s.className="sw";s.style.background=sw;l.appendChild(s);}
  l.appendChild(document.createTextNode(label)); tb.appendChild(l); return c;
}
for(const [k,g] of Object.entries(GROUPS)) g.box=mkCheck(g.label,g.on,v=>{g.on=v;drawOutlines();fillJump();if(active&&!enabled(active)){setActive(null,false);}},g.hex);
function enableGroup(k){const g=GROUPS[k]; if(!g.on){g.on=true;g.box.checked=true;drawOutlines();fillJump();}}
tb.appendChild(Object.assign(document.createElement("span"),{className:"sep"}));
mkCheck("outlines",opts.outlines,v=>{opts.outlines=v;drawOutlines();});
mkCheck("spotlight",opts.spotlight,v=>{opts.spotlight=v;drawActive();});
mkCheck("loupe (3×)",opts.loupe,v=>{opts.loupe=v;if(!v)loupe.style.display="none";});

function drawOutlines(){
  outlines.innerHTML="";
  if(!opts.outlines) return;
  for(const r of REG){ if(!enabled(r)) continue;
    const el=shapeEl(r.s,"ol"); el.setAttribute("stroke",GROUPS[r.g].hex); outlines.appendChild(el);}
}
function drawActive(){
  activeg.innerHTML=""; spothole.innerHTML="";
  if(!active){dim.style.display="none";return;}
  const el=shapeEl(active.s,"act"+(pinned?" pinned":"")); activeg.appendChild(el);
  if(opts.spotlight){
    let hs=active.s;
    if(hs.t==="ell"&&hs.ring){ const ring=shapeEl(hs); ring.setAttribute("fill","none"); ring.setAttribute("stroke","black"); ring.setAttribute("stroke-width","26"); spothole.appendChild(ring);}
    else { const h=shapeEl(hs); h.setAttribute("fill","black"); spothole.appendChild(h);}
    dim.style.display="";
  } else dim.style.display="none";
}

// ---------- panel
const $=id=>document.getElementById(id);
const zoom=$("zoom"), flipBox=$("flip");
function confLabel(c){return {high:"high confidence",medium:"medium confidence",low:"low confidence",na:"not text"}[c]||c;}
function setActive(r,pin){
  if(pin!==undefined) pinned=pin;
  active=r; flipUser=null;
  drawActive();
  if(!r){ $("p-name").textContent="Hover over the sheet"; $("p-tag").style.display="none"; $("p-conf").style.display="none";
    $("p-pin").textContent=""; ["p-glyphs","p-reading","p-en","p-notes"].forEach(i=>$(i).textContent="–"); drawZoom(null); syncRows(); return;}
  $("p-name").textContent=r.name;
  const t=$("p-tag"); t.style.display=""; t.textContent=GROUPS[r.g].label; t.style.background=GROUPS[r.g].hex;
  const c=$("p-conf"); c.style.display=""; c.className="conf "+r.conf; c.textContent=confLabel(r.conf);
  $("p-pin").textContent=pinned?"pinned (Esc to release)":"";
  $("p-glyphs").textContent=r.glyphs||"–";
  $("p-glyphs").className="v big "+(r.zh?"zh":"g");
  $("p-reading").textContent=r.reading||"–";
  $("p-en").textContent=r.en||"–";
  $("p-notes").textContent=r.notes||"–";
  flipBox.checked=!!r.flip;
  drawZoom(r);
  const sel=$("jump"); sel.value=r.id;
  syncRows();
}
function drawZoom(r){
  const ctx=zoom.getContext("2d"); const dpr=window.devicePixelRatio||1;
  const cssW=zoom.clientWidth||480;
  if(!r||!img.complete){zoom.width=cssW*dpr;zoom.height=60*dpr;zoom.style.height="60px";ctx.clearRect(0,0,zoom.width,zoom.height);$("p-dims").textContent="";return;}
  const flip=flipBox.checked;
  const b=bbox(r.s), pad=6;
  let x=Math.max(0,b.x-pad), y=Math.max(0,b.y-pad), w=Math.min(img.naturalWidth,b.x+b.w+pad)-x, h=Math.min(img.naturalHeight,b.y+b.h+pad)-y;
  // segment layout
  let segs=[], layout="single";
  let grid=null;
  if(h>w*4.5){ // tall column -> strips laid out in a grid, chosen to maximise zoom
    const maxHc=620, g=8; let best=null;
    for(let n=3;n<=24;n++) for(let rows=1;rows<=3;rows++){
      const cols=Math.ceil(n/rows); if(cols*rows-n>=cols) continue;
      const sh=Math.ceil(h/n);
      const sc=Math.min((cssW-g*(cols-1))/(w*cols),(maxHc-g*(rows-1))/(sh*rows));
      if(!best||sc>best.sc+1e-6) best={n,rows,cols,sh,sc};
    }
    for(let i=0;i<best.n;i++){const sy=y+i*best.sh; if(sy>=y+h) break; segs.push({x,y:sy,w,h:Math.min(best.sh,y+h-sy)});}
    grid=best; layout="cols";
  } else if(w>h*6){ // wide line -> stacked rows, row count chosen to maximise zoom
    let n=2, bs=0; for(let k=2;k<=6;k++){const sc=Math.min(cssW/Math.ceil(w/k),(640-8*(k-1))/(h*k)); if(sc>bs){bs=sc;n=k;}}
    const sw=Math.ceil(w/n);
    for(let i=0;i<n;i++){const sx=x+i*sw; segs.push({x:sx,y,w:Math.min(sw,x+w-sx),h});}
    if(flip) segs.reverse();
    layout="rows";
  } else segs=[{x,y,w,h}];
  const gap=8, maxH=560;
  let scale, outW, outH;
  if(layout==="cols"){ scale=grid.sc; outW=cssW; outH=grid.rows*grid.sh*scale+gap*(grid.rows-1); }
  else if(layout==="rows"){ const sw=Math.max(...segs.map(q=>q.w)); scale=Math.min(cssW/sw, (640-gap*(segs.length-1))/(h*segs.length)); outW=cssW; outH=segs.length*h*scale+gap*(segs.length-1); }
  else { scale=Math.min(cssW/w, maxH/h, 6); outW=cssW; outH=h*scale; }
  zoom.width=Math.round(outW*dpr); zoom.height=Math.round(outH*dpr); zoom.style.height=outH+"px";
  ctx.setTransform(dpr,0,0,dpr,0,0); ctx.fillStyle="#fff"; ctx.fillRect(0,0,outW,outH);
  ctx.imageSmoothingQuality="high";
  segs.forEach((s,i)=>{
    let dx,dy,dw=s.w*scale,dh=s.h*scale;
    if(layout==="cols"){dx=(i%grid.cols)*(w*scale+gap);dy=Math.floor(i/grid.cols)*(grid.sh*scale+gap);}
    else if(layout==="rows"){dx=0;dy=i*(h*scale+gap);}
    else {dx=(outW-dw)/2;dy=0;}
    ctx.save();
    if(flip){ctx.translate(dx+dw,dy);ctx.scale(-1,1);ctx.drawImage(img,s.x,s.y,s.w,s.h,0,0,dw,dh);}
    else ctx.drawImage(img,s.x,s.y,s.w,s.h,dx,dy,dw,dh);
    ctx.restore();
    if(layout!=="single"){ctx.fillStyle="rgba(0,0,0,.45)";ctx.font="11px system-ui";ctx.fillText(String(i+1),dx+3,dy+12);}
  });
  $("p-dims").textContent=`${Math.round(scale*10)/10}× · ${layout==="cols"?"column cut into strips, read strip 1 → "+segs.length+", top→bottom":layout==="rows"?"line cut into "+segs.length+" rows"+(flip?" (mirrored: now reads left→right)":""):""}`;
}
flipBox.addEventListener("change",()=>{ if(active) drawZoom(active); });
window.addEventListener("resize",()=>{ if(active) drawZoom(active); });

// ---------- hover / click on the stage
function evtXY(e){
  const rc=svg.getBoundingClientRect();
  const cx=(e.touches?e.touches[0].clientX:e.clientX), cy=(e.touches?e.touches[0].clientY:e.clientY);
  return {x:(cx-rc.left)/rc.width*IMG_W, y:(cy-rc.top)/rc.height*IMG_H, px:cx-rc.left, py:cy-rc.top, rc};
}
function pick(x,y){
  let best=null, ba=Infinity;
  for(const r of REG){ if(!enabled(r)) continue; if(hit(r.s,x,y)){const a=area(r.s); if(a<ba){ba=a;best=r;}}}
  return best;
}
svg.addEventListener("mousemove",e=>{
  const p=evtXY(e);
  if(!pinned){ const r=pick(p.x,p.y); if(r!==active) setActive(r); }
  if(opts.loupe) drawLoupe(p);
});
svg.addEventListener("mouseleave",()=>{ loupe.style.display="none"; if(!pinned) setActive(null); });
svg.addEventListener("click",e=>{
  const p=evtXY(e); const r=pick(p.x,p.y);
  if(pinned && (r===active||!r)) { setActive(r,false); }
  else setActive(r, !!r);
});
document.addEventListener("keydown",e=>{
  if(e.target.tagName==="SELECT"||e.target.tagName==="INPUT") { if(e.key!=="Escape") return; }
  if(e.key==="Escape"){ if(pinned){pinned=false; drawActive(); $("p-pin").textContent="";} else setActive(null); }
  else if(e.key==="ArrowRight"||e.key==="ArrowLeft"){ step(e.key==="ArrowRight"?1:-1); e.preventDefault(); }
});
function step(d){
  const L=ordered(); if(!L.length) return;
  let i=active?L.indexOf(active):-1; i=(i+d+L.length)%L.length; setActive(L[i],true);
}
$("prev").onclick=()=>step(-1); $("next").onclick=()=>step(1);
function fillJump(){
  const sel=$("jump"); sel.innerHTML="";
  const o0=document.createElement("option"); o0.value=""; o0.textContent="— jump to a region —"; sel.appendChild(o0);
  for(const [k,g] of Object.entries(GROUPS)){
    if(!g.on) continue;
    const og=document.createElement("optgroup"); og.label=g.label; sel.appendChild(og);
    for(const r of REG.filter(q=>q.g===k)){const o=document.createElement("option"); o.value=r.id; o.textContent=r.name; og.appendChild(o);}
  }
  if(active) sel.value=active.id;
}
$("jump").addEventListener("change",e=>{ const r=REG.find(q=>q.id===e.target.value); if(r) setActive(r,true); });

// ---------- loupe
function drawLoupe(p){
  const W=220, k=3; // css px; k = magnification relative to the on-screen image
  const ctx=loupe.getContext("2d"); ctx.setTransform(2,0,0,2,0,0);
  ctx.fillStyle="#fff"; ctx.fillRect(0,0,W,W);
  // magnify relative to the displayed size: k× the on-screen scale
  const zx=p.x-(W/2)/(k*p.rc.width/IMG_W), zy=p.y-(W/2)/(k*p.rc.height/IMG_H);
  const zw=W/(k*p.rc.width/IMG_W), zh=W/(k*p.rc.height/IMG_H);
  ctx.imageSmoothingQuality="high";
  ctx.drawImage(img,zx,zy,zw,zh,0,0,W,W);
  ctx.strokeStyle="rgba(255,0,80,.6)"; ctx.beginPath(); ctx.moveTo(W/2-8,W/2);ctx.lineTo(W/2+8,W/2);ctx.moveTo(W/2,W/2-8);ctx.lineTo(W/2,W/2+8);ctx.stroke();
  let lx=p.px+24, ly=p.py-W-24;
  if(lx+W>p.rc.width) lx=p.px-W-24; if(ly<0) ly=p.py+24;
  loupe.style.left=lx+"px"; loupe.style.top=ly+"px"; loupe.style.display="block";
}

// ---------- transcript table
const tbody=document.querySelector("#tx tbody");
function syncRows(){ for(const tr of tbody.rows) tr.classList.toggle("rowhov", !!active && tr.dataset.id===active.id); }
function fillTable(){
  let n=0;
  for(const r of REG){
    if(r.g==="drawing") continue;
    const tr=document.createElement("tr"); tr.dataset.id=r.id;
    const isZh = !!r.zh;
    tr.innerHTML=`<td>${++n}</td><td><span class="tag" style="background:${GROUPS[r.g].hex}">${GROUPS[r.g].label}</span><br>${r.name}</td>`+
      `<td class="${isZh?'zh':'g'}"></td><td></td><td></td><td><span class="conf ${r.conf}">${r.conf==="na"?"n/a":r.conf}</span></td>`;
    tr.cells[2].textContent=r.glyphs; tr.cells[3].textContent=r.reading; tr.cells[4].textContent=r.en;
    tr.addEventListener("mouseenter",()=>{ if(!pinned) setActive(GROUPS[r.g].on?r:null); });
    tr.addEventListener("click",()=>{ enableGroup(r.g); setActive(r,true); document.getElementById("explorer").scrollIntoView({behavior:"smooth"}); });
    tbody.appendChild(tr);
  }
  tbody.addEventListener("mouseleave",()=>{ if(!pinned) setActive(null); });
}

// ---------- init
function init(){ drawOutlines(); fillJump(); fillTable(); setActive(null); }
if(img.complete) init(); else img.addEventListener("load",init);
