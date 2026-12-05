#!/usr/bin/env python3
"""Build index.html for the D&D Vigenere report from results.json (run solve.py first)."""
import json, os, html

HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, 'results.json')))
PAGE_LINES = [l.strip() for l in open(os.path.join(HERE, 'ct.txt')) if l.strip()]
DATA = {'ct': R['ciphertext'], 'pieces': R['pieces'], 'lines': PAGE_LINES, 'tags': R['tags'],
        'grid': R['grid_rows_z_cols_q']}

KEYS = ['NAMI', 'TREASURES', 'ASINGLETEAR', 'FIRSTLOVE', 'GRANDZOO', 'TERRIBLECOLD', 'LEMON',
        'EARLYDEATH', 'SHOWANDTELL']


def story_html():
    """Readable story: dialogue lines, tags shown as small coordinate badges."""
    toks = R['story_with_tags'].split()
    out = []
    for t in toks:
        if set(t) <= {'Z', 'Q'}:
            z, q = t.count('Z'), t.count('Q')
            out.append(f'<span class="tag" data-z="{z}" data-q="{q}" title="{t}: {z} Z, {q} Q">{z},{q}</span>')
        else:
            out.append(html.escape(t))
    return ' '.join(out)


def piece_rows():
    rows = []
    for i, p in enumerate(R['pieces']):
        if p['key'] is None:
            rows.append(f'<tr class="sep" data-i="{i}"><td class="n">{p["start"]}–{p["end"]}</td><td class="muted">separator</td>'
                        f'<td><code>{p["ct"]}</code></td><td class="muted">does not decrypt under any key</td></tr>')
            continue
        words = []
        for w in p['words'].split():
            if set(w) <= {'Z', 'Q'}:
                words.append(f'<span class="zq">{w}</span>')
            else:
                words.append(w)
        ki = KEYS.index(p['key'])
        rows.append(f'<tr data-i="{i}"><td class="n">{p["start"]}–{p["end"]}</td>'
                    f'<td><span class="kchip k{ki}">{p["key_spaced"]}</span></td>'
                    f'<td><code class="ctc">{p["ct"]}</code></td><td>{" ".join(words)}</td></tr>')
    return '\n'.join(rows)


def grid_html():
    g = R['grid_rows_z_cols_q']
    h = ['<table class="grid"><tr><th></th>' + ''.join(f'<th>{q} Q</th>' for q in range(1, 5)) + '</tr>']
    for z, row in enumerate(g, 1):
        h.append(f'<tr><th>{z} Z</th>' + ''.join(f'<td data-z="{z}" data-q="{q}">{w}</td>' for q, w in enumerate(row, 1)) + '</tr>')
    h.append('</table>')
    return '\n'.join(h)


