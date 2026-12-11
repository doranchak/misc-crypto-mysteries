"""Build ../index.html for the r/codes vfzwo2 cipher (Goethe, Faust I, Osterspaziergang).
run: python3 work/build_report.py   (from the report folder or anywhere)"""
import os, sys, json, html, difflib, string
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from key import KEY, INV, ATTESTED, INFERRED, CODE, enc, dec
from words import W, YS

E = html.escape
POST = "https://www.reddit.com/r/codes/comments/vfzwo2/i_wrote_it_some_years_ago_maybe_german_i_gr%C3%BC%C3%9F_ist/"
USER = "https://www.reddit.com/user/ahstrichhastrich/"
IMG = "https://i.redd.it/zvx4f9by2m691.jpg"

SLIP_NOTES = {
    'nwch': 'final <b>h</b> (= n) where <b>n</b> (= e) was due: the e looks enciphered twice, e→n→h',
    'cdhm': '<b>d</b> (= t) written for <b>w</b> (= i)',
    'Obövfwhc': 'the <b>u</b> for g is missing: “Frühlins”',
    'kqhmnb': '“belebenden” split into two words; <b>q</b> (= w) for <b>n</b> (= e) and <b>b</b> (= r) for <b>h</b> (= n)',
    'ubövhnd': 'an extra <b>v</b> (= h): the writer spelled “grühnet”',
    'Vicohehuc': 'the first of the two <b>o</b> (= f) is drawn open, like a <b>c</b> (= s)',
    'cowhnb': '<b>o</b> (= f) for <b>n</b> (= e): one place too far along the strip K L M N O',
    'meböly': '<b>m</b> (= d) for <b>t</b> (= z)',
    'ofwnvnhd': 'final <b>d</b> (= t) for <b>m</b> (= d)',
    'Ivhqölvdwun': '<b>q</b> (= w) for <b>g</b> (= m; the tail may just be a straight g), and <b>ö</b> (= ü) for <b>ü</b> (= ä)',
}

# ---------- per-word alignment ----------
def align(ct, pt):
    """cells: (cipher char or '', decoded char, expected plain char, status)"""
    p = pt.strip('-')
    exp = enc(p)
    sm = difflib.SequenceMatcher(a=exp.lower(), b=ct.lower(), autojunk=False)
    cells = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal':
            for k in range(i2 - i1):
                cells.append((ct[j1 + k], dec(ct[j1 + k]), p[i1 + k], 'k0'))
        elif op == 'replace':
            n = max(i2 - i1, j2 - j1)
            for k in range(n):
                c = ct[j1 + k] if j1 + k < j2 else ''
                e = p[i1 + k] if i1 + k < i2 else ''
                cells.append((c, dec(c) if c else '', e, 'slip'))
        elif op == 'insert':
            for k in range(j2 - j1):
                cells.append((ct[j1 + k], dec(ct[j1 + k]), '', 'extra'))
        elif op == 'delete':
            for k in range(i2 - i1):
                cells.append(('', '', p[i1 + k], 'missing'))
    return cells, exp

words = []
nslip = 0; nlet = 0
for line, ct, pt, x0, x1, kind in W:
    d = dict(line=line, ct=ct, pt=pt, x0=x0, x1=x1, y=YS[line], kind=kind)
    if kind == 's':
        cells, exp = align(ct, pt)
        d['cells'] = cells; d['expected'] = exp; d['decoded'] = dec(ct)
        d['slips'] = sum(1 for c in cells if c[3] != 'k0')
        d['note'] = SLIP_NOTES.get(ct, '')
        nslip += d['slips']; nlet += len(pt.strip('-'))
    words.append(d)

# letter usage counts (plain letters in substituted words)
from collections import Counter
use = Counter(ch for w in W if w[5] == 's' for ch in w[2].strip('-').lower())

ALPHA = list(string.ascii_lowercase) + ['ä', 'ö', 'ü']

