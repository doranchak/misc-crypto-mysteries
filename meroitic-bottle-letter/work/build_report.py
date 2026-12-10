# -*- coding: utf-8 -*-
"""Build index.html and transcription.txt for the bottle letter.
Run from the folder:  python3 work/build_report.py"""
import html
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import transcription as T  # noqa: E402
from layout import LAYOUT, HALF  # noqa: E402
from readings import READ, NOTES  # noqa: E402

ROOT = os.path.dirname(HERE)
GMETA = json.load(open(os.path.join(ROOT, "glyphs", "glyphs.json"), encoding="utf-8"))

# sign -> exemplar image name
TOK_IMG = {"92": "a", "9": "e", "ɜ": "e3", "4": "i", "ⱡ": "i2", "Ⅲ": "y", "Ⅶ": "s", "V": "u", "∠": "u",
           "VV": "w", "ʟʟ": "w2", "x": "n", "X": "n2", "ẋ": "g", "D": "d", "ȥ": "l", "ᑭ": "b", "Ʒ": "k",
           "ʒ": "c", "3": "m", "ш": "o", "ṡ": "t", "⊟": "h", "⊖": "r", "Ⴛ": "f", "Ƶ": "p",
           "፲፩": "num11", "𓐂𓎆": "num19"}

esc = html.escape


def spaced(vis):
    """Thin space between signs, wide space for the writer's gaps (display only)."""
    return "".join("\u2003" if t == " " else t + "\u2009" for t in T.tokenize(vis)).strip()


def bracket(s):
    """Render [restorations] in a muted/underlined style."""
    out, buf, inb = [], "", False
    for ch in s:
        if ch == "[" and not inb:
            out.append(esc(buf)); buf = ""; inb = True
        elif ch == "]" and inb:
            out.append(f"<i>{esc(buf)}</i>"); buf = ""; inb = False
        else:
            buf += ch
    out.append(esc(buf))
    return "".join(out)


# ---------- counts and checks ----------
from collections import Counter  # noqa: E402
cnt = Counter()
for p, lines in T.PAGES.items():
    for s in lines:
        cnt.update(t for t in T.tokenize(s) if t != " ")
for s in T.PEN_NOTE:
    cnt.update(t for t in T.tokenize(s) if t != " ")
n_signs = sum(v for k, v in cnt.items() if k in T.KEY and T.KEY[k].isalpha())
n_lines = sum(len(v) for v in T.PAGES.values())
for p in T.PAGES:
    assert len(T.PAGES[p]) == len(READ[p]) == len(LAYOUT[p]["lines"]), p

# ---------- data for the page ----------
pages = {}
for p, lines in T.PAGES.items():
    rows = []
    for i, s in enumerate(lines, 1):
        rows.append(dict(vis=s, lit=T.read_line(s), read=READ[p][i - 1], note=NOTES.get((p, i), "")))
    pages[p] = dict(lines=rows, x=LAYOUT[p]["x"], bands=LAYOUT[p]["lines"])
pages[1]["pen"] = dict(text=[dict(vis=s, lit=T.read_line(s)) for s in T.PEN_NOTE], x=LAYOUT[1]["pen"]["x"], bands=LAYOUT[1]["pen"]["lines"])
glyph = {t: dict(img=f"glyphs/{n}.png", w=GMETA[n]["w"], h=GMETA[n]["h"]) for t, n in TOK_IMG.items()}
DATA = dict(pages=pages, glyph=glyph, key=T.KEY, tokens=T.TOKENS, half=HALF, W=3096, H=4128)

# ---------- plaintext block ----------
PARA = {
    1: "I didn[’t] wr[i]te this to mea[n] noth[i]ng. I know not my time of death, but I do know [tha]t I alone "
       "master my own destiny. Sin[ce] becoming black, I lived in knowledge.",
    2: "I live for the vi[c]tory of my people. I hunger for knowledge that goddess and God prepar[ed] for me. "
       "I thirst to see black people at the top like we were in the ancient days. But lif[e] is short and "
       "dea[th] is eternal. And I can di[e] any day.",
    3: "I might die before my t·i·?·i·o·r, before I finish my mission, s[o] I ask Mama/Baba Nbasi this: "
       "“If I die early, between the age of 19 to 11 y[e]ars of a[g]e, s[end] my slain body or my deceased "
       "physical frame, s[end] my soul to the Tuat, land of dreams.",
    4: "Let me be known a[s] the god of destiny’s time and space. I would be the ange[l] g[u]iding my people, "
       "a— and [if] you th[i]nk I’m no l[ong]er needed, then please…. sen[d] my soul to the Black Nation, "
       "your ch[i]ld…… But th[e] real solution for your warri[o]r to win is to le[t] me [be] reborn through my "
       "desc[end]ants — peace!",
}
SW = {1: "moja", 2: "mbili", 3: "tatu", 4: "nne"}
ETH = {1: "፩", 2: "፪", 3: "፫", 4: "፬"}

plain_html = "".join(
    f'<p><span class="pg">Page {p} · box {ETH[p]} “{SW[p]}”</span>{bracket(PARA[p])}</p>' for p in range(1, 5))