CSS = r"""
:root{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;
 --accent:#7a3e9d;--blue:#2a6f97;--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;
 --mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
 --k0:#2a6f97;--k1:#b4532a;--k2:#2f7d4f;--k3:#a0306a;--k4:#7a5c00;--k5:#5b4fc4;--k6:#7d8f00;--k7:#8a3b3b;--k8:#00827f}
@media (prefers-color-scheme:dark){:root{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;
 --soft:#22272c;--accent:#c79be3;--blue:#6db3dc;--good:#6cc08b;--good-soft:#1c3025;--warn:#e0b050;--warn-soft:#3a3018;
 --k0:#6db3dc;--k1:#e8915f;--k2:#6cc08b;--k3:#e383b4;--k4:#d8b84a;--k5:#a59cf0;--k6:#b9cc4a;--k7:#e08a8a;--k8:#4fd1cc}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header,main{max-width:1180px;margin:0 auto;padding:0 22px}
header{padding-top:28px}
h1{font-size:27px;margin:0 0 4px;letter-spacing:-.01em}
h2{font-size:21px;margin:0 0 8px}
h3{font-size:16px;margin:22px 0 6px}
.sub{color:var(--muted);font-size:14px}
section{margin-top:40px}
a{color:var(--blue)}
.status{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:12px}
.muted{color:var(--muted)} .small{font-size:13px}
code{font-family:var(--mono);background:var(--soft);padding:1px 5px;border-radius:4px;font-size:13px}
code.ctc{word-break:break-all}
.story{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 22px;font-size:17px;line-height:1.9}
.story .tag{display:inline-block;font:600 11px var(--mono);color:var(--accent);border:1px solid var(--accent);border-radius:4px;padding:0 4px;vertical-align:3px;cursor:pointer}
.story .tag.on,.grid td.on{background:var(--accent);color:var(--panel)}
.twocol{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:24px;align-items:start}
@media (max-width:860px){.twocol{grid-template-columns:1fr}}
table{border-collapse:collapse;background:var(--panel);border:1px solid var(--line);border-radius:8px;overflow:hidden;font-size:14px}
th,td{padding:5px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}
tr:last-child td{border-bottom:0}
td.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap;color:var(--muted)}
table.pieces tr{cursor:pointer}
table.pieces tr.sel td{background:var(--good-soft)}
table.pieces tr.sep td{color:var(--muted)}
.zq{font:600 12px var(--mono);color:var(--accent)}
.kchip{font:600 12px var(--mono);white-space:nowrap;border-left:4px solid;padding-left:6px}
.k0{border-color:var(--k0);color:var(--k0)} .k1{border-color:var(--k1);color:var(--k1)} .k2{border-color:var(--k2);color:var(--k2)}
.k3{border-color:var(--k3);color:var(--k3)} .k4{border-color:var(--k4);color:var(--k4)} .k5{border-color:var(--k5);color:var(--k5)}
.k6{border-color:var(--k6);color:var(--k6)} .k7{border-color:var(--k7);color:var(--k7)} .k8{border-color:var(--k8);color:var(--k8)}
table.grid td,table.grid th{text-align:center;padding:9px 14px}
table.grid td{font:600 15px var(--mono);cursor:pointer}
table.grid th{text-transform:none}
.reading{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px 18px;font:15px/1.9 var(--mono)}
.reading b{color:var(--accent)}
figure{margin:0}
figure img{width:100%;height:auto;border:1px solid var(--line);border-radius:8px;display:block;background:#fff}
figcaption{font-size:13px;color:var(--muted);margin-top:6px}
.note{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px}
.eq{font:15px var(--mono);background:var(--soft);border-radius:6px;padding:10px 14px;line-height:1.8}
/* visualizer */
.viz{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 16px;overflow-x:auto}
.vline{display:flex;gap:10px;margin:6px 0 12px}
.vline .ln{width:20px;flex:none;text-align:right;color:var(--muted);font-size:12px;padding-top:3px}
.vrows{font:14px/1.35 var(--mono);white-space:pre}
.vrow{display:block}
.vrow span{display:inline-block;width:1.25ch;text-align:center;cursor:default;border-radius:2px}
.vrow.c span{font-weight:600}
.vrow.k span{opacity:.75;font-size:12px}
.vrow.p span{color:var(--ink)}
.vrow span.sepc{color:var(--muted)!important;background:transparent!important;text-decoration:line-through}
.vrow span.zqc{opacity:.45}
.vrow span.hl{outline:2px solid var(--ink)}
.vrow span.dim{opacity:.18}
.ctl{display:flex;flex-wrap:wrap;gap:14px;align-items:center;margin:6px 0 10px;font-size:14px}
.legend{display:flex;flex-wrap:wrap;gap:8px 16px;font-size:13px;margin:6px 0 4px}
#tip{position:fixed;pointer-events:none;background:var(--ink);color:var(--bg);font:12px/1.4 var(--mono);padding:6px 8px;border-radius:6px;display:none;z-index:10;white-space:pre}
/* tools */
textarea{width:100%;height:150px;font:13px var(--mono);padding:8px 10px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink)}
.tool input{font:15px var(--mono);padding:5px 8px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink);width:220px}
.tool button{font:14px inherit;padding:6px 12px;border-radius:6px;border:1px solid var(--blue);background:var(--blue);color:#fff;cursor:pointer;margin:6px 6px 6px 0}
.tool button.alt{background:transparent;color:var(--blue)}
.out{white-space:pre-wrap;word-break:break-all;font:13px/1.5 var(--mono);background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:10px 12px;min-height:44px}
ol.steps li,ul.notes li{margin:8px 0}
footer{max-width:1180px;margin:50px auto 60px;padding:0 22px;font-size:13px;color:var(--muted)}
"""

