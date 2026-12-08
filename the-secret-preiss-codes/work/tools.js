// Interactive visualizers and encoder/decoder for "The Secret" (Preiss 1982) coded asides.
(function(){
const $=s=>document.querySelector(s);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));

/* ---------- data ---------- */
const ZIP='56555555559867483948584777594737747474733';
const GRAW=['@','#','$','%','¢',' ','&','*','”','?',':','¼',')','&','*','%','$','#'];
// IBM Selectric (US, 1970s) keyboard: [unshifted, shifted]
const SEL=[
 [['1','!'],['2','@'],['3','#'],['4','$'],['5','%'],['6','¢'],['7','&'],['8','*'],['9','('],['0',')'],['-','_'],['=','+']],
 [['q','Q'],['w','W'],['e','E'],['r','R'],['t','T'],['y','Y'],['u','U'],['i','I'],['o','O'],['p','P'],['½','¼']],
 [['a','A'],['s','S'],['d','D'],['f','F'],['g','G'],['h','H'],['j','J'],['k','K'],['l','L'],[';',':'],["'",'”']],
 [['z','Z'],['x','X'],['c','C'],['v','V'],['b','B'],['n','N'],['m','M'],[',',','],['.','.'],['/','?']]];
const SHIFT2BASE={},BASE2SHIFT={};
SEL.flat().forEach(([u,s])=>{ if(u!==s){SHIFT2BASE[s]=u;BASE2SHIFT[u]=s;} });
SHIFT2BASE['"']="'";
// IBM 029 keypunch (EBCDIC card code). Rows: 12,11,0,1..9
const H029={' ':[], '&':[12],'-':[11],'0':[0],'/':[0,1],
 '¢':[12,8,2],'.':[12,8,3],'<':[12,8,4],'(':[12,8,5],'+':[12,8,6],'|':[12,8,7],
 '!':[11,8,2],'$':[11,8,3],'*':[11,8,4],')':[11,8,5],';':[11,8,6],'¬':[11,8,7],
 ',':[0,8,3],'%':[0,8,4],'_':[0,8,5],'>':[0,8,6],'?':[0,8,7],
 ':':[8,2],'#':[8,3],'@':[8,4],"'":[8,5],'=':[8,6],'"':[8,7],'”':[8,7]};
for(let d=1;d<=9;d++) H029[String(d)]=[d];
'ABCDEFGHI'.split('').forEach((c,i)=>H029[c]=[12,i+1]);
'JKLMNOPQR'.split('').forEach((c,i)=>H029[c]=[11,i+1]);
'STUVWXYZ'.split('').forEach((c,i)=>H029[c]=[0,i+2]);
const ROWS=[12,11,0,1,2,3,4,5,6,7,8,9];
// 1982 Bell dial letters (no Q, no Z)
const DIAL={2:'ABC',3:'DEF',4:'GHI',5:'JKL',6:'MNO',7:'PRS',8:'TUV',9:'WXY'};
const L2D={}; Object.entries(DIAL).forEach(([d,s])=>s.split('').forEach(c=>L2D[c]=d)); L2D.Q='7'; L2D.Z='9';

/* ---------- 1. Selectric keyboard visualizer ---------- */
function drawKeyboard(hiKey){
  const el=$('#kbd'); if(!el) return;
  let h='';
  SEL.forEach((row,ri)=>{
    h+=`<div class="kr" style="margin-left:${ri*18}px">`;
    row.forEach(([u,s])=>{
      const on=hiKey!=null&&(s===hiKey||u===hiKey);
      const used=GRAW.includes(s);
      h+=`<div class="key${used?' used':''}${on?' cur':''}"><span class="s">${esc(s)}</span><span class="u">${esc(u)}</span></div>`;
    });
    h+='</div>';
  });
  el.innerHTML=h;
}
let gi=-1;
function stepGraw(d){
  const n=GRAW.length; gi=(gi+d+n)%n; if(GRAW[gi]===' ') gi=(gi+d+n)%n;
  const s=GRAW[gi]; drawKeyboard(s);
  let top='',bot='';
  GRAW.forEach((c,i)=>{const cls=i===gi?' class="hi"':''; top+=`<span${cls}>${c===' '?'&nbsp;':esc(c)}</span>`; const b=c===' '?' ':(SHIFT2BASE[c]||c); bot+=`<span${cls}>${b===' '?'&nbsp;':esc(b)}</span>`;});
  $('#kbdstrip').innerHTML=`<div class="strip">${top}</div><div class="strip mut">${bot}</div>`;
  $('#kbdinfo').textContent=`symbol ${gi+1}: “${s}” = Shift + “${SHIFT2BASE[s]}”`+(H029[s]?`   ·   IBM 029 punches ${H029[s].join('-')}`:'   ·   no IBM 029 card code');
}