# ---------- key table ----------
MERO = {  # letter value -> (closest Meroitic cursive sign, its value, match?)
    "a": ("𐦠", "a", "same"), "e": ("𐦡", "e", "same"), "i": ("𐦢", "i", "same"), "y": ("𐦤", "ya", "same"),
    "s": ("𐦱", "se", "same"), "t": ("𐦴", "ta", "same"), "n": ("𐦪", "ne", "same"), "k": ("𐦲", "ka", "same"),
    "c": ("𐦲", "ka", "same sign as k"), "l": ("𐦬", "la", "similar"), "p": ("𐦧", "pa", "similar"),
    "u/v": ("𐦦", "ba", "similar (b/v)"), "h": ("𐦭", "ḫa", "similar"), "o": ("𐦫", "ra", "shape reused"),
    "m": ("𐦯", "sa", "shape reused"), "r": ("", "", "Meroitic hieroglyph ḫa (oval with a bar)"),
    "w": ("", "", "doubled V, as in Latin W"), "b": ("", "", "no close match"), "d": ("", "", "no close match"),
    "f": ("", "", "no close match"), "g": ("", "", "the n cross plus a dot"),
}
ORDER = ["a", "e", "e3", "i", "i2", "y", "s", "u", "w", "w2", "n", "n2", "g", "d", "l", "b", "k", "c", "m", "o",
         "t", "h", "r", "f", "p"]
LOOK = {v: k for k, v in TOK_IMG.items() if k != "∠"}
krows = []
for name in ORDER:
    m = GMETA[name]
    tok = LOOK[name]
    letter = m["letter"]
    c = cnt.get(tok, 0) + (cnt.get("∠", 0) if tok == "V" else 0)
    mv = {"e3": ("𐦯", "sa", "the m sign (shape reused) standing for e"), "i2": ("𐦢", "i", "variant"),
          "w2": ("", "", "variant of VV")}.get(name) or MERO.get(letter, ("", "", ""))
    variant = name in ("e3", "i2", "w2", "n2")
    vnote = {"e3": "the m sign, 5× where e is meant", "i2": "4 with a double bar (also the pronoun I)",
             "w2": "once, in “write”", "n2": "upright form of the same cross"}.get(name, "")
    if tok == "V":
        vnote = "u and v (plus one ∠ for v)"
    mer = f'<span class="mero">{mv[0]}</span> {esc(mv[1])}' if mv[0] else ""
    krows.append(
        f'<tr{" class=var" if variant else ""}><td><img class="kg" src="glyphs/{name}.png" alt="{esc(tok)}"></td>'
        f'<td class="look">{esc(tok)}</td><td class="kl">{esc(letter)}</td><td class="num">{c}</td>'
        f'<td>{mer}</td><td class="small">{esc(mv[2])}</td><td class="small muted">{esc(vnote)}</td></tr>')
key_rows = "\n".join(krows)
inv = {}
for name in ORDER:
    inv.setdefault(GMETA[name]["letter"], []).append(LOOK[name])
inv_line = " · ".join(f"<b>{esc(k)}</b> {' '.join(esc(x) for x in v)}" for k, v in sorted(inv.items()))

# ---------- line tables ----------
tables = []
for p in range(1, 5):
    rows = []
    L = pages[p]["lines"]
    nL = len(L)
    for k, i in enumerate(range(nL, 0, -1), 1):
        r = L[i - 1]
        note = f'<div class="note">{esc(r["note"])}</div>' if r["note"] else ""
        rows.append(f'<tr><td class="num">{k}</td><td class="num muted">{i}</td><td class="vis">{esc(spaced(r["vis"]))}</td>'
                    f'<td class="lit">{esc(r["lit"])}</td><td class="rd">{bracket(r["read"])}{note}</td></tr>')
    tables.append(
        f'<h3>Page {p} ({ETH[p]} {SW[p]}) — {nL} lines</h3><div class="scroll"><table class="lines"><tr><th>read</th>'
        f'<th>line from top</th><th>signs as drawn (left → right)</th><th>signs read right → left</th>'
        f'<th>reading</th></tr>{"".join(rows)}</table></div>')
line_tables = "\n".join(tables)

pen_rows = "".join(f'<tr><td class="vis">{esc(spaced(s))}</td><td class="lit">{esc(T.read_line(s))}</td></tr>'
                   for s in T.PEN_NOTE)

# ---------- transcription.txt ----------
txt = ["Bottle letter, 4 pages: glyph transcription (look-alike characters, VISUAL order left->right,",
       "lines top->bottom).  Read each page from the BOTTOM line up, each line RIGHT to LEFT.",
       "", "Key: " + ", ".join(f"{k}={v}" for k, v in T.KEY.items() if v.strip() and k not in '.,;!"-/→ '), ""]
for p in range(1, 5):
    txt.append(f"=== page {p} ({SW[p]}) ===")
    for i, s in enumerate(T.PAGES[p], 1):
        txt.append(f"{i:2d}  {s}")
    if p == 1:
        txt.append("    ink note: " + " / ".join(T.PEN_NOTE))
    txt.append("  reading (bottom line first):")
    for i in range(len(T.PAGES[p]), 0, -1):
        txt.append(f"  {i:2d}  {T.read_line(T.PAGES[p][i - 1]):40s}  {READ[p][i - 1]}")
    txt.append("")