JS = r"""
const D = __DATA__;
const KEYS = ['NAMI','TREASURES','ASINGLETEAR','FIRSTLOVE','GRANDZOO','TERRIBLECOLD','LEMON','EARLYDEATH','SHOWANDTELL'];
const A = c => c.charCodeAt(0)-65, L = n => String.fromCharCode(((n%26)+26)%26+65);
function vdec(c,k){let o='';for(let i=0;i<c.length;i++)o+=L(A(c[i])-A(k[i%k.length]));return o;}
function venc(p,k){let o='';for(let i=0;i<p.length;i++)o+=L(A(p[i])+A(k[i%k.length]));return o;}
// per-position info
const info=[];
D.pieces.forEach((p,pi)=>{for(let x=p.start;x<=p.end;x++){const j=x-p.start;
  info[x]={pi,key:p.key,ki:p.key?KEYS.indexOf(p.key):-1,kl:p.key?p.key[j%p.key.length]:'·',pl:p.key?p.pt[j]:'·',kidx:p.key?j%p.key.length:-1};}});
// build page view
const viz=document.getElementById('viz');let pos=0;
D.lines.forEach((line,li)=>{
  const wrap=document.createElement('div');wrap.className='vline';
  wrap.innerHTML=`<div class="ln">${li+1}</div>`;
  const rows=document.createElement('div');rows.className='vrows';
  const rc=document.createElement('div');rc.className='vrow c';
  const rk=document.createElement('div');rk.className='vrow k';
  const rp=document.createElement('div');rp.className='vrow p';
  for(let i=0;i<line.length;i++,pos++){
    const f=info[pos];
    for(const [row,ch] of [[rc,line[i]],[rk,f.kl],[rp,f.pl]]){
      const s=document.createElement('span');s.textContent=ch;s.dataset.x=pos;
      if(f.ki<0)s.classList.add('sepc');else s.style.color=`var(--k${f.ki})`;
      if(row===rp&&(f.pl==='Z'||f.pl==='Q')&&f.ki>=0)s.classList.add('zqc');
      row.appendChild(s);}
  }
  rows.append(rc,rk,rp);wrap.appendChild(rows);viz.appendChild(wrap);
});
const tip=document.getElementById('tip');
viz.addEventListener('mousemove',e=>{const s=e.target.closest('span[data-x]');if(!s){tip.style.display='none';return;}
  const x=+s.dataset.x,f=info[x],p=D.pieces[f.pi];
  tip.textContent=f.key?`position ${x}\ncipher ${D.ct[x]}  key ${f.kl} (letter ${f.kidx+1} of ${f.key})\nplain  ${f.pl}\npiece ${p.start}–${p.end}: ${p.words}`
                       :`position ${x}\nseparator ${p.ct} (${p.start}–${p.end})\nno key decrypts it`;
  tip.style.display='block';tip.style.left=(e.clientX+14)+'px';tip.style.top=(e.clientY+14)+'px';});
viz.addEventListener('mouseleave',()=>tip.style.display='none');
viz.addEventListener('click',e=>{const s=e.target.closest('span[data-x]');if(s)selectPiece(info[+s.dataset.x].pi);});
function selectPiece(pi){
  document.querySelectorAll('table.pieces tr').forEach(r=>r.classList.toggle('sel',+r.dataset.i===pi));
  document.querySelectorAll('#viz span[data-x]').forEach(s=>{const f=info[+s.dataset.x];
    s.classList.toggle('dim',pi!==null&&f.pi!==pi);});
}
document.querySelectorAll('table.pieces tr[data-i]').forEach(r=>r.addEventListener('click',()=>{
  const pi=+r.dataset.i;const on=r.classList.contains('sel');selectPiece(on?null:pi);
  if(!on)document.getElementById('viz').scrollIntoView({behavior:'smooth',block:'start'});}));
document.getElementById('clearsel').onclick=()=>selectPiece(null);
for(const id of ['showk','showp']){document.getElementById(id).onchange=()=>{
  document.querySelectorAll('.vrow.k').forEach(r=>r.style.display=document.getElementById('showk').checked?'block':'none');
  document.querySelectorAll('.vrow.p').forEach(r=>r.style.display=document.getElementById('showp').checked?'block':'none');};}
// story tags <-> grid
function lightCell(z,q,on){document.querySelectorAll(`[data-z="${z}"][data-q="${q}"]`).forEach(el=>el.classList.toggle('on',on));}
document.querySelectorAll('[data-z][data-q]').forEach(el=>{
  el.addEventListener('mouseenter',()=>lightCell(el.dataset.z,el.dataset.q,true));
  el.addEventListener('mouseleave',()=>lightCell(el.dataset.z,el.dataset.q,false));});
// ---------- tools ----------
const clean=s=>s.toUpperCase().replace(/[^A-Z]/g,'');
document.getElementById('v_enc').onclick=()=>{const k=clean(document.getElementById('v_key').value);
  document.getElementById('v_out').textContent=k?venc(clean(document.getElementById('v_in').value),k):'(enter a key)';};
document.getElementById('v_dec').onclick=()=>{const k=clean(document.getElementById('v_key').value);
  document.getElementById('v_out').textContent=k?vdec(clean(document.getElementById('v_in').value),k):'(enter a key)';};
// chain encoder: lines "KEY: plaintext", key '-' = copy letters as they are (separator)
function parseChain(t){return t.split('\n').map(l=>l.trim()).filter(Boolean).map(l=>{const i=l.indexOf(':');
  return i<0?null:{key:clean(l.slice(0,i))||'-',txt:clean(l.slice(i+1))};}).filter(Boolean);}
document.getElementById('c_enc').onclick=()=>{const ch=parseChain(document.getElementById('c_in').value);
  document.getElementById('c_out').textContent=ch.map(p=>p.key==='-'?p.txt:venc(p.txt,p.key)).join('');};
// chain decoder: ciphertext + lines "start-end KEY"
document.getElementById('d_dec').onclick=()=>{const ct=clean(document.getElementById('d_ct').value);
  const out=[];document.getElementById('d_map').value.split('\n').forEach(l=>{const m=l.trim().match(/^(\d+)\s*-\s*(\d+)\s+(\S.*)$/);
    if(!m)return;const s=+m[1],e=+m[2],k=clean(m[3]);const c=ct.slice(s,e+1);
    out.push(`${String(s).padStart(3)}-${String(e).padStart(3)} ${(k||'-').padEnd(13)} ${!k?c+'  (separator)':vdec(c,k)}`);});
  document.getElementById('d_out').textContent=out.join('\n');};
document.getElementById('d_ct').value=D.ct;
document.getElementById('d_map').value=D.pieces.map(p=>`${p.start}-${p.end} ${p.key||'-'}`).join('\n');
document.getElementById('c_in').value=D.pieces.map(p=>`${p.key||'-'}: ${p.key?p.words:p.ct}`).join('\n');
"""