# ---------- HTML pieces ----------
def key_table():
    h = ['<table class="t key"><tr><th>plain</th>']
    h += [f'<td class="L">{c}</td>' for c in ALPHA] + ['</tr><tr><th>cipher</th>']
    for c in ALPHA:
        cls = 'inf' if c in INFERRED else ''
        h.append(f'<td class="L c {cls}">{KEY[c]}</td>')
    h.append('</tr><tr><th>uses</th>')
    for c in ALPHA:
        h.append(f'<td class="n">{use.get(c, 0) or "–"}</td>')
    h.append('</tr></table>')
    return ''.join(h)

def inv_table():
    cs = sorted(INV, key=lambda c: ALPHA.index(c))
    h = ['<table class="t key"><tr><th>cipher</th>']
    h += [f'<td class="L c">{c}</td>' for c in cs] + ['</tr><tr><th>plain</th>']
    for c in cs:
        cls = 'inf' if INV[c] in INFERRED else ''
        h.append(f'<td class="L {cls}">{INV[c]}</td>')
    h.append('</tr></table>')
    return ''.join(h)

def strips():
    rows = [('a', 'z'), ('bcdef', 'KLMNO'), ('ghijk', 'UVWXY'), ('lmnop', 'FGHIJ'),
            ('qrstu', 'ABCDE'), ('vwxyz', 'PQRST'), ('äöü', 'ÜÄÖ')]
    h = ['<div class="strips">']
    for p, c in rows:
        ps = ''.join(f'<span class="{"inf" if ch in INFERRED else ""}">{ch}</span>' for ch in p)
        cs = ''.join(f'<span class="{"inf" if ch.lower() in INV and INV[ch.lower()] in INFERRED else ""}">{ch}</span>' for ch in c.upper())
        h.append(f'<div class="strip"><div class="sp">{ps}</div><div class="arrow">↓</div><div class="sc">{cs}</div></div>')
    h.append('</div>')
    return ''.join(h)

def interlinear():
    out = []
    for ln in range(9):
        ws = [w for w in words if w['line'] == ln]
        cellhtml = []
        for w in ws:
            if w['kind'] == 's':
                cs = []
                for c, d, e, st in w['cells']:
                    tip = '' if st == 'k0' else f' title="written {c or "nothing"}, expected {enc(e) if e else "nothing"} (= {e or "–"})"'
                    cs.append(f'<span class="gc {st}"{tip}><b>{E(c) if c else "∅"}</b><i>{E(d) if d else E(e)}</i></span>')
                cellhtml.append(f'<span class="gw" data-i="{words.index(w)}">{"".join(cs)}</span>')
            else:
                lab = 'title' if w['kind'] == 't' else ('struck' if w['kind'] == 'x' else 'code')
                cellhtml.append(f'<span class="gw {lab}" data-i="{words.index(w)}"><span class="gc"><b>{E(w["ct"])}</b><i>{E(w["pt"]) if w["kind"]!="x" else "–"}</i></span></span>')
        goethe = 'OSTERSPAZIERGANG' if ln == 0 else GERMAN.split('\n')[ln - 1]
        out.append(f'<div class="row" id="row{ln}"><div class="lab">{"title" if ln == 0 else "line " + str(ln)}</div>'
                   f'<div class="glw">{"".join(cellhtml)}</div><div class="rd">{E(goethe)}</div></div>')
    return '<div class="inter">' + ''.join(out) + '</div>'

def slip_table():
    h = ['<table class="t"><tr><th>line</th><th>written</th><th>key gives</th><th>Goethe</th><th>what happened</th></tr>']
    for w in words:
        if w['kind'] == 's' and w['slips']:
            h.append(f'<tr><td class="n">{w["line"]}</td><td class="mono">{E(w["ct"])}</td><td class="mono">{E(w["expected"])}</td>'
                     f'<td>{E(w["pt"])}</td><td>{w["note"]}</td></tr>')
    h.append('</table>')
    return ''.join(h)