open(os.path.join(ROOT, "transcription.txt"), "w", encoding="utf-8").write("\n".join(txt))

# ---------- HTML ----------
CSS = r"""
:root{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;--accent:#b4532a;--good:#1f6f43;--good-soft:#e1f1e7;--warn:#c2410c;--blue:#2563af;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
@media (prefers-color-scheme: dark){:root{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;--soft:#22272c;--accent:#e8895c;--good:#6cc08b;--good-soft:#1c3025;--warn:#f0915a;--blue:#7fb0f0}}
*{box-sizing:border-box} body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.58 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header,main{max-width:1120px;margin:0 auto;padding:0 24px} header{padding-top:28px} main{padding-bottom:80px}
h1{font-size:26px;margin:0 0 4px} h1 .sub{display:block;font-size:14px;font-weight:400;color:var(--muted);margin-top:4px}
h2{font-size:20px;margin:0 0 6px} h3{font-size:16px;margin:22px 0 6px} section{margin-top:38px} a{color:var(--accent)} p{margin:6px 0 10px}
.status{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:6px 10px;font-weight:600;margin-top:10px}
ul.tight{margin:4px 0 10px;padding-left:22px} ul.tight li{margin:3px 0}
.plain{font:17px/1.7 Georgia,"Times New Roman",serif;background:var(--panel);border:1px solid var(--line);border-left:5px solid var(--good);border-radius:8px;padding:14px 22px;margin:10px 0}
.plain .pg{display:block;font:600 12px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:var(--muted);text-transform:uppercase;letter-spacing:.05em;margin-bottom:2px}
.plain p{margin:0 0 14px} .plain p:last-child{margin-bottom:0}
.plain i,.rd i{color:var(--muted);font-style:normal;text-decoration:underline dotted}
.muted{color:var(--muted)} .small{font-size:13px} .mono{font-family:var(--mono)}
table{border-collapse:collapse;background:var(--panel);border:1px solid var(--line);border-radius:8px;font-size:14px}
th,td{padding:5px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}
th{background:var(--soft);font-size:12.5px;color:var(--muted);font-weight:600}
td.num{text-align:right;font-family:var(--mono)} td.kl{font:700 18px var(--mono);color:var(--good);text-align:center}
td.look,td.vis,.vis{font:17px/1.4 "Arial Unicode MS","Lucida Grande",-apple-system,sans-serif;white-space:nowrap} td.lit{font:14px var(--mono);white-space:nowrap;color:var(--blue)}
td.rd{font:15px/1.45 Georgia,serif} .note{font:12.5px/1.4 -apple-system,BlinkMacSystemFont,sans-serif;color:var(--muted);margin-top:2px}
tr.var td{background:var(--soft)}
img.kg{height:44px;background:#fff;border-radius:4px;display:block}
.mero{font:24px "Noto Sans Meroitic",serif}
.scroll{overflow-x:auto} table.lines{min-width:900px}
.figrow{display:flex;flex-wrap:wrap;gap:12px;margin:10px 0}
.figrow figure{margin:0;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:6px;flex:1 1 230px}
.figrow img{width:100%;display:block;border-radius:4px} figcaption{font-size:12.5px;color:var(--muted);margin-top:4px}
.viz{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:16px;align-items:start}
@media (max-width:900px){.viz{grid-template-columns:1fr}}
.tabs button,.tool button{font:600 13px -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:var(--soft);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:5px 11px;cursor:pointer;margin:0 6px 6px 0}
.tabs button.on{background:var(--good);color:#fff;border-color:var(--good)}
svg.page{width:100%;height:auto;display:block;border-radius:8px;background:#222}
svg.page polygon{fill:#2563af;fill-opacity:.0;stroke:#2563af;stroke-opacity:.0;stroke-width:5;cursor:pointer}
svg.page.show polygon{fill-opacity:.10;stroke-opacity:.45}
svg.page polygon:hover{fill-opacity:.22;stroke-opacity:.9}
svg.page polygon.sel{fill:#c2410c;fill-opacity:.25;stroke:#c2410c;stroke-opacity:1}
svg.page text{font:700 62px -apple-system,sans-serif;fill:#fff;stroke:#000;stroke-width:9px;paint-order:stroke;pointer-events:none}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 16px;position:sticky;top:10px}
.panel .hd{font-weight:600;margin-bottom:6px}
.strip{display:flex;flex-wrap:wrap;gap:6px 2px;background:#fff;border:1px solid var(--line);border-radius:6px;padding:8px;margin:6px 0}
.strip .c{display:flex;flex-direction:column;align-items:center;min-width:16px}
.strip .c img{height:38px} .strip .c span{font:700 13px var(--mono);color:#1f6f43}
.strip .c.p span{color:#888} .strip .c.p b{font:700 22px/38px var(--mono);color:#555;height:38px}
.strip .sp{width:14px}
.big{font:18px/1.45 Georgia,serif;margin:6px 0}
.tool{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 18px;margin:14px 0}
.tool h3{margin-top:0}
.tool textarea{width:100%;font:15px/1.5 var(--mono);background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:8px 10px;resize:vertical}
.out{font:16px/1.6 var(--mono);background:var(--bg);border:1px solid var(--line);border-left:5px solid var(--good);border-radius:6px;padding:8px 14px;margin:10px 0 4px;white-space:pre-wrap;min-height:2.2em}
.sheet{background:#fff;border:1px solid var(--line);border-radius:6px;padding:10px;margin-top:8px}
.sheet .ln{display:flex;flex-direction:row-reverse;flex-wrap:nowrap;gap:2px;margin:4px 0;overflow-x:auto}
.sheet img{height:34px} .sheet .gap{width:16px;flex:none} .sheet .miss{display:inline-block;height:34px;width:22px;border:1.5px dashed #c2410c;border-radius:4px;color:#c2410c;font:700 13px/34px var(--mono);text-align:center;flex:none}
.sheet .pn{font:700 20px/34px var(--mono);color:#555}
.order{float:right;margin:0 0 10px 16px}
blockquote.ask{font:16px/1.65 Georgia,"Times New Roman",serif;background:var(--panel);border:1px solid var(--line);border-left:5px solid var(--accent);border-radius:8px;padding:12px 22px;margin:10px 0}
blockquote.ask p{margin:0 0 10px} blockquote.ask p:last-child{margin-bottom:0}
table.ans td{vertical-align:top} table.ans td:first-child{font:15px/1.45 Georgia,serif;width:34%}
"""