def build():
    legend = ' '.join(f'<span class="kchip k{i}">{k}</span>' for i, k in enumerate(
        ['NAMI', 'TREASURES', 'A SINGLE TEAR', 'FIRST LOVE', 'GRAND ZOO', 'TERRIBLE COLD', 'LEMON', 'EARLY DEATH', 'SHOW AND TELL']))
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Vigenère cipher for a D&amp;D campaign: deciphered</title>
<style>{CSS}</style>
</head>
<body>
<div id="tip"></div>
<header>
<h1>Vigenère cipher for a D&amp;D campaign: deciphered</h1>
<div class="sub">Source: <a href="https://www.reddit.com/r/codes/comments/1l1j92c/i_need_help_with_a_vigenere_cipher_for_a_dd/">“I need help with a Vigenere cipher for a D&amp;D campaign”</a>,
r/codes, posted 2 June 2025 by <b>u/craigjohnson2121</b>. Their friend, the game master, handed the players this page and said it was a Vigenère cipher,
and that <i>“the arrows at the bottom are a fun trick he used but I can probably disregard them until I solve the message.”</i>
In the thread u/polymorphicprism and u/DJDevon3 found the first key (NAMI), u/DJDevon3 found a second (TREASURES),
and u/MyShinyLugia suggested the keys might add up to a phrase. The rest was never solved there.</div>
<div class="status">Solved: 16 short Vigenère pieces under 9 keys, with Z/Q runs that place 20 words on a 5 × 4 grid.</div>
</header>
<main>