def code_table():
    rows = [('AU', 'Im', '3', 1), ('AW', 'in / In', '4, 5, 8', 3), ('AA', 'er', '6', 1), ('BR', 'nur', '6', 1),
            ('L3', 'Von', '6', 1), ('X', 'die', '8', 1), ('V̶ D', 'Der alte', '4', 1),
            ('OSNERSVABIERGAZA', 'OSTERSPAZIERGANG (title)', '0', 1)]
    h = ['<table class="t"><tr><th>written</th><th>stands for</th><th>line</th><th>times</th></tr>']
    for a, b, c, d in rows:
        h.append(f'<tr><td class="mono"><b>{E(a)}</b></td><td>{E(b)}</td><td class="n">{c}</td><td class="n">{d}</td></tr>')
    h.append('</table>')
    return ''.join(h)

solver_out = open(os.path.join(ROOT, 'results', 'solver_output.txt'), encoding='utf-8').read()

JS_DATA = json.dumps(dict(
    words=[{k: v for k, v in w.items() if k in ('line', 'ct', 'pt', 'x0', 'x1', 'y', 'kind', 'decoded', 'slips', 'note', 'expected')} for w in words],
    key=KEY, code={'in': 'AW', 'im': 'AU', 'er': 'AA', 'nur': 'BR', 'von': 'L3', 'die': 'X', 'der': 'D'}),
    ensure_ascii=False)

GERMAN = """Vom Eise befreit sind Strom und Bäche
Durch des Frühlings holden, belebenden Blick;
Im Tale grünet Hoffnungsglück;
Der alte Winter, in seiner Schwäche,
Zog sich in rauhe Berge zurück.
Von dorther sendet er, fliehend, nur
Ohnmächtige Schauer körnigen Eises
In Streifen über die grünende Flur;"""
ENGLISH = """Freed from the ice are river and brooks
by the spring’s kind, life-giving gaze;
in the valley, hope’s happiness turns green;
old Winter, in his weakness,
has drawn back into the rough mountains.
From there, as he flees, he sends only
feeble showers of grainy ice
in streaks across the greening meadow."""