JS = r"""
const D = __DATA__;
const TOK = D.tokens;
function tokenize(s){const out=[];const a=Array.from(s);let i=0;while(i<a.length){let hit=null;for(const t of TOK){const ta=Array.from(t);if(a.slice(i,i+ta.length).join('')===t){hit=t;break;}}if(hit){out.push(hit);i+=Array.from(hit).length;}else{out.push(a[i]);i++;}}return out;}
function esc(s){return s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
function sp(v){return tokenize(v).map(t=>t===' '?'\u2003':t+'\u2009').join('').trim();}
function br(s){return esc(s).replace(/\[([^\]]*)\]/g,'<i>$1</i>');}
function strip(vis){ // signs in reading order (right to left) with their letters
  const t=tokenize(vis).reverse(); let h='';
  for(const x of t){ if(x===' '){h+='<div class="sp"></div>';continue;}
    const g=D.glyph[x]; const v=D.key[x]??x;
    if(g) h+=`<div class="c"><img src="${g.img}" alt="${esc(x)}"><span>${esc(v)}</span></div>`;
    else h+=`<div class="c p"><b>${esc(x)}</b><span>${esc(v)}</span></div>`; }
  return h;}
let cur=1, sel=null;
function drawPage(p){
  cur=p; const P=D.pages[p]; const [x0,x1]=P.x; const n=P.bands.length; const H=D.half;
  let s=`<image href="pages/page${p}.jpg" x="0" y="0" width="${D.W}" height="${D.H}"/>`;
  P.bands.forEach((b,i)=>{const [yl,yr]=b; const ord=n-i;
    s+=`<polygon data-i="${i}" points="${x0},${yl-H} ${x1},${yr-H} ${x1},${yr+H} ${x0},${yl+H}"><title>read #${ord}</title></polygon>`;
    s+=`<text x="${x1+20}" y="${yr+22}">${ord}</text>`;});
  if(P.pen){const [a,b]=P.pen.x; P.pen.bands.forEach((bb,j)=>{const [yl,yr]=bb;
    s+=`<polygon data-pen="${j}" points="${a},${yl-34} ${b},${yr-34} ${b},${yr+34} ${a},${yl+34}"><title>ink note</title></polygon>`;});}
  const svg=document.getElementById('pg'); svg.innerHTML=s;
  svg.querySelectorAll('polygon').forEach(el=>el.addEventListener('click',()=>{
    if(el.dataset.pen!==undefined) showPen(+el.dataset.pen); else showLine(+el.dataset.i);}));
  document.querySelectorAll('.tabs button[data-p]').forEach(b=>b.classList.toggle('on',+b.dataset.p===p));
  showLine(n-1);}
function mark(q){document.querySelectorAll('#pg polygon').forEach(e=>e.classList.remove('sel')); const el=document.querySelector(q); if(el) el.classList.add('sel');}
function showLine(i){
  const P=D.pages[cur]; const r=P.lines[i]; const n=P.lines.length; sel=i; mark(`#pg polygon[data-i="${i}"]`);
  document.getElementById('panel').innerHTML=
   `<div class="hd">Page ${cur} · line ${i+1} from the top · read #${n-i} of ${n}</div>
    <div class="small muted">Signs as drawn, left → right:</div><div class="vis" style="font-size:19px">${esc(sp(r.vis))}</div>
    <div class="small muted" style="margin-top:8px">Signs in reading order (right → left), one exemplar image per sign:</div>
    <div class="strip">${strip(r.vis)}</div>
    <div class="small muted">Literal letters:</div><div class="mono" style="color:var(--blue)">${esc(r.lit)}</div>
    <div class="small muted" style="margin-top:8px">Reading:</div><div class="big">${br(r.read)}</div>
    ${r.note?`<div class="small muted">${esc(r.note)}</div>`:''}`;}
function showPen(j){
  const r=D.pages[1].pen.text[j]; sel=null; mark(`#pg polygon[data-pen="${j}"]`);
  document.getElementById('panel').innerHTML=
   `<div class="hd">Page 1 · ink note, line ${j+1}</div><div class="vis" style="font-size:19px">${esc(sp(r.vis))}</div>
    <div class="strip">${strip(r.vis)}</div><div class="mono" style="color:var(--blue)">${esc(r.lit)}</div>
    <div class="big">${j===0?'to the Tuat':'from → (the cartouche)'}</div>`;}
function step(d){const P=D.pages[cur]; const n=P.lines.length; if(sel===null){showLine(n-1);return;}
  let i=sel-d; if(i<0){ if(cur<4){drawPage(cur+1);} return;} if(i>=n){ if(cur>1){drawPage(cur-1); showLine(0);} return;} showLine(i);}
// ---- encoder ----
const ENC={a:'92',b:'ᑭ',c:'ʒ',d:'D',e:'9',f:'Ⴛ',g:'ẋ',h:'⊟',i:'4',k:'Ʒ',l:'ȥ',m:'3',n:'x',o:'ш',p:'Ƶ',r:'⊖',s:'Ⅶ',t:'ṡ',u:'V',v:'V',w:'VV',y:'Ⅲ'};
function encode(){
  const src=document.getElementById('encIn').value.toLowerCase().split('\n');
  let sheet='';
  // The writer's layout: plaintext line 1 is the BOTTOM line, and each line runs right to left.
  const outLines=[];
  for(const line of src){ const t=[]; for(const ch of Array.from(line)){ if(ENC[ch]) t.push(ENC[ch]); else if(ch===' ') t.push(' '); else if(/[a-z]/.test(ch)) t.push('?'+ch); else t.push(ch);} outLines.push(t);}
  const drawn=outLines.slice().reverse(); // top of the page = last plaintext line
  const txt=drawn.map(t=>t.slice().reverse().map(x=>x.startsWith('?')?'?':x).join('')).join('\n');
  document.getElementById('encOut').textContent=txt;
  for(const t of drawn){ sheet+='<div class="ln">';
    for(const x of t){ if(x===' '){sheet+='<span class="gap"></span>';continue;}
      if(x.startsWith('?')){sheet+=`<span class="miss" title="no sign for ${x[1]} in the letter">${x[1]}</span>`;continue;}
      const g=D.glyph[x]; sheet+= g?`<img src="${g.img}" alt="${esc(x)}">`:`<span class="pn">${esc(x)}</span>`;}
    sheet+='</div>';}
  document.getElementById('encSheet').innerHTML=sheet;}
function decode(){
  const lines=document.getElementById('decIn').value.split('\n');
  const rev=document.getElementById('decRev').checked;
  const L=(rev?lines.slice().reverse():lines).map(s=>{let t=tokenize(s); if(rev) t=t.reverse(); return t.map(x=>D.key[x]??x).join('');});
  document.getElementById('decOut').textContent=L.join('\n');}
function loadPage(p){document.getElementById('decIn').value=D.pages[p].lines.map(r=>r.vis).join('\n'); decode();}
document.addEventListener('DOMContentLoaded',()=>{
  document.querySelectorAll('.tabs button[data-p]').forEach(b=>b.addEventListener('click',()=>drawPage(+b.dataset.p)));
  document.getElementById('bandsBtn').addEventListener('change',e=>document.getElementById('pg').classList.toggle('show',e.target.checked));
  drawPage(1); loadPage(1); encode();});
"""