<section>
<h2>The message</h2>
<p class="muted small">Punctuation and line breaks are mine. The small badges are the hidden Z/Q runs (number of Zs, number of Qs), each sitting right after one word. Hover a badge to find its cell in the grid below.</p>
<div class="story">{story_html()}</div>
<p>Read as prose:</p>
<div class="story" style="font-size:16px;line-height:1.7">
“I will show you wonders, let us begin,” said him to the sea stranger.<br>
“This place is not my home and I am unwelcome,” said her.<br>
“With me you are home. North to south, underwater and to the air,” said he.<br>
“A forbidden love: tree with anchor upon a sharp rock bears no fruit,” said she.<br>
“Stop fearing them and enter into a new journey with me,” said he.<br>
The two go, and while the world may fall, a short time is better than none.
</div>
</section>

<section>
<h2>The “fun trick”: a 5 × 4 grid</h2>
<div class="twocol">
<div>
<p>Twenty times the plaintext has a run of <code>Z</code>s followed by a run of <code>Q</code>s, for example <code>SEA ZZZZZQQQ STRANGER ZZZZZQQQQ</code>.
There are always 1–5 Zs and 1–4 Qs, and the 20 runs use every (Z, Q) pair exactly once. Put the word in front of each run in row Z, column Q:</p>
{grid_html()}
<p class="small muted">The chance that 20 random (Z, Q) pairs from a 5 × 4 range would all be different is 20!/20<sup>20</sup> ≈ 2 × 10<sup>−8</sup>.
I also used this to predict the last six tags before I had found them: (1,1), (1,2), (1,3), (2,3), (3,2) and (5,1). All six turned up.</p>
</div>
<div>
<p>The picture under the cipher is a vertical line with a down arrow and horizontal lines with right arrows.
Read the grid the same way, down the rows (Z = steps down) and then right along each row (Q = steps right). Each row then reads like a stage of directions for the party:</p>
<div class="reading">
1. <b>JOURNEY ROCK, GO NORTH</b><br>
2. <b>FRUIT TREE: YOU ANCHOR</b><br>
3. <b>FALL INTO HER HOME</b><br>
4. <b>UNDERWATER AIR PLACE: STOP</b><br>
5. <b>ENTER WITH SEA STRANGER</b>
</div>
<p class="small muted">The other order, reading each Q column down, gives “JOURNEY FRUIT FALL UNDERWATER ENTER / ROCK TREE INTO AIR WITH / GO YOU HER PLACE SEA / NORTH ANCHOR HOME STOP STRANGER”, which reads much worse.
The picture has four horizontal lines, the same as the four Q columns. This reading is my interpretation. Only the game master can confirm it.</p>
</div>
</div>
</section>