CSS = r"""
:root{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;
  --accent:#2f6b55;--blue:#2a6f97;--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;--bad:#b42318;--bad-soft:#fde4e1;
  --hl:#fff1b8;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
@media (prefers-color-scheme:dark){:root{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;
  --soft:#22272c;--accent:#7cc4a6;--blue:#6db3dc;--good:#6cc08b;--good-soft:#1c3025;--warn:#e0b050;--warn-soft:#3a3018;--bad:#f0857a;--bad-soft:#3a1f1c;--hl:#4a3f12}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header,main{max-width:1180px;margin:0 auto;padding:0 22px}
header{padding-top:28px}
h1{font-size:27px;margin:0 0 4px;letter-spacing:-.01em}
h2{font-size:21px;margin:0 0 8px} h3{font-size:16px;margin:18px 0 6px}
section{margin-top:40px}
a{color:var(--blue)}
.sub{color:var(--muted);font-size:14px}
nav.toc{margin-top:14px;font-size:13.5px;color:var(--muted)} nav.toc a{margin-right:10px}
.status{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:12px}
.muted{color:var(--muted)} .small{font-size:13px} .mono{font-family:var(--mono)}
code{font-family:var(--mono);background:var(--soft);padding:1px 5px;border-radius:4px;font-size:13px}
pre{font-family:var(--mono);font-size:13px;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px 14px;overflow:auto;line-height:1.45;white-space:pre-wrap}
.note{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px;margin:12px 0}
.ok{background:var(--good-soft);border-left:4px solid var(--good);padding:8px 12px;border-radius:4px;font-size:14px;margin:12px 0}
table.t{border-collapse:collapse;width:100%;background:var(--panel);border:1px solid var(--line);font-size:14px}
table.t th,table.t td{padding:5px 9px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}
table.t th{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em;white-space:nowrap}
td.n{text-align:right;font-family:var(--mono)}
table.key{width:auto} table.key td{padding:4px 0;width:27px;text-align:center;border-left:1px solid var(--line)}
table.key td.L{font:600 16px var(--mono)} table.key td.c{color:var(--accent)} table.key td.n{text-align:center;font-size:12px;color:var(--muted)}
.inf{color:var(--muted)!important;font-style:italic}
.scroll{overflow-x:auto}
.two{display:grid;grid-template-columns:1fr 1fr;gap:18px} @media (max-width:820px){.two{grid-template-columns:1fr}}
.prose{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:14px 20px;line-height:1.7;font-size:16.5px;font-family:Georgia,"Times New Roman",serif;white-space:pre-line}
.prose .t{font-variant:small-caps;letter-spacing:.06em;display:block;margin-bottom:4px;color:var(--muted)}
button{font:inherit;font-size:13px;padding:4px 10px;border-radius:6px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer}
button.on{border-color:var(--accent);background:var(--good-soft)}
textarea{width:100%;font:14px var(--mono);background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:8px;min-height:90px}
label{font-size:14px}
/* viewer */
#viewer{position:relative;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:#ddd}
#viewer img{display:block;width:100%}
#viewer svg{position:absolute;left:0;top:0;width:100%;height:100%}
.wb{fill:transparent;stroke:rgba(42,111,151,.6);stroke-width:5;cursor:pointer}
.wb.slip{stroke:rgba(180,35,24,.8);stroke-dasharray:14 9}
.wb.code{stroke:rgba(161,98,7,.85)}
.wb:hover,.wb.hl{fill:rgba(255,210,0,.28);stroke:#d4a017;stroke-width:7}
.hideboxes .wb{stroke:transparent} .hideboxes .wb.hl{stroke:#d4a017}
.wl{font:italic 700 50px Georgia,serif;fill:#1d5f9e;paint-order:stroke;stroke:#fffbea;stroke-width:12px;stroke-opacity:.92;pointer-events:none;text-anchor:middle}
.wl.code{fill:#9a5b00}
.hidelabels .wl{display:none}
.ctrl{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0;align-items:center}
#vinfo{font-size:14.5px;min-height:3em;margin:6px 0;padding:6px 10px;background:var(--panel);border:1px solid var(--line);border-radius:6px}
/* interlinear */
.inter{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:4px 10px}
.row{display:grid;grid-template-columns:52px minmax(0,1fr) 300px;gap:12px;padding:10px 0;border-bottom:1px solid var(--line);align-items:center}
.row:last-child{border-bottom:0} .row.hl{background:var(--hl)}
@media (max-width:900px){.row{grid-template-columns:44px minmax(0,1fr)} .row .rd{grid-column:2}}
.lab{font:12px var(--mono);color:var(--muted)}
.glw{display:flex;flex-wrap:wrap;gap:6px 18px;align-items:flex-end}
.gw{display:inline-flex;gap:0;cursor:pointer;border-radius:4px;padding:1px 2px}
.gw:hover,.gw.hl{background:var(--hl)}
.gc{display:inline-flex;flex-direction:column;align-items:center;min-width:13px}
.gc b{font:600 15px var(--mono)} .gc i{font:600 13px var(--mono);font-style:normal;color:var(--accent)}
.gc.slip b,.gc.extra b{color:var(--bad)} .gc.slip i,.gc.extra i{color:var(--bad)}
.gc.slip,.gc.extra,.gc.missing{background:var(--bad-soft);border-radius:3px}
.gc.missing b{color:var(--muted)} .gc.missing i{color:var(--muted);font-style:italic}
.gw.code .gc b{color:var(--warn)} .gw.code .gc i,.gw.title .gc i{font-family:Georgia,serif;font-style:italic}
.gw.title .gc b{letter-spacing:.06em} .gw.struck .gc b{text-decoration:line-through;color:var(--muted)}
.rd{font:16px Georgia,serif}
.strips{display:flex;flex-wrap:wrap;gap:10px;margin:10px 0}
.strip{background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:6px 10px;text-align:center;font:600 17px var(--mono)}
.strip span{display:inline-block;width:15px}
.strip .sc{color:var(--accent)} .strip .arrow{font-size:12px;color:var(--muted);line-height:1}
.legend span{display:inline-block;margin-right:14px;font-size:13px}
.sw{display:inline-block;width:14px;height:14px;border-radius:3px;vertical-align:-2px;margin-right:4px;border:2px solid}
"""