ORDER_SVG = """<svg class="order" width="170" height="200" viewBox="0 0 170 200" aria-label="reading order">
<rect x="10" y="8" width="150" height="184" rx="6" fill="#fffdf6" stroke="#c9c2b0"/>
<g stroke="#9aa4af" stroke-width="5" stroke-linecap="round">
<line x1="30" y1="40" x2="140" y2="40"/><line x1="30" y1="70" x2="140" y2="70"/><line x1="30" y1="100" x2="140" y2="100"/>
<line x1="30" y1="130" x2="140" y2="130"/><line x1="30" y1="160" x2="140" y2="160"/></g>
<g fill="none" stroke="#c2410c" stroke-width="3"><path d="M146 160 L 34 160" marker-end="url(#ah)"/>
<path d="M34 160 Q 18 145 146 130" stroke-dasharray="4 4"/><path d="M146 130 L 34 130" marker-end="url(#ah)"/></g>
<defs><marker id="ah" markerWidth="8" markerHeight="8" refX="4" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#c2410c"/></marker></defs>
<text x="85" y="186" font-size="12" text-anchor="middle" fill="#c2410c">start here, bottom right</text>
<text x="85" y="22" font-size="12" text-anchor="middle" fill="#667085">… end at top left</text>
</svg>"""

HTMLDOC = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bottle letter in Meroitic-style signs: solved</title>
<style>{CSS}</style>
</head>
<body>
<header>
<h1>The bottle letter in Meroitic-style signs
<span class="sub">Four laminated pencil pages found in a bottle by a metal detectorist under a felled tree in
Lewis Park, a small neighbourhood park in St. Louis (University City, near Washington University). The finder sent
photos to the author; their request is quoted <a href="#request">below</a>.</span></h1>
<div class="status">Solved: English, written backwards (right to left, bottom line first) in an alphabet of
Meroitic cursive signs</div>
</header>
<main>