/* ---------- 2. Hollerith card ---------- */
function cardSVG(text,target,info){
  const cols=Math.max(24,Math.min(80,text.length+2));
  const cw=14,rh=17,x0=34,y0=26,W=x0+cols*cw+14,H=y0+12*rh+18;
  let s=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Punched card"><rect x="1" y="1" width="${W-2}" height="${H-2}" rx="8" class="cardbg"/>`;
  ROWS.forEach((r,ri)=>{ s+=`<text x="${x0-8}" y="${y0+ri*rh+12}" text-anchor="end" class="rl">${r}</text>`; });
  const bad=[];
  [...text].forEach((c,ci)=>{
    const cx=x0+ci*cw; const code=H029[c]!==undefined?H029[c]:H029[c.toUpperCase()];
    s+=`<text x="${cx+5}" y="${y0-8}" text-anchor="middle" class="ct">${esc(c)}</text>`;
    if(code===undefined){ bad.push(c); s+=`<rect x="${cx}" y="${y0}" width="10" height="${12*rh-4}" class="nocode"/>`; return; }
    ROWS.forEach((r,ri)=>{
      const y=y0+ri*rh;
      if(code.includes(r)) s+=`<rect x="${cx}" y="${y+2}" width="10" height="${rh-6}" rx="1.5" class="hole"><title>${esc(c)}: ${code.join('-')}</title></rect>`;
      else if(r>=0) s+=`<text x="${cx+5}" y="${y+12}" text-anchor="middle" class="dg">${r}</text>`;
    });
  });
  s+='</svg>';
  $(target).innerHTML=s;
  if(info) $(info).textContent=bad.length?`No IBM 029 card code for: ${[...new Set(bad)].join(' ')}`:'Every character has an IBM 029 card code.';
}

/* ---------- 3. Phone keypad visualizer for the ZIP string ---------- */
const KP=[['1','2','3'],['4','5','6'],['7','8','9'],['*','0','#']];
let zi=-1, zt=null;
function drawKeypad(){
  const el=$('#keypad'); if(!el) return;
  const cnt={}; [...ZIP].forEach(d=>cnt[d]=(cnt[d]||0)+1);
  const mx=Math.max(...Object.values(cnt));
  const cur=zi>=0?ZIP[zi]:null, prev=zi>0?ZIP[zi-1]:null;
  let h='';
  KP.forEach(row=>row.forEach(k=>{
    const c=cnt[k]||0, a=c?0.12+0.75*c/mx:0;
    h+=`<div class="pk${k===cur?' cur':''}${k===prev&&k!==cur?' prev':''}" style="--a:${a}"><b>${k}</b><small>${DIAL[k]||(k==='0'?'OPER':'')}</small><i>${c?c+'×':''}</i></div>`;
  }));
  el.innerHTML=h;
  let strip='';
  [...ZIP].forEach((d,i)=>{strip+=`<span class="${i===zi?'hi':''}${i===29?' brk':''}">${d}</span>`;});
  $('#zipstrip').innerHTML=strip;
  $('#zipinfo').textContent=zi<0?'Press Step or Play.':`digit ${zi+1}/41 = ${ZIP[zi]}  ·  dial letters ${DIAL[ZIP[zi]]||'—'}`;
}
function zipStep(d){ zi=(zi+d+ZIP.length)%ZIP.length; drawKeypad(); }
function zipPlay(){ if(zt){clearInterval(zt);zt=null;$('#zplay').textContent='Play';return;} $('#zplay').textContent='Pause'; zt=setInterval(()=>zipStep(1),450); }

/* ---------- 4. pattern tester for the grawlix ---------- */
function testPattern(){
  const raw=$('#pguess').value.toUpperCase().replace(/[^A-Z]/g,'');
  const syms=GRAW.filter(c=>c!==' ');
  const out=$('#pout');
  if(raw.length!==syms.length){ out.innerHTML=`<span class="bad">Needs exactly ${syms.length} letters (5 + 12); you gave ${raw.length}.</span>`; return; }
  const m={},inv={}; const clash=[];
  syms.forEach((s,i)=>{const c=raw[i];
    if(m[s]&&m[s]!==c) clash.push(`${s} is already ${m[s]}, cannot also be ${c}`);
    else if(inv[c]&&inv[c]!==s) clash.push(`${c} is already ${inv[c]}, cannot also be ${s}`);
    else {m[s]=c;inv[c]=s;}});
  out.innerHTML=clash.length?`<span class="bad">Does not fit:</span> ${esc(clash.slice(0,4).join('; '))}`:
    `<span class="ok">Fits the symbol pattern.</span> Key: ${esc(Object.entries(m).map(([s,c])=>s+'='+c).join('  '))}`;
}