JS = r"""
const D = __DATA__;
const KEY = D.key, INV = {};
for (const [p,c] of Object.entries(KEY)) INV[c] = p;
const CODE = D.code, ICODE = {};
for (const [w,c] of Object.entries(CODE)) ICODE[c] = w;
// ---- viewer ----
const svg = document.getElementById('ov');
const NS = 'http://www.w3.org/2000/svg';
const info = document.getElementById('vinfo');
function describe(w){
  if (w.kind==='t') return `<b class="mono">${w.ct}</b> — title, a near-spelling of <i>${w.pt}</i> (11 of 16 letters in place)`;
  if (w.kind==='x') return `<b class="mono">V</b> — struck through by the writer`;
  if (w.kind==='c') return `<b class="mono">${w.ct}</b> — capital-letter code word for <i>${w.pt}</i>`;
  let s = `<b class="mono">${w.ct}</b> → key gives <b class="mono">${w.decoded}</b> → Goethe: <i>${w.pt}</i>`;
  if (w.slips) s += `<br><span style="color:var(--bad)">slip: ${w.note}</span>`;
  return s;
}
function hl(i, on){
  document.querySelectorAll(`[data-i="${i}"]`).forEach(e=>e.classList.toggle('hl',on));
  const w = D.words[i];
  const row = document.getElementById('row'+w.line); if (row) row.classList.toggle('hl',on);
  if (on) info.innerHTML = describe(w);
}
D.words.forEach((w,i)=>{
  const r = document.createElementNS(NS,'rect');
  r.setAttribute('x',w.x0-8); r.setAttribute('y',w.y-92); r.setAttribute('width',w.x1-w.x0+16); r.setAttribute('height',186);
  r.setAttribute('rx',10);
  r.setAttribute('class','wb'+(w.slips?' slip':'')+((w.kind==='c'||w.kind==='t')?' code':''));
  r.dataset.i = i;
  r.addEventListener('mouseenter',()=>hl(i,true)); r.addEventListener('mouseleave',()=>hl(i,false));
  svg.appendChild(r);
  const t = document.createElementNS(NS,'text');
  t.setAttribute('x',(w.x0+w.x1)/2); t.setAttribute('y',w.y-98);
  t.setAttribute('class','wl'+((w.kind==='c'||w.kind==='t')?' code':''));
  t.textContent = w.kind==='x' ? '' : w.pt;
  svg.appendChild(t);
});
document.querySelectorAll('.gw').forEach(e=>{
  const i=+e.dataset.i;
  e.addEventListener('mouseenter',()=>hl(i,true)); e.addEventListener('mouseleave',()=>hl(i,false));
});
function tog(btn, cls){
  const v=document.getElementById('viewer'); v.classList.toggle(cls); btn.classList.toggle('on', !v.classList.contains(cls));
}
document.getElementById('bLabels').onclick=e=>tog(e.target,'hidelabels');
document.getElementById('bBoxes').onclick=e=>tog(e.target,'hideboxes');
// ---- encoder / decoder ----
function mapChar(ch, M){
  const lo = ch.toLowerCase();
  if (lo==='ß') return ch;            // not in the sample; left as is
  const m = M[lo]; if (!m) return ch;
  return ch===lo ? m : m.toUpperCase();
}
function encode(s, useCode){
  return s.replace(/[A-Za-zÄÖÜäöüß]+/g, w=>{
    const lo=w.toLowerCase();
    if (useCode && CODE[lo]) return CODE[lo];
    return [...w].map(c=>mapChar(c,KEY)).join('');
  });
}
function decode(s, useCode){
  return s.replace(/[A-Za-zÄÖÜäöüß0-9]+/g, w=>{
    if (useCode && ICODE[w]) return ICODE[w];
    return [...w].map(c=>mapChar(c,INV)).join('');
  });
}
const tin=document.getElementById('tin'), tout=document.getElementById('tout'), uc=document.getElementById('usecode');
document.getElementById('bEnc').onclick=()=>{tout.textContent=encode(tin.value, uc.checked)};
document.getElementById('bDec').onclick=()=>{tout.textContent=decode(tin.value, uc.checked)};
tout.textContent=encode(tin.value, uc.checked);
document.getElementById('bSample').onclick=()=>{tin.value=document.getElementById('ctsrc').textContent.trim(); tout.textContent=decode(tin.value, true)};
"""