<section>
<ul class="tight">
<li><b>Script.</b> The pencil signs are <b>Meroitic cursive</b>, the script of ancient Kush (Sudan), used letter
for letter to write English. Many signs keep their Meroitic value: 𐦠 a, 𐦡 e, 𐦢 i, 𐦤 y, 𐦱 s, 𐦴 t,
𐦪 n, 𐦲 k. Others were given new values.</li>
<li><b>Direction.</b> Meroitic cursive runs right to left, and so does every line here. The lines of each page also
run upward: <b>start at the bottom line, read it right to left, then move up</b>. The result is the English text
written backwards, letter by letter. Pages go in order 1 → 4.</li>
<li><b>The boxes.</b> The boxed signs at the bottom left of each page are Ethiopic (Ge’ez) numerals ፩ ፪ ፫ ፬,
labelled in Swahili <i>moja, mbili, tatu, nne</i> (one to four). They are page numbers, not a key.</li>
<li><b>The pen part</b> on page 1 is an address in the same alphabet: <i>“to the Tuat”</i> (the Egyptian underworld)
and <i>“from →”</i> a name in a hieroglyphic cartouche.</li>
<li>{n_signs} letter signs on {n_lines} pencil lines decode with one fixed key. What remains uncertain: one sign
hidden by glare, a few words the writer misspelled or cut short (marked [ ] below), the cartouche name, and the
block of hieroglyphs on page 1.</li>
</ul>
</section>

<section>
<h2>The letter</h2>
<p class="muted small">Normalized reading. <i style="text-decoration:underline dotted">Underlined</i> letters in
[brackets] were left out by the writer, or are my restorations. The literal letters for every line are in the
tables further down.</p>
<div class="plain">{plain_html}</div>
<p class="small muted">The ages in page 3 appear in that order: an Egyptian hieroglyphic numeral 19 (∩ and nine
strokes), then the Ethiopic numeral ፲፩ = 11. The Tuat (Duat) is the ancient Egyptian underworld. Mama/Baba is
Swahili for mother/father.</p>
</section>

<section id="request">
<h2>The finder’s request</h2>
<p class="muted small">The finder’s message to the author, quoted as sent. The finder is not named here.</p>
<blockquote class="ask">
<p>Some years back I found a four page letter in code placed in a bottle. A friend and I were metal detecting at a
park when I found it. I dont have the resources or smarts to figure it out. Please please please help me.</p>
<p>I have the letters laminated. I will send copies and what little I found out about them. Thank you so much.</p>
<p>The letters are number 1-4 in swahili. There are Egyptian hieroglyphs on page A. Looks like math to me.</p>
<p>It’s a small neighborhood park here in Saint Louis. The park was under construction at the time I found it under
a tree the workers had knocked down. I have had them for about 4 years.</p>
<p>The Park is Called Lewis park.</p>
<p>On the page A or Moja I believe is the key to the code maybe. All of the pages are written in pencil, but the one
part is in pen.</p>
<p>I live in a very old area, close to Washington University. The park belong to a famous writer I do believe.</p>
</blockquote>
<h3>The finder’s observations, checked against the solution</h3>
<div class="scroll"><table class="ans">
<tr><th>The finder noticed</th><th>What the decipherment shows</th></tr>
<tr><td>“The letters are number 1-4 in swahili.”</td><td><b>Correct.</b> Each page has a box with an Ethiopic
(Ge’ez) numeral ፩ ፪ ፫ ፬ labelled <i>moja, mbili, tatu, nne</i>, Swahili for one to four. They are page numbers,
and the text runs on across the pages in exactly that order.</td></tr>
<tr><td>“There are Egyptian hieroglyphs on page A.”</td><td><b>Correct.</b> Page 1 (moja) has a hieroglyphic
cartouche and a block of about 35 hieroglyphs. They mix Egyptian signs with signs from the Meroitic hieroglyphic
list. The block is not deciphered (see <a href="#marks">Other marks</a>), but the letter can be read without it.</td></tr>
<tr><td>“Looks like math to me.”</td><td>The pages contain numbers but no calculation. There are the four page
numerals, two ages on page 3 (Egyptian hieroglyphic 19 and Ethiopic ፲፩ = 11), and possibly 1994 in the round
seal. The body of the letter is a simple letter-for-letter substitution: each sign stands for one English letter.</td></tr>
<tr><td>“On the page A or Moja I believe is the key to the code maybe.”</td><td>No key table is written on page
1. Its hieroglyph block does not repeat the pencil text. The key came from the words themselves. Still, page 1 is
where the break began: its top line, “in knowledge” (the last words of page 1 in reading order), fixed seven
letters at once.</td></tr>
<tr><td>“All of the pages are written in pencil, but the one part is in pen.”</td><td><b>Correct.</b> The pen part
on page 1 is in the same alphabet. It reads <i>“to tha tuat / frm →”</i>, i.e. “to the Tuat” (the Egyptian
underworld), “from” → the cartouche. It is written like the address on an envelope.</td></tr>
<tr><td>“The park was under construction … under a tree the workers had knocked down. I have had them for about 4
years.”</td><td>The pages do not say when they were written. The round seal on every page may read 1994, but that
reading is tentative. In the letter, the writer asks that their soul be sent to “the Tuat, land of dreams” if they
die “between the age of 19 to 11 years”. That suggests a young writer, and the spelling slips (“fitory”, “worrir”,
“minnision”) fit a young writer too.</td></tr>
<tr><td>“The Park is Called Lewis park … The park belong to a famous writer I do believe.”</td><td>Lewis Park is in
University City, next to Washington University. It is named for <b>Edward Gardner Lewis</b> (1869–1950), who
founded University City. He was a magazine publisher rather than a writer.</td></tr>
</table></div>
</section>