<section>
<h2>How it was enciphered</h2>
<div class="twocol">
<div>
<p>The message is cut into 16 pieces. Each piece is ordinary Vigenère (A = 0, C = P + K mod 26) with its own key, and the key restarts at the first letter of the piece.
The pieces are joined end to end without spaces. Nine keys are used, and all except NAMI and SHOW AND TELL are used twice:</p>
<div class="legend">{legend}</div>
<p>At each change of speaker there is a group of 3 letters (6 at the very end) that no key turns into text:
<code>FJC</code> <code>FET</code> <code>JZG</code> <code>WAF</code> <code>STW</code> <code>QPJFHH</code>. They look like separators or padding. I could not find a meaning for them.</p>
<div class="eq">C = P + K (mod 26), key restarted for every piece<br>Z run: K = C + 1 &nbsp;·&nbsp; Q run: K = C + 10</div>
</div>
<figure><img src="cipher.png" alt="Photo of the printed cipher page with the arrow diagram"><figcaption>The page as posted. The text was transcribed from this photo.</figcaption></figure>
</div>
<h3>All pieces <span class="muted small">(click a row to highlight it in the visualizer)</span></h3>
<table class="pieces"><tr><th>Positions</th><th>Key</th><th>Ciphertext</th><th>Plaintext</th></tr>
{piece_rows()}
</table>
</section>

<section>
<h2>Visualizer</h2>
<p class="muted small">The ciphertext with its line breaks as printed. Row 1 is the ciphertext coloured by key, row 2 the key letter used, row 3 the plaintext (Z/Q runs faded, separators struck through).
Hover a letter for details, or click one to isolate its piece.</p>
<div class="ctl"><label><input type="checkbox" id="showk" checked> key row</label><label><input type="checkbox" id="showp" checked> plaintext row</label>
<span class="tool"><button class="alt" id="clearsel">Show all pieces</button></span></div>
<div class="legend">{legend}</div>
<div class="viz" id="viz"></div>
</section>

<section class="tool">
<h2>Encoder / decoder</h2>
<div class="twocol">
<div>
<h3>Plain Vigenère</h3>
<p class="small muted">Letters only. For a piece of this message, enter the piece's ciphertext and its key.</p>
<textarea id="v_in" style="height:90px">VWUTYSTWJYACJOZLRRETRTGAOESQA</textarea>
<div>Key <input id="v_key" value="NAMI"></div>
<button id="v_dec">Decrypt</button><button class="alt" id="v_enc">Encrypt</button>
<div class="out" id="v_out"></div>
<h3>Chain encoder (make one like it)</h3>
<p class="small muted">One piece per line, <code>KEY: plaintext</code>. Each key restarts at its own line. Use <code>-</code> as the key to copy letters through unchanged (separators).
Pre-filled with this puzzle, so Encrypt gives back the ciphertext on the page.</p>
<textarea id="c_in"></textarea>
<button id="c_enc">Encrypt chain</button>
<div class="out" id="c_out"></div>
</div>
<div>
<h3>Chain decoder</h3>
<p class="small muted">Ciphertext, then one line per piece: <code>start-end KEY</code> (0-based, inclusive). Pre-filled with the solution.</p>
<textarea id="d_ct" style="height:110px"></textarea>
<textarea id="d_map" style="height:200px;margin-top:8px"></textarea>
<button id="d_dec">Decrypt chain</button>
<div class="out" id="d_out"></div>
</div>
</div>
</section>

