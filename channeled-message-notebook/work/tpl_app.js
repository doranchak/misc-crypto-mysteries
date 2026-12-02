(function(){
"use strict";
const D = window.DATA;
const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const CLASSNAME = {W:"ordinary English spelling", P:"invented (sound) spelling", U:"probably a word, guessed", S:"letter string (no word)"};
const CONF = ["", "guess", "medium", "high"];
const PHX = new Set("PHOENIX".split(""));

/* ---------- decoder (same costs as work/decoder.py) ---------- */
const VOW = new Set("AEIOUY".split("")), SOFT = new Set("LRNMHWY".split(""));
const PAIRS = D.pairs;
function subC(a,b){ if(a===b) return 0; if(VOW.has(a)&&VOW.has(b)) return .4; return PAIRS[a+b] ?? PAIRS[b+a] ?? 1.2; }
const delC = e => VOW.has(e) ? .45 : SOFT.has(e) ? .6 : .9;
const insC = k => k === "E" ? .6 : 1.0;
const DIGR = [["CK","K"],["QU","KW"],["PH","F"],["WH","W"],["SH","H"],["TH","T"],["TH","F"],["CH","C"],["GH",""],["TION","SHN"],["OO","O"],["EE","E"],["EA","E"],["AY","A"],["OW","O"]];
function variants(w){
  let out = new Set([w]);
  for (const [a,b] of DIGR) for (const v of [...out]) if (v.includes(a)) out.add(v.split(a).join(b));
  for (const v of [...out]) {
    out.add([...v].filter((c,i)=> i===0 || c!==v[i-1]).join(""));
    if (v.length>3 && v.endsWith("E")) out.add(v.slice(0,-1));
  }
  return out;
}
function dist(k,e){
  const n=k.length, m=e.length; let prev = new Array(m+1).fill(0);
  for (let j=1;j<=m;j++) prev[j]=prev[j-1]+delC(e[j-1]);
  for (let i=1;i<=n;i++){
    const cur=new Array(m+1); cur[0]=prev[0]+insC(k[i-1]);
    for (let j=1;j<=m;j++) cur[j]=Math.min(prev[j-1]+subC(k[i-1],e[j-1]), prev[j]+insC(k[i-1]), cur[j-1]+delC(e[j-1]));
    prev=cur;
  }
  return prev[m];
}
const KID = new Set(D.kid);
const VAR = D.vocab.map(w => [w, [...variants(w)]]);
function rank(tok, top){
  tok = tok.toUpperCase().replace(/[^A-Z]/g,""); if(!tok) return [];
  const res=[];
  for (const [w,vs] of VAR){
    if (Math.abs(w.length-tok.length) > Math.max(4,tok.length)) continue;
    let pen = (w[0]!==tok[0] && subC(tok[0],w[0])>.6 && !["TH","WH","QU","SH","CH","PH"].includes(w.slice(0,2))) ? .8 : 0;
    let d = Infinity; for (const v of vs) d = Math.min(d, dist(tok,v));
    res.push([Math.round((d+pen+(KID.has(w)?0:.15))*100)/100, w]);
  }
  res.sort((a,b)=>a[0]-b[0]||a[1].localeCompare(b[1]));
  return res.slice(0, top||8);
}

/* ---------- colour-coded text ---------- */
let showG = true, showX = false, selEl = null;
function wordHTML(w, cls){
  if (!showX || cls!=="S") return esc(w);
  return [...w].map(c => PHX.has(c) ? "<b>"+c+"</b>" : c).join("");
}
function renderText(){
  const box = $("#text"); box.innerHTML = "";
  box.classList.toggle("hideg", !showG);
  D.sentences.forEach((toks, si) => {
    const div = document.createElement("div"); div.className = "sent";
    div.innerHTML = '<span class="no">'+(si+1)+'</span>';
    toks.forEach((t, ti) => {
      const [w, cls, gloss, conf] = t;
      const el = document.createElement("span"); el.className = "tk "+cls;
      el.innerHTML = '<span class="w">'+wordHTML(w,cls)+'</span><span class="g">'+(cls==="S"?"&nbsp;":esc(gloss||"")+(cls==="U"&&gloss?"":""))+'</span>';
      el.title = CLASSNAME[cls] + (gloss ? " — " + gloss : "");
      el.onclick = () => pick(el, si, ti);
      div.appendChild(el);
    });
    const tr = D.sentGloss[si+1];
    if (tr) { const p=document.createElement("div"); p.className="tr"; p.textContent = "→ " + tr[1]; div.appendChild(p); }
    box.appendChild(div);
  });
}
function pick(el, si, ti){
  if (selEl) selEl.classList.remove("sel"); selEl = el; el.classList.add("sel");
  const [w, cls, gloss, conf] = D.sentences[si][ti];
  let h = '<b class="mono">'+esc(w)+'</b> — sentence '+(si+1)+', '+CLASSNAME[cls];
  if (gloss) h += '. My reading: <b>'+esc(gloss)+'</b>' + (conf!=null && conf>0 ? ' ('+CONF[conf]+' confidence)' : '');
  if (cls==="S") {
    const n = [...w].filter(c=>PHX.has(c)).length;
    h += '. '+n+' of its '+w.length+' letters are letters of PHOENIX.';
  }
  const r = rank(w, 6);
  h += '<div class="small muted" style="margin-top:4px">Decoder suggestions (context-free, lower = closer):</div><div class="cands">' +
       r.map(([d,x]) => '<span class="cand'+(gloss && gloss.toUpperCase().split(/[^A-Z]+/).includes(x)?' mine':'')+'">'+x.toLowerCase()+' '+d+'</span>').join("") + '</div>';
  $("#detail").innerHTML = h;
}
$("#tgG").onchange = e => { showG = e.target.checked; renderText(); };
$("#tgX").onchange = e => { showX = e.target.checked; renderText(); };
renderText();

/* ---------- letter-frequency chart ---------- */
function chart(){
  const host = $("#freqchart"); const A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ".split("");
  const series = [["strings", D.freq.S, "var(--s1)"], ["readable words", D.freq.PW, "var(--s3)"], ["English", D.freq.eng, "var(--s2)"]];
  const W = Math.max(640, host.clientWidth-28), H = 230, L = 34, B = 22, T = 8;
  const max = 0.16, bw = (W-L-8)/26, gw = bw*0.82/3;
  let s = '<svg width="'+W+'" height="'+H+'" role="img" aria-label="Letter frequencies">';
  for (let v=0; v<=max+1e-9; v+=0.04){ const y=T+(H-T-B)*(1-v/max); s+='<line class="grid" x1="'+L+'" x2="'+(W-4)+'" y1="'+y+'" y2="'+y+'"/><text x="'+(L-4)+'" y="'+(y+4)+'" text-anchor="end">'+Math.round(v*100)+'%</text>'; }
  A.forEach((c,i) => {
    const x0 = L + i*bw + bw*0.09;
    series.forEach(([name,f,col],k) => {
      const v=f[c]||0, h=(H-T-B)*Math.min(v,max)/max;
      s+='<rect x="'+(x0+k*gw)+'" y="'+(H-B-h)+'" width="'+(gw-1)+'" height="'+h+'" fill="'+col+'" rx="1"><title>'+c+' — '+name+': '+(v*100).toFixed(1)+'%</title></rect>';
    });
    s+='<text x="'+(x0+1.5*gw)+'" y="'+(H-6)+'" text-anchor="middle" style="font-weight:'+(PHX.has(c)?'700':'400')+'">'+c+'</text>';
  });
  s+='<line class="axis" x1="'+L+'" x2="'+(W-4)+'" y1="'+(H-B)+'" y2="'+(H-B)+'"/></svg>';
  host.innerHTML = s;
}
chart(); addEventListener("resize", chart);

/* ---------- decoder tool ---------- */
$("#decBtn").onclick = () => {
  const toks = $("#decIn").value.toUpperCase().split(/[^A-Z]+/).filter(Boolean).slice(0,30);
  $("#decOut").innerHTML = toks.map(t => '<div><b class="mono">'+t+'</b> <span class="cands" style="display:inline-flex">'+rank(t,6).map(([d,x])=>'<span class="cand">'+x.toLowerCase()+' '+d+'</span>').join("")+'</span></div>').join("") || "&nbsp;";
};

/* ---------- encoder: English -> beginning-writer spelling ---------- */
const SIGHT = new Set("I A AM THE TO NO MOM CAT LIKE WILL GOING HELP DONT MY".split(" "));
function kidWord(w, o){
  const up = w.toUpperCase().replace(/[^A-Z]/g,""); if (!up) return w;
  if (o.sight && SIGHT.has(up)) return up;
  let s = up;
  s = s.replace(/TION/g,"SHN").replace(/CK/g,"K").replace(/QU/g,"KW").replace(/PH/g,"F").replace(/WH/g,"W").replace(/SH/g,"H")
       .replace(/TH/g,"T").replace(/GH/g,"").replace(/C(?=[EIY])/g,"S").replace(/C/g,"K");
  s = s.replace(/EE|EA/g,"E").replace(/OO/g,"O").replace(/AI|AY/g,"A").replace(/OA|OW/g,"O").replace(/IE/g,"I");
  s = s.replace(/([AEIOU])TT?(?=[AEIOU]|ER)/g,"$1D");        // flapped t: water -> WADER
  s = s.replace(/ER$/,"R");                                     // -er -> R
  s = s.replace(/([^AEIOU])I(?=[^AEIOU])/g,"$1E").replace(/^I(?=[^AEIOU])/,"E");   // short i -> E (fish -> FEH, is -> ES)
  s = s.replace(/N(?=[DTKPSG])/g,"");                           // nasal before a consonant drops (hands -> HADS)
  if (o.silentE && s.length>3) s = s.replace(/([^AEIOU])E$/,"$1");
  s = s.replace(/(.)\1+/g,"$1");
  s = s.replace(/^(.)([AEIOU])([^AEIOU]{2,})/, (m,a,b,c)=> o.vowels ? m : a+c);   // sometimes the vowel is skipped
  if (o.bd) s = s.replace(/D/g,"B");
  return s || up;
}
$("#encBtn").onclick = () => {
  const o = {sight: $("#eSight").checked, silentE: $("#eSilent").checked, bd: $("#eBD").checked, vowels: !$("#eVow").checked};
  $("#encOut").textContent = $("#encIn").value.split(/(\s+)/).map(w => /\s/.test(w) ? w : kidWord(w,o)).join("").toUpperCase();
};

/* ---------- letter-string generator (precommunicative writing) ---------- */
function rng(seed){ let x = seed>>>0 || 1; return () => (x = (x*1664525+1013904223)>>>0) / 4294967296; }
$("#genBtn").onclick = () => {
  const name = ($("#gName").value.toUpperCase().replace(/[^A-Z]/g,"")) || "PHOENIX";
  const fav = ($("#gFav").value.toUpperCase().replace(/[^A-Z]/g,"")) || "";
  const r = rng(parseInt($("#gSeed").value,10)||1); const pool = name.split(""), fv = fav.split("");
  const out = [];
  for (let i=0;i<12;i++){
    const len = 3 + Math.floor(r()*7); let w = "";
    if (r()<0.25){ const st=Math.floor(r()*Math.max(1,name.length-3)); w = name.slice(st, st+3+Math.floor(r()*3)); }
    while (w.length<len) w += (fv.length && r()<0.35) ? fv[Math.floor(r()*fv.length)] : pool[Math.floor(r()*pool.length)];
    out.push(w);
  }
  if (r()<0.5){ const k=1+Math.floor(r()*3); out.splice(4,0,...out.slice(0,k).reverse()); }
  $("#genOut").textContent = out.join(" ");
};
$("#decBtn").click(); $("#encBtn").click(); $("#genBtn").click();
})();