<section>
<h2>How to read a page</h2>
{ORDER_SVG}
<ol>
<li>Start at the <b>bottom</b> text line, at its <b>right</b> end.</li>
<li>Read right to left, one sign per letter. Two signs take two strokes: <span class="mono">92</span> is a
(9 alone is e), and <span class="mono">VV</span> is w.</li>
<li>Go up one line and repeat. The page ends with its top line.</li>
<li>Pages run ፩ moja → ፪ mbili → ፫ tatu → ፬ nne. Every page break falls at a sentence break.</li>
</ol>
<p>Example, the top line of page 1, drawn left to right as <span class="mono">9ẋD9ȥVVш xƷ x4</span>.
Read right to left it is <span class="mono">4 x | Ʒ x ш VV ȥ 9 D ẋ 9</span> =
<b>i n · k n o w l e d g e</b>: “in knowledge”, the last words of page 1.</p>
<div style="clear:both"></div>
</section>

<section>
<h2>Visualizer</h2>
<p class="small muted">Pick a page, then click a line on the photo. The number at the right end of each line is its
place in reading order. Use the arrows to step through the letter. Line positions are approximate.</p>
<div class="tabs"><button data-p="1">Page 1 ፩</button><button data-p="2">Page 2 ፪</button><button data-p="3">Page 3 ፫</button><button data-p="4">Page 4 ፬</button>
<button onclick="step(1)">◀ previous line</button><button onclick="step(-1)">next line ▶</button>
<label class="small"><input type="checkbox" id="bandsBtn"> show all line bands</label></div>
<div class="viz">
<svg id="pg" class="page" viewBox="0 0 3096 4128"></svg>
<div class="panel" id="panel"></div>
</div>
</section>

<section>
<h2>The key</h2>
<p class="small muted">One exemplar per sign, cut from the photos. “Count” is the number of times the sign appears
in the pencil text and the ink note. The last columns compare each sign with the closest Meroitic cursive letter
(Unicode Meroitic Cursive block; it displays with the Noto Sans Meroitic font).</p>
<div class="scroll"><table>
<tr><th>sign</th><th>look-alike used here</th><th>letter</th><th>count</th><th>Meroitic cursive</th><th>vs. Meroitic</th><th>notes</th></tr>
{key_rows}
</table></div>
<p class="small">Letter → signs: {inv_line}. No signs occur for j, q, x or z.</p>
<p class="small muted">Shaded rows are variant forms. Two slips run through the whole letter. The 3 sign (m)
stands for e five times, perhaps a mirrored ε. The two forms of the Meroitic ka sign mostly split into c (short
form) and k (long-tailed form), but not always (“sin[ce]”).</p>
</section>

<section>
<h2>Every line</h2>
<p class="small muted">Rows are in reading order (bottom line first). The first sign column is the transcription
as drawn, left to right, in look-alike characters. The next column is the same signs read right to left and turned
into letters with the key, unedited.</p>
{line_tables}
<h3>Ink note on page 1</h3>
<table><tr><th>signs as drawn</th><th>read right → left</th></tr>{pen_rows}</table>
<p class="small">“to tha tuat” / “frm →” = <i>to the Tuat / from</i> → the cartouche. This is the only part in pen,
written like an address on the outside of a letter.</p>
</section>

<section id="marks">
<h2>Other marks on the pages</h2>
<div class="figrow">
<figure><img src="figs/boxes.jpg" alt="The four page-number boxes"><figcaption>Page-number boxes: Ethiopic numerals
፩ ፪ ፫ ፬ with Swahili <i>moja, mbili, tatu, nne</i>. The writer’s o in “moja” has a bar through it (m⊖ja), and “nne”
looks like “Ine”.</figcaption></figure>
<figure><img src="figs/cartouche.jpg" alt="Pen note and cartouche"><figcaption>Ink note <i>to the Tuat / from →</i> and
the hieroglyphic cartouche it points to: something like a god-flag, a sun disc ⊙, a seated figure, an eye, a
twisted-flax sign, a second eye and an X. Presumably the sender’s name or title. Not read.</figcaption></figure>
<figure><img src="figs/seal.jpg" alt="Seal at the bottom of each page"><figcaption>The rounded seal at the bottom right of
every page reads <span class="mono">= &amp; ⊖ ⊖ ⊃</span>. Its first and last signs match the writer’s own Ethiopic
፩ (page-1 box) and ፬ (page-4 box). The two ovals look like ፱ (9). If so, it spells <b>1-9-9-4</b>, perhaps the
year 1994. Tentative.</figcaption></figure>
</div>
<figure style="margin:10px 0"><img src="figs/hieroglyphs.jpg" alt="Hieroglyph block on page 1" style="max-width:100%;border-radius:6px"><figcaption>The
block of hieroglyphs under the cartouche on page 1, about 35 signs, <b>not deciphered</b>. Several shapes come
from the Meroitic hieroglyphic sign list: ox head (o), lion (l), crescent (to), water ripple (n), ⊖ (ḫa) and the
ankh. Others are Egyptian alphabet signs: hand (d), cobra (ḏ), twisted flax (ḥ), man with raised arms, head. There
are also Latin-looking X, V and Y. The signs do not repeat the cursive text, and a run this short with no known key
cannot be broken by frequency. It may be a name, a heading or practice. A sarcophagus-like drawing holds the same
seal as the other pages.</figcaption></figure>
</section>