<section>
<h2>How it was solved</h2>
<ol class="steps">
<li><b>Transcription.</b> The text typed in the Reddit post drops three letters that the photo shows: line 4 is <code>…TUVKTTRCIWHQRJB</code> (the C is missing on Reddit),
line 6 is <code>…VEESVVPDB</code> (one V is missing) and line 9 is <code>…NEATXSDQJAALFNPWAF</code> (the X is missing). With these restored the message is 448 letters and every piece decrypts cleanly.</li>
<li><b>It is not one Vigenère.</b> The index of coincidence is 0.040, close to random. No period up to 60 stands out, in the whole text or in any part of it.
There is only one long repeat, <code>RTQDRJH</code> at positions 60 and 242.</li>
<li><b>NAMI and TREASURES</b> (from the thread). NAMI decrypts the first 29 letters to <i>I WILL SHOW YOU WONDERS LET US BEGIN</i> and nothing after that.
Starting at 29, TREASURES gives <i>SAID HIM TO THE SEA ZZZZZ QQQ STRANGER ZZZZZ QQQQ</i>.
TREASURES works again from 238, its key restarted (<i>WITH ZZZZZQQ ANCHOR ZZQQQQ UPON A</i>), and that explains the repeat: <code>RTQDRJH</code> is <code>ZZZZZQQ</code> under the same key letters both times.</li>
<li><b>The Z/Q runs give the key away.</b> Inside a Z run the key letter is the cipher letter + 1, and inside a Q run it is the cipher letter + 10.
Scanning every possible run for key fragments that look like English turned up <code>…RRIBLE</code> at 201.
The crib UNDERWATER then gave <code>TERRIBLECO</code>, and the length-12 key <b>TERRIBLE COLD</b> fell out (<i>UNDERWATER … AND TO THE AIR … SAID HE</i>).</li>
<li><b>Keys are short phrases that restart for each piece.</b> Probing repeats of the fragment <code>RASING</code> at 82 gave
<i>…THIS PLACE … IS NOT MY HOME …</i> at period 11 and the key <b>A SINGLE TEAR</b>. Trying the known keys at every restart point then found <b>FIRST LOVE</b> (twice) and a second TERRIBLE COLD.
A fragment <code>…DEATH</code> at 308 gave <b>EARLY DEATH</b>. The fragments <code>ELLSHO</code> (at 334) and <code>TELLS</code> (at 344), placed in an 11-letter key starting at 326, read <code>SHO????TELL</code>: <b>SHOW AND TELL</b>.</li>
<li><b>Predicting the grid.</b> After 14 Z/Q runs it was clear that no (Z, Q) pair repeated, so the six empty cells said what the remaining runs had to look like.
A predicted shape at 384 (first tried as <code>ZZ QQQ</code>, then corrected to <code>Z QQQ</code> because the repeats read <i>WHILE</i> and <i>WORLD</i>) led to the period-8 key <b>GRAND ZOO</b> (<i>THE TWO GO … AND WHILE THE WORLD MAY</i>, and <i>WITH ME YOU … ARE HOME</i>).</li>
<li><b>The story reads straight through the pieces.</b> So the last two gaps had known context. <i>“…UPON A ___ NO FRUIT”</i>: the crib BEARS before NO FRUIT implies the key letters M-O-N-L-E, which is <b>LEMON</b> read cyclically
(<i>SHARP ROCK ZQQ BEARS</i>). The same key restarted at 350 gives <i>NEW JOURNEY ZQ WITH ME SAID HE</i>, which completes the grid.</li>
</ol>
</section>

<section>
<h2>Open points</h2>
<ul class="notes">
<li>The separators <code>FJC FET JZG WAF STW QPJFHH</code> do not decrypt under any of the nine keys, as a restart or as a continuation of the piece before, and not even when joined together. They sit exactly where the speaker changes, so I treat them as padding.</li>
<li>The plaintext's grammar is the game master's own (“said him”, “said her”). The final 6 letters happen to give <code>…SNOW</code> under FIRST LOVE (<code>LHSNOW</code>), but nothing else around them reads, so that is probably a coincidence.</li>
<li>The reading order of the grid comes from the arrow picture. The rows read as directions (journey, rock, go north, fruit tree, anchor…), which fits a D&amp;D hand-out, but the game master would have to confirm it.</li>
</ul>
</section>

<section>
<h2>Files</h2>
<ul class="notes small">
<li><a href="ct.txt">ct.txt</a>: transcription as printed (14 lines). <a href="cipher.png">cipher.png</a>: the posted photo.</li>
<li><a href="solve.py">solve.py</a>: piece table, checks every piece decrypts and re-encrypts, writes <a href="results.json">results.json</a> and the grid.</li>
<li><a href="build_report.py">build_report.py</a>: builds this page. <code>work/</code>: search scripts used during the solve (key scans, filler-fragment probes, phrase-key search).</li>
</ul>
</section>
</main>
<footer>Ciphertext and puzzle by u/craigjohnson2121's game master, posted on r/codes. Decipherment and write-up in this repository.</footer>
<script>{JS.replace('__DATA__', json.dumps(DATA))}</script>
</body>
</html>
"""
    open(os.path.join(HERE, 'index.html'), 'w').write(page)
    print('wrote index.html', len(page))


if __name__ == '__main__':
    build()