TRANSCRIPTION = """OSNERSVABIERGAZA
Pig nwch knobnwd cdhm Cdbig ehm Külvn,
meblv mnc Obövfwhc vifmnh, knfn kqhmnb kfwly,
AU Dzfn ubövhnd Vicohehuc-Uföly;
D Qwhdnb, AW cowhnb Clvqülvn,
Tiu cwlv AW bzevn knbun meböly
L3 mibd vnb cnhmnd AA, ofwnvnhd, BR
Ivhqölvdwun Clvzenb Yäbhwunh Nwcnc
AW Cdbnwonh öknb X Uböhnhmn Ofeb"""

nsubwords = sum(1 for w in words if w['kind'] == 's')
page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>“I wrote it some years ago, maybe German”: Goethe’s Osterspaziergang in a homemade cipher, solved</title>
<style>{CSS}</style>
</head>
<body>
<header>
<h1>“I wrote it some years ago, maybe German”: Goethe’s <i>Osterspaziergang</i> in a homemade cipher</h1>
<div class="sub">r/codes post <a href="{POST}">vfzwo2</a> by <a href="{USER}">u/ahstrichhastrich</a>, 19 June 2022:
“I wrote it some years ago, maybe German, I grüß ist a Song or something”. Photo: <a href="{IMG}">i.redd.it/zvx4f9by2m691.jpg</a>.</div>
<div class="status">SOLVED: Faust I, lines 903–910, in a fixed letter substitution plus a few capital-letter code words</div>
<nav class="toc"><a href="#answer">Answer</a><a href="#photo">Photo</a><a href="#lines">Line by line</a><a href="#key">Key</a>
<a href="#codes">Code words</a><a href="#slips">Slips</a><a href="#method">How it was solved</a><a href="#tool">Encoder / decoder</a>
<a href="#thread">Thread</a><a href="#files">Files</a></nav>
</header>
<main>

<section id="answer">
<h2>Answer</h2>
<p>Not a song but a poem: the page enciphers the first eight lines of Faust’s Easter-walk
speech from Goethe’s <i>Faust. Der Tragödie erster Teil</i> (1808), scene “Vor dem Tor”, lines 903–910. The capital heading
<b class="mono">OSNERSVABIERGAZA</b> is a lightly scrambled <b>OSTERSPAZIERGANG</b> (“Easter walk”), the passage’s usual German name.</p>
<div class="two">
<div class="prose"><span class="t">Goethe (standard text)</span>{E(GERMAN)}</div>
<div class="prose"><span class="t">English (literal)</span>{E(ENGLISH)}</div>
</div>
<p>The lower-case words use one fixed substitution alphabet that keeps the German umlauts as separate letters. Short
function words (<i>im, in, er, nur, von, die, der</i>) are written instead as capital-letter code words such as <b class="mono">AW</b> = “in”.
Of the {nlet} substituted letters, {nslip} ({100*nslip/nlet:.1f}%) are slips by the writer (wrong letter, missing or extra letter); all are listed <a href="#slips">below</a>.</p>
</section>

<section id="photo">
<h2>The photo, word by word</h2>
<p class="small muted">Hover a box to read it. Blue = clean substitution; red dashed = contains a slip; amber = capital-letter code word or title.
The lyric sheet showing under the notebook (an English song printed with “[Chorus] Du, du, du, du”) has nothing to do with the cipher.</p>
<div class="ctrl"><button id="bLabels" class="on">Goethe words</button><button id="bBoxes" class="on">Boxes</button></div>
<div id="vinfo" class="muted">Hover a word.</div>
<div id="viewer"><img src="img/photo_crop.jpg" alt="Pencil cipher on squared paper: a capital heading and eight lines of lower-case cipher words">
<svg id="ov" viewBox="0 740 3072 2240" preserveAspectRatio="none"></svg></div>
</section>