<section>
<h2>How it was solved</h2>
<ol>
<li><b>Identify the script.</b> Several signs stood out: III, VII, a 4, a 9 joined to a 2, ш, and a dotted S.
Rendered side by side with the Noto Sans Meroitic font, they match the Meroitic cursive letters 𐦤 ya,
𐦱 se, 𐦢 i, 𐦠 a, 𐦫 ra and 𐦴 ta. The hieroglyph rows use Meroitic hieroglyphic shapes (lion, ox head, crescent,
⊖), and the boxes are Ethiopic digits. The writer was clearly working from charts of African scripts.</li>
<li><b>Read right to left.</b> Left to right, page 2’s top line gives nothing (“yad yna …”). Meroitic cursive is
written right to left, and read that way the same line ends “… <b>any day.</b>” with the dot as a full stop. The
next line gives “<b>is eternal. and</b>”, and the frequent word <span class="mono">9⊟ṡ</span> reads
“<b>the</b>”.</li>
<li><b>Grow the key from words.</b> Page 1’s top line (“in knowledge”) fixed k, n, o, w, l, d and g. “black”,
“becoming”, “my own destiny”, “for”, “of”, “reborn”, “solution”, “people” and “please” fixed the rest. Every
other line then decoded with no new choices.</li>
<li><b>Reverse the line order.</b> Read top to bottom, page 4 gives “… my people a / be the ange giding / space. I
would / destinys. time and / the god of / let me be kwona”. Bottom to top it reads “let me be known a(s) the god of
destiny’s time and space. I would be the angel guiding my people …”. All four pages read this way. In effect
each page is its English text written backwards, letter by letter.</li>
<li><b>Order the pages.</b> The Swahili numbers give 1 → 4, and every join confirms it. Page 1 ends “… I lived in
knowledge.” and page 2 begins “I live for the victory of my people”. Page 2 ends “I can die any day.” and page 3
begins “I might die before …”. Page 3 ends “… the Tuat, land of dreams.” and page 4 begins “Let me be known as
…”.</li>
<li><b>Check.</b> All {n_signs} letter signs decode with one key. The only leftovers are slips a young writer
writing backwards would make: dropped letters (didn’t → didn, write → wrte, die → di, longer → ler), a few swaps
(fitory, worrir, paece) and the 3 sign used for e. Two numbers are written in other scripts: Egyptian 19 and
Ethiopic 11.</li>
</ol>
</section>

<section>
<h2>Tools</h2>
<div class="tool">
<h3>Encoder: English → the letter’s signs</h3>
<p class="small muted">Lays the text out the way the writer did. The first line of your text becomes the
<b>bottom</b> line, and each line is drawn reversed, so it reads right to left. j, q, x and z have no sign in the letter
and show as dashed boxes.</p>
<textarea id="encIn" rows="3" oninput="encode()">I didnt write this to mean nothing
I know not my time of death</textarea>
<div class="out" id="encOut"></div>
<div class="sheet" id="encSheet"></div>
</div>
<div class="tool">
<h3>Decoder: transcription → text</h3>
<p class="small muted">Paste lines of look-alike characters, as drawn left to right with lines top to bottom.
The key is listed in <a href="transcription.txt">transcription.txt</a>.</p>
<div><button onclick="loadPage(1)">load page 1</button><button onclick="loadPage(2)">page 2</button><button onclick="loadPage(3)">page 3</button><button onclick="loadPage(4)">page 4</button>
<label class="small"><input type="checkbox" id="decRev" checked onchange="decode()"> reverse (bottom line first, right to left)</label></div>
<textarea id="decIn" rows="8" oninput="decode()"></textarea>
<div class="out" id="decOut"></div>
</div>
</section>

<section>
<h2>Files</h2>
<ul class="tight small">
<li><a href="images/">images/</a>: the four photos at full resolution (page1–page4.jpg, turned upright, camera metadata removed) ·
<a href="pages/">pages/</a>: upright 1400-px copies used here</li>
<li><a href="transcription.txt">transcription.txt</a>: full glyph transcription, literal decode and reading</li>
<li><a href="glyphs/">glyphs/</a>: one exemplar image per sign (boxes in glyphs.json)</li>
<li>work/: <span class="mono">transcription.py</span> (transcription + key + decoder), <span class="mono">readings.py</span>,
<span class="mono">layout.py</span> (line positions), <span class="mono">make_glyphs.py</span>, <span class="mono">build_report.py</span>, crop helpers</li>
</ul>
</section>
</main>
<script>{JS.replace("__DATA__", json.dumps(DATA, ensure_ascii=False))}</script>
</body>
</html>
"""
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(HTMLDOC)
print("index.html written;", n_signs, "letter signs,", n_lines, "lines")