/* ---------- 5. encoder / decoder ---------- */
function runTool(){
  const mode=$('#tmode').value, t=$('#tin').value; let o='';
  if(mode==='unshift') o=[...t].map(c=>SHIFT2BASE[c]||c).join('');
  else if(mode==='shift') o=[...t].map(c=>BASE2SHIFT[c.toLowerCase()]||BASE2SHIFT[c]||c).join('');
  else if(mode==='holl'){ o=[...t].map(c=>{const k=H029[c]!==undefined?H029[c]:H029[c.toUpperCase()];return `${c===' '?'␣':c}  ${k===undefined?'(no card code)':(k.length?k.join('-'):'(blank column)')}`;}).join('\n'); cardSVG(t.slice(0,80),'#tcard','#tcardinfo'); }
  else if(mode==='l2d') o=t.toUpperCase().replace(/[A-Z]/g,c=>L2D[c]);
  else if(mode==='d2l') o=[...t].map(c=>DIAL[c]?`[${DIAL[c]}]`:c).join('');
  else if(mode==='runs'){ const r=[]; t.replace(/(\d)\1*/g,m=>{r.push(m.length>1?`${m[0]}×${m.length}`:m);return m;}); o=r.join(' '); }
  else if(mode==='zip5'){ const d=t.replace(/\D/g,''); const g=[]; for(let i=0;i<d.length;i+=5) g.push(d.slice(i,i+5)); o=g.join(' '); }
  $('#tout').textContent=o;
  $('#tcardwrap').style.display=mode==='holl'?'':'none';
}


/* ---------- 6. 13th-casque note: every 13th word around the wheel ---------- */
const NOTEW='SOME CLUES HAVE BEEN FOUND OTHERS HAVE BEEN OVERLOOKED TO FIND THE TREASURE GROUND YOU MUST REFER TO A BOOK A PUZZLE IS YET TO BE SOLVED DIRECTING TO A PLACE SOME THINKING THAT IS ALL NOW BEGINS THE RACE GOOD LUCK JM'.split(' ');
let wk=0;
function wheelDraw(){
  const el=$('#wheel'); if(!el) return;
  const n=$('#wsig').checked?NOTEW.length:NOTEW.length-3;
  const picks=[]; let pos=0;
  for(let i=0;i<wk;i++){ pos=(pos+12)%n+1; picks.push(pos); }
  let h='';
  NOTEW.forEach((w,i)=>{
    const k=i+1, inn=k<=n, pi=picks.indexOf(k), last=picks.length&&picks[picks.length-1]===k;
    h+=`<span class="ww${inn?'':' out'}${pi>=0?' pick':''}${last?' cur':''}"><sup>${k}</sup>${w}${pi>=0?`<b>${pi+1}</b>`:''}</span>`;
  });
  el.innerHTML=h;
  $('#winfo').textContent=wk?`${wk} pick(s), wheel of ${n} words: `+picks.map(k=>NOTEW[k-1]).join(' '):`Wheel of ${n} words. Press “Count 13”.`;
}

window.addEventListener('DOMContentLoaded',()=>{
  drawKeyboard(null); stepGraw(1);
  $('#kprev').onclick=()=>stepGraw(-1); $('#knext').onclick=()=>stepGraw(1);
  cardSVG(GRAW.join('')+'.','#card','#cardinfo');
  drawKeypad();
  $('#zprev').onclick=()=>zipStep(-1); $('#znext').onclick=()=>zipStep(1); $('#zplay').onclick=zipPlay;
  $('#pbtn').onclick=testPattern; $('#pguess').addEventListener('keydown',e=>{if(e.key==='Enter')testPattern();});
  if($('#wheel')){ $('#wnext').onclick=()=>{wk=Math.min(wk+1,43);wheelDraw();}; $('#wprev').onclick=()=>{wk=Math.max(wk-1,0);wheelDraw();}; $('#wreset').onclick=()=>{wk=0;wheelDraw();}; $('#wsig').onchange=wheelDraw; wheelDraw(); }
  $('#tgo').onclick=runTool; $('#tmode').onchange=runTool; runTool();
});
})();