<section id="lines">
<h2>Line by line</h2>
<p class="small muted">Top row: letters as written. Bottom row: what the key turns them into. Red = slip
(∅ = a letter the writer left out; the grey letter under it is the one Goethe has). Right column: Goethe’s words.</p>
{interlinear()}
</section>

<section id="key">
<h2>The key</h2>
<p>Every lower-case letter of the {nsubwords} substituted words follows this one table (apart from the slips). Grey italic letters never occur in the passage;
they are filled in from the pattern below, and they are exactly the five cipher letters the page never uses (a, j, r, s, x).</p>
<div class="scroll">{key_table()}</div>
<h3>Cipher → plain</h3>
<div class="scroll">{inv_table()}</div>
<h3>Its shape: five-letter strips</h3>
<p>Cut the plain alphabet after <b>a</b> into strips of five. Each strip lands, in order, on a five-letter strip of the cipher alphabet:</p>
{strips()}
<p class="small">Another way to say the same thing: shift every letter back one (a→z, b→a, …; ä→ü, ö→ä, ü→ö), then swap whole strips
ABCDE→KLMNO, FGHIJ→UVWXY, KLMNO→FGHIJ, PQRST→ABCDE, UVWXY→PQRST. I can’t tell from the page how the writer built it (by hand, from a cipher wheel, or from a key sheet);
the table is what the 212 letters support. <b>ß</b> does not occur in the passage (the next line, “Aber die Sonne duldet kein Weißes”, is not on the page).</p>
<pre>plain : a b c d e f g h i j k l m n o p q r s t u v w x y z ä ö ü
cipher: z k l m n o u v w x y f g h i j a b c d e p q r s t ü ä ö</pre>
</section>

<section id="codes">
<h2>Capital-letter code words</h2>
<p>Eight places use capitals instead of the substitution. Each one’s meaning is fixed by the poem; <b class="mono">AW</b> = “in” comes up three times, so these are a
small fixed code (a nomenclator), not random letters. No letter rule links them to their words (AW/AU differ for in/im, AA = er), so the code had to be listed
from the plaintext; with only eight examples, the system behind it can’t be recovered.</p>
{code_table()}
<p class="small muted">“Der alte Winter” is written <span class="mono">V̶ D Qwhdnb</span>: a struck-out V, then D, so “alte” is either covered by the D or was dropped.
The heading keeps O S E R S A I E R G A of <i>Osterspaziergang</i> in place and changes five letters (T→N, P→V, Z→B, N→Z, final G→A); no rule I tried
(the main key, its inverse, QWERTZ neighbours, shifts) produces all five, so it reads as a disguised title.</p>
</section>

<section id="slips">
<h2>Slips</h2>
<p>Hand encipherment is error-prone. These {sum(1 for w in words if w['kind']=='s' and w['slips'])} words don’t match the key letter for letter; every other substituted word does.
Several slips are near misses on the strips (the neighbouring cipher letter, or a letter enciphered twice).</p>
{slip_table()}
<p class="small muted">Reading notes: in “kfwly” (Blick) and “ofwnvnhd” (fliehend) the <b>w</b> is written like a v with a tall first stroke (I read it as w, which the key needs).
The q-like second letter of “kqhmnb” could also be read as a; “L3” could be L] or LJ. None of this changes the reading.</p>
</section>

<section id="method">
<h2>How it was solved</h2>
<ol>
<li><b>Transcription.</b> 48 groups in 9 lines, 226 letters; German umlauts (ä, ö, ü) occur as cipher letters; capitals start lines and also turn up mid-line
(<span class="mono">Cdbig, Külvn, Obövfwhc, Clvqülvn …</span>), as German nouns do. The poster said “maybe German”.</li>
<li><b>Statistics.</b> Index of coincidence 0.059 (0.063 on the lower-case words alone); no period 2–12 stands out, so a single alphabet is likely. Line ends rhyme in cipher too:
<span class="mono">Külvn / Clvqülvn</span> and <span class="mono">kfwly / Uföly / meböly</span>, so the substitution keeps word shapes intact.</li>
<li><b>Blind solve.</b> Simulated annealing over one-to-one keys (24 cipher symbols → 30 German letters incl. äöüß), scored by a word-aware German
character 4-gram model (2.1 M characters of de.wikipedia plus Heine, Fontane and Goethe’s <i>Werther</i>; <b>Faust was deliberately left out</b> so the model
could not know the passage). Only the lower-case words went in. 8 of 12 restarts reach the same best key, which agrees with the final key on all 24 symbols:
<pre>{E(solver_out)}</pre>
The output is already readable (“vom eisn befreit stnd strom und bäche durch des frühlins …”), and the slips show up as the only non-words.</li>
<li><b>Identification.</b> “Vom Eise befreit sind Strom und Bäche” is the famous opening of the <i>Osterspaziergang</i>; that names the heading too.
With the plaintext known, the capital tokens fall out by position (AU = Im, AW = in, …) and <code>work/verify.py</code> re-enciphers Goethe’s words with the key
and lists every place the writing differs ({nslip} letters in {nlet}).</li>
</ol>
</section>

<section id="tool">
<h2>Encoder / decoder</h2>
<p class="small muted">Uses the full key above (the five inferred letters included). With “code words” on, encoding replaces in, im, er, nur, von, die, der with
AW, AU, AA, BR, L3, X, D, and decoding turns them back. ß is passed through unchanged. “Load the page’s ciphertext” decodes the transcription as written (struck-out V left out), so the slips show.</p>
<textarea id="tin" spellcheck="false">Vom Eise befreit sind Strom und Bäche</textarea>
<div class="ctrl"><button id="bEnc">Encode →</button><button id="bDec">Decode →</button><button id="bSample">Load the page’s ciphertext</button>
<label><input type="checkbox" id="usecode" checked> code words</label></div>
<pre id="tout"></pre>
<pre id="ctsrc" hidden>{E(TRANSCRIPTION)}</pre>
</section>

<section id="thread">
<h2>The Reddit thread</h2>
<p>The post (flair “No Transcript”) has two comments, both procedural: AutoModerator’s transcription reminder, and
u/YefimShifrin quoting rule 3 (“If you are posting a photo of writing, you must provide a transcription”). Nobody posted a reading, so as far as I can find this is the first solution.
Thread fetched from the Arctic Shift archive (<code>data/reddit_*_arctic_shift.json</code>).</p>
</section>

<section id="files">
<h2>Files</h2>
<ul class="small">
<li><code>data/zvx4f9by2m691.jpg</code>: original photo (3072×4080); <code>img/photo_crop.jpg</code>: the cropped half-size copy used above.</li>
<li><code>results/transcription.txt</code>, <code>results/plaintext.txt</code>, <code>results/alignment.json</code> (word-by-word, with slips), <code>results/solver_output.txt</code>, <code>results/verify_output.txt</code>.</li>
<li><code>work/key.py</code> (key, code words, enc/dec), <code>work/words.py</code> (words + photo boxes), <code>work/verify.py</code>, <code>work/lm.py</code> + <code>work/solve_blind.py</code>
(blind solver; corpus via <code>work/fetch_corpus.sh</code>), <code>work/build_report.py</code> (this page).</li>
</ul>
</section>
<p class="small muted" style="margin:40px 0 30px">Plaintext: J. W. von Goethe, <i>Faust I</i> (1808), public domain. English rendering mine.</p>
</main>
<script>{JS.replace('__DATA__', JS_DATA)}</script>
</body>
</html>
"""
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(page)
print('wrote index.html', len(page), 'bytes;', nslip, 'slips in', nlet, 'letters')
