"""Build ../index.html and ../results/* from the transcription, key, solver runs and reading."""
import os, sys, json, html
from collections import Counter, defaultdict

W = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(W, '..')
sys.path.insert(0, W)
from tx import parse, cipher_numbers
from show import load_key
from consensus import read_out
from agree import agreement
from reading import READING, LINE_Y, LINE_X, FRENCH, ENGLISH, CLEAR_BEFORE

lines = parse()
key = load_key(os.path.join(W, 'key_final.txt'))
nums = cipher_numbers(lines)
cnt = Counter(nums)
NORM = str.maketrans({'v': 'u', 'y': 'i'})

# ---------- statistics ----------
n_groups = len(nums)
n_unc = sum(1 for _, toks in lines for t in toks if t[0] == 'c' and t[2])
n_part = sum(1 for _, toks in lines for t in toks if t[0] == 'u')
n_gaps = sum(1 for _, toks in lines for t in toks if t[0] == 'gap')
unexplained = {186}
uncertain_vals = {136}
n_sense = sum(1 for n in nums if n in key and n not in unexplained)
distinct = len(cnt)

# pencil glosses vs key
gl = []
for lab, toks in lines:
    for t in toks:
        if t[0] == 'c' and t[3]:
            g = t[3].rstrip('?')
            gl.append((lab, t[1], t[3], key.get(t[1], '?'), g == key.get(t[1])))
gl_ok = sum(1 for x in gl if x[4])

# table structure: rows of 27, column letter = majority over rows 1-5 (1..135)
ROWS = (0, 1, 3, 4)  # rows 1, 2, 4, 5 (numbers 1-54, 82-135); row 3 (55-81) has its own order
def in_rows(n):
    return n <= 135 and (n - 1) // 27 in ROWS
col_letters = defaultdict(Counter)
for n, l in key.items():
    if in_rows(n):
        col_letters[(n - 1) % 27 + 1][l.translate(NORM)] += 1
struct_fit = struct_tot = 0
struct_rows = []
for n, l in sorted(key.items()):
    if not in_rows(n):
        continue
    c = (n - 1) % 27 + 1
    others = col_letters[c].copy()
    others[l.translate(NORM)] -= 1
    others = +others
    if not others:
        continue
    struct_tot += 1
    best = others.most_common(1)[0][0]
    fit = best == l.translate(NORM)
    struct_fit += fit
    struct_rows.append((n, l, c, ','.join(f'{a}×{b}' for a, b in others.most_common()), fit))

# blind solver and controls
blind = read_out(os.path.join(W, 'runs', 'blind.out'))
blind_ag = [(r['score'], agreement(r['key'], key, nums)) for r in blind[:8]]
from mkstream import stream
real_stream = stream(lines)
ctl = []
for off in (2000, 9000, 20000, 40000):
    p = os.path.join(W, 'runs', f'ctl{off}')
    if not os.path.exists(p + '.out'):
        continue
    truth = open(p + '.truth').read().strip()
    cst = list(map(int, open(p + '.txt').read().split()))
    best = None
    for line in open(p + '.out'):
        if line.startswith('PLAIN'):
            best = line.split()[1]
            break
    pos = [i for i, s in enumerate(cst) if s < 1000]
    acc = sum(best[i] == truth[i] for i in pos) / len(pos)
    ctl.append((off, acc, len({cst[i] for i in pos})))

# ---------- results files ----------
os.makedirs(os.path.join(R, 'results'), exist_ok=True)
by_letter = defaultdict(list)
for n, l in sorted(key.items()):
    by_letter[l].append(n)
with open(os.path.join(R, 'results', 'key.txt'), 'w') as f:
    f.write('# Hamel Bruynincx -> Calkoen, Vienna 15 Jan 1737: recovered homophonic key\n')
    f.write('# number = letter (count in this letter); ? = uncertain\n')
    for n in sorted(key):
        f.write(f'{n:4d} = {key[n]}   ({cnt.get(n, 0)}){"  uncertain (damaged group)" if n in uncertain_vals else ""}\n')
    f.write('\n# letter: numbers\n')
    for l in sorted(by_letter):
        f.write(f'{l.upper()}: {" ".join(map(str, by_letter[l]))}\n')
    f.write('\n# unexplained: 186 (R01, between "de" and "même": null or slip)\n')
    f.write('# margin mark /:54:/ before the cipher (L01): not part of the letter stream; 54 = column 27 of row 2\n')

with open(os.path.join(R, 'results', 'reading.txt'), 'w') as f:
    f.write('# line | cipher groups (clear text in {}) | letters by the key | reading\n')
    for lab, toks in lines:
        raw, dec = [], []
        for t in toks:
            if t[0] == 'c':
                raw.append(f'{t[1]}{"?" if t[2] else ""}')
                dec.append(key.get(t[1], '?') if t[1] not in unexplained else '·')
            elif t[0] == 'w':
                raw.append('{' + t[1] + '}'); dec.append(' [' + t[1] + '] ')
            elif t[0] == 'gap':
                raw.append('#'); dec.append(' # ')
            elif t[0] == 'u':
                raw.append(t[1]); dec.append('¿')
        f.write(f'{lab} | {" ".join(raw)}\n    | {"".join(dec).strip()}\n    | {READING[lab]}\n')

def strip_tags(s):
    import re
    return re.sub(r'<[^>]+>', '', s).replace('&nbsp;', ' ')

open(os.path.join(R, 'results', 'plaintext_fr.txt'), 'w').write(strip_tags(FRENCH) + '\n')
open(os.path.join(R, 'results', 'translation_en.txt'), 'w').write(strip_tags(ENGLISH) + '\n')
with open(os.path.join(R, 'results', 'validation.txt'), 'w') as f:
    f.write(f'cipher groups read: {n_groups} ({n_unc} uncertain), partly read: {n_part}, holes: {n_gaps}, distinct numbers: {distinct}\n')
    f.write(f'groups giving sense: {n_sense}/{n_groups} = {100*n_sense/n_groups:.1f}%\n')
    f.write(f'pencil glosses agreeing with key: {gl_ok}/{len(gl)}\n')
    for x in gl:
        if not x[4]:
            f.write(f'  pencil disagrees: {x[0]} group {x[1]} pencil "{x[2]}" key "{x[3]}"\n')
    f.write(f'table structure (rows of 27; rows 1, 2, 4, 5): {struct_fit}/{struct_tot} key entries match their column\n')
    for r in struct_rows:
        if not r[4]:
            f.write(f'  off-pattern: {r[0]}={r[1]} (column {r[2]}: {r[3]})\n')
    f.write('blind solver (no key, clear words fixed), top restarts: score, token agreement with key\n')
    for s, a in blind_ag:
        f.write(f'  {s:.1f}  {a:.3f}\n')
    f.write('controls (Candide, same table and layout, blind): offset, cipher-token accuracy, distinct numbers\n')
    for off, a, d in ctl:
        f.write(f'  {off}  {a:.3f}  {d}\n')
print(open(os.path.join(R, 'results', 'validation.txt')).read())

# ---------- HTML ----------
E = html.escape
LETTER_HUE = {}
for i, l in enumerate('abcdefghijklmnopqrstuvwxyz'):
    LETTER_HUE[l] = (i * 137) % 360

def tok_html(t):
    if t[0] == 'c':
        n = t[1]
        l = key.get(n, '?')
        if n in unexplained:
            l = '·'
        cls = 'tk'
        if t[2] or n in uncertain_vals:
            cls += ' unc'
        if n in unexplained:
            cls += ' null'
        pen = ''
        if t[3]:
            ok = t[3].rstrip('?') == key.get(n)
            pen = f'<span class="pen{"" if ok else " bad"}" title="pencil gloss on the page: {E(t[3])}">{E(t[3])}</span>'
        hue = LETTER_HUE.get(l, 0)
        return (f'<span class="{cls}" data-n="{n}" style="--h:{hue}">{pen}<span class="nn">{n}</span>'
                f'<span class="ll">{E(l)}</span></span>')
    if t[0] == 'w':
        return f'<span class="cw">{E(t[1])}</span>'
    if t[0] == 'gap':
        return '<span class="gap" title="hole or tear: groups lost">▒</span>'
    if t[0] == 'u':
        return f'<span class="tk part" title="group partly lost"><span class="nn">{E(t[1].replace("_", "·"))}</span><span class="ll">¿</span></span>'
    return '<span class="pu">/</span>'

inter_rows = []
for lab, toks in lines:
    inter_rows.append(
        f'<div class="row" data-line="{lab}"><div class="lab">{lab}</div><div class="toks">'
        + ''.join(tok_html(t) for t in toks)
        + f'</div><div class="rd">{E(READING[lab])}</div></div>')

# overlay text per line for the scan viewer
overlay = []
for lab, toks in lines:
    s = []
    for t in toks:
        if t[0] == 'c':
            s.append('·' if t[1] in unexplained else key.get(t[1], '?'))
        elif t[0] == 'w':
            s.append(' ' + t[1] + ' ')
        elif t[0] == 'gap':
            s.append(' ▒ ')
        elif t[0] == 'u':
            s.append('¿')
        else:
            s.append(' ')
    x0, x1 = LINE_X[lab]
    overlay.append({'lab': lab, 'y': LINE_Y[lab], 'x0': x0, 'x1': x1, 'text': ''.join(s).strip(),
                    'reading': READING[lab]})

# key grid (rows of 27)
grid = ['<table class="kg"><tr><th></th>' + ''.join(f'<th>{c}</th>' for c in range(1, 28)) + '</tr>']
for r in range(7):
    cells = []
    for c in range(1, 28):
        n = r * 27 + c
        if n > 189:
            cells.append('<td class="empty"></td>')
            continue
        l = key.get(n)
        if n in unexplained:
            cells.append(f'<td class="null" data-n="{n}" title="{n}: unexplained (null?)"><small>{n}</small><b>·</b></td>')
        elif l:
            cls = 'unc' if n in uncertain_vals else ''
            cells.append(f'<td class="{cls}" data-n="{n}" style="--h:{LETTER_HUE[l]}" title="{n} = {l} ({cnt.get(n, 0)}×)"><small>{n}</small><b>{l}</b></td>')
        else:
            cells.append(f'<td class="unk"><small>{n}</small></td>')
    grid.append(f'<tr><th>{r*27+1}</th>' + ''.join(cells) + '</tr>')
grid.append('</table>')

key_rows = []
for l in sorted(by_letter):
    key_rows.append(f'<tr><td class="L">{l}</td><td class="mono">' + ' '.join(
        f'<span class="kn" data-n="{n}">{n}<sup>{cnt.get(n,0)}</sup></span>' for n in by_letter[l]) + '</td></tr>')
key_copy = '\n'.join(f'{l.upper()}: {" ".join(map(str, by_letter[l]))}' for l in sorted(by_letter))

gl_rows = ''.join(
    f'<tr><td>{x[0]}</td><td class="n">{x[1]}</td><td class="mono">{E(x[2])}</td><td class="mono">{x[3]}</td>'
    f'<td>{"✓" if x[4] else "<b class=bad>✗</b>"}</td></tr>' for x in gl)
blind_rows = ''.join(f'<tr><td class="n">{i}</td><td class="n">{s:.1f}</td><td class="n">{100*a:.1f}%</td></tr>'
                     for i, (s, a) in enumerate(blind_ag))
ctl_rows = ''.join(f'<tr><td class="n">{off}</td><td class="n">{d}</td><td class="n">{100*a:.1f}%</td></tr>'
                   for off, a, d in ctl)
off_rows = ''.join(f'<tr><td class="n">{r[0]}</td><td class="mono">{r[1]}</td><td class="n">{r[2]}</td><td class="mono">{r[3]}</td></tr>'
                   for r in struct_rows if not r[4])

# homophones by table row ("on les peut changer sept fois", P.S. of 6 Nov 1736)
max_h = max(len(v) for v in by_letter.values())
NUMW = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight'}
same_row = []
row_tab = []
for l in sorted(by_letter, key=lambda x: (-len(by_letter[x]), x)):
    cells = []
    for r in range(7):
        ns = [n for n in by_letter[l] if (n - 1) // 27 == r]
        if len(ns) > 1:
            same_row.append((l, r + 1, ns))
        cells.append(f'<td class="mono{" dup" if len(ns) > 1 else ""}">{" ".join(map(str, ns))}</td>')
    row_tab.append(f'<tr><td class="L">{l}</td><td class="n">{len(by_letter[l])}</td>' + ''.join(cells) + '</tr>')
row_head = ''.join(f'<th>row {r + 1}<br>{r * 27 + 1}–{r * 27 + 27}</th>' for r in range(7))
full_rows = [l for l in by_letter if len({(n - 1) // 27 for n in by_letter[l]}) == 7]

NA33 = 'https://www.nationaalarchief.nl/onderzoeken/archief/1.02.20/invnr/%4033/file/NL-HaNA_1.02.20_33_'
def scan(s, label=None):
    return f'<a href="{NA33}{s:04d}">{label or f"scan {s}"}</a>'

KEYJS = json.dumps({str(n): l for n, l in key.items()})
OVJS = json.dumps(overlay, ensure_ascii=False)

blind_lo = min(a for _, a in blind_ag)
blind_hi = max(a for _, a in blind_ag)
ctl_lo = min(a for _, a, _ in ctl)
ctl_hi = max(a for _, a, _ in ctl)

page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hamel Bruynincx to Calkoen, Vienna 1737: numerical cipher solved</title>
<style>
:root{{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;
  --accent:#2f6b55;--blue:#2a6f97;--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;--bad:#b42318;--bad-soft:#fde4e1;
  --hl:#fff1b8;--hl-line:#d4a017;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace;--l:92%;--s:55%}}
@media (prefers-color-scheme:dark){{:root{{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;
  --soft:#22272c;--accent:#7cc4a6;--blue:#6db3dc;--good:#6cc08b;--good-soft:#1c3025;--warn:#e0b050;--warn-soft:#3a3018;--bad:#f0857a;--bad-soft:#3a1f1c;
  --hl:#4a3f12;--hl-line:#e0b050;--l:24%;--s:35%}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
header,main{{max-width:1180px;margin:0 auto;padding:0 22px}}
header{{padding-top:28px}}
h1{{font-size:27px;margin:0 0 4px;letter-spacing:-.01em}}
h2{{font-size:21px;margin:0 0 8px}} h3{{font-size:16px;margin:18px 0 6px}}
section{{margin-top:40px}}
a{{color:var(--blue)}}
.sub{{color:var(--muted);font-size:14px}}
nav.toc{{margin-top:14px;font-size:13.5px;color:var(--muted)}} nav.toc a{{margin-right:10px}}
.status{{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:5px 10px;font-weight:600;margin-top:12px}}
.muted{{color:var(--muted)}} .small{{font-size:13px}} .mono{{font-family:var(--mono)}}
code{{font-family:var(--mono);background:var(--soft);padding:1px 5px;border-radius:4px;font-size:13px}}
pre{{font-family:var(--mono);font-size:13px;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px 14px;overflow:auto;line-height:1.45;white-space:pre-wrap;overflow-wrap:anywhere}}
.note{{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px;margin:12px 0}}
.ok{{background:var(--good-soft);border-left:4px solid var(--good);padding:8px 12px;border-radius:4px;font-size:14px;margin:12px 0}}
table.t{{border-collapse:collapse;width:100%;background:var(--panel);border:1px solid var(--line);font-size:14px}}
table.t th,table.t td{{padding:5px 9px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}}
table.t th{{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}}
td.n{{text-align:right;font-family:var(--mono)}} td.L{{font:700 16px var(--mono);width:34px;text-align:center}}
.bad{{color:var(--bad)}}
.twocol{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:22px;align-items:start}}
@media (max-width:860px){{.twocol{{grid-template-columns:1fr}}}}
.prose{{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:14px 18px;line-height:1.7}}
.prose b{{font-weight:600;background:var(--good-soft);border-radius:3px;padding:0 1px}}
figure{{margin:0}} figure img{{max-width:100%;border:1px solid var(--line);border-radius:6px}}
figcaption{{font-size:12.5px;color:var(--muted);margin-top:4px}}
button{{font:inherit;font-size:13px;padding:4px 10px;border-radius:6px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer}}
button.on{{border-color:var(--accent);background:var(--good-soft)}}
textarea{{width:100%;min-height:80px;font:13px var(--mono);background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:8px}}
/* scan viewer */
#viewer{{position:relative;border:1px solid var(--line);border-radius:8px;overflow:auto;max-height:80vh;background:#ddd}}
#viewer .inner{{position:relative;width:100%}}
#viewer img{{display:block;width:100%}}
#viewer svg{{position:absolute;left:0;top:0;width:100%;height:100%}}
.band{{fill:transparent;stroke:none;cursor:pointer}}
.band:hover,.band.hl{{fill:rgba(255,210,0,.25);stroke:#d4a017;stroke-width:4}}
.ovt{{font:700 40px var(--mono);fill:#b42318;paint-order:stroke;stroke:#fffbea;stroke-width:8px;stroke-opacity:.85;pointer-events:none}}
.ovt.rd{{fill:#1d5f9e;font:italic 700 60px Georgia,serif;stroke-width:10px}}
.ctrl{{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0}}
#vinfo{{font-size:14px;min-height:2.6em;margin:6px 0}}
/* interlinear */
.inter{{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:6px 10px}}
.row{{display:grid;grid-template-columns:40px minmax(0,1fr) 260px;gap:10px;padding:6px 0;border-bottom:1px solid var(--line);align-items:end}}
.row:last-child{{border-bottom:0}} .row.hl{{background:var(--hl)}}
@media (max-width:860px){{.row{{grid-template-columns:36px minmax(0,1fr)}} .row .rd{{grid-column:2}}}}
.lab{{font:12px var(--mono);color:var(--muted);align-self:center}}
.toks{{display:flex;flex-wrap:wrap;gap:3px 4px;align-items:flex-end}}
.rd{{font-family:Georgia,serif;font-style:italic;font-size:14.5px;align-self:center}}
.tk{{display:inline-flex;flex-direction:column;align-items:center;min-width:26px;padding:1px 3px;border-radius:4px;
  background:hsl(var(--h) var(--s) var(--l));border:1px solid transparent;cursor:default;position:relative}}
.tk .nn{{font:11px var(--mono);color:var(--muted)}} .tk .ll{{font:700 15px var(--mono)}}
.tk.unc{{border:1px dashed var(--warn)}} .tk.null{{background:var(--bad-soft)}} .tk.part{{background:var(--soft);opacity:.7}}
.tk.same{{outline:2px solid var(--hl-line)}}
.pen{{position:absolute;top:-9px;right:-3px;font:italic 10px Georgia,serif;color:#7d7d7d}} .pen.bad{{color:var(--bad);font-weight:700}}
.cw{{font-family:Georgia,serif;font-style:italic;color:var(--muted);padding:0 4px;align-self:center}}
.gap{{color:var(--muted);align-self:center}} .pu{{color:var(--muted);align-self:center;font-size:12px}}
/* key grid */
.kgw{{overflow-x:auto}}
table.kg{{border-collapse:separate;border-spacing:2px;font:12px var(--mono)}}
table.kg th{{color:var(--muted);font-weight:400;font-size:10.5px;padding:0 2px}}
table.kg td{{width:34px;height:36px;text-align:center;border-radius:4px;background:hsl(var(--h,0) var(--s) var(--l));border:1px solid var(--line);vertical-align:middle;line-height:1.05}}
table.kg td small{{display:block;font-size:9.5px;color:var(--muted)}} table.kg td b{{font-size:15px}}
table.kg td.unk{{background:var(--panel);opacity:.55}} table.kg td.empty{{background:transparent;border:0}}
table.kg td.unc{{border:1px dashed var(--warn)}} table.kg td.null{{background:var(--bad-soft)}}
table.kg td.same,.kn.same{{outline:2px solid var(--hl-line)}}
.kn{{display:inline-block;margin:0 6px 2px 0}} .kn sup{{color:var(--muted);font-size:9px}}
/* follow-up */
td.dup{{background:var(--warn-soft)}}
table.rt td{{text-align:center}} table.rt th{{text-align:center;text-transform:none;line-height:1.25}}
.tl{{border-left:3px solid var(--line);margin:8px 0 0 6px;padding-left:18px}}
.tl .it{{margin:0 0 22px;position:relative}}
.tl .it:before{{content:"";position:absolute;left:-26px;top:6px;width:11px;height:11px;border-radius:50%;background:var(--panel);border:3px solid var(--muted)}}
.tl .it.hot:before{{border-color:var(--accent);background:var(--accent)}}
.tl .d{{font-weight:600}} .tl .d .muted{{font-weight:400}}
.tl .q{{font-family:Georgia,serif;font-style:italic;margin:3px 0}}
.tl .en{{font-size:14px;color:var(--muted)}}
.tl figure{{margin-top:6px;max-width:760px}}
</style>
</head>
<body>
<header>
<h1>Hamel Bruynincx to Calkoen, Vienna, 15 January 1737: the numerical cipher, read</h1>
<div class="sub">Nationaal Archief, The Hague, 1.02.20 (Legatie Turkije) inv. 33, scan 114 · listed as open in the
<a href="https://cyphersolver.com/solve/7101.html">Cyphersolver Unsolved Catalogue, no. 7101</a></div>
<div class="status">Solved: homophonic letter cipher, numbers 1–186. {n_sense} of {n_groups} legible groups ({100*n_sense/n_groups:.1f}%) give sense</div>
<nav class="toc"><a href="#text">Text</a><a href="#scan">Scan viewer</a><a href="#inter">Interlinear</a><a href="#key">Key</a>
<a href="#how">How it was read</a><a href="#check">Checks</a><a href="#followup">Follow-up: other letters</a><a href="#open">Open points</a><a href="#tool">Encoder/decoder</a><a href="#files">Files</a></nav>
</header>
<main>

<section id="text">
<h2>The deciphered passage</h2>
<p>Jacob Jan Hamel Bruynincx, the Dutch envoy in Vienna, wrote to Cornelis Calkoen, the Dutch ambassador at Constantinople,
mostly in clear French. The secret part is in numbers: it starts in the lower half of the left page and runs onto the
right page, with a few clear words mixed in. Below, the cipher is <b>highlighted</b> and the clear text of the letter is left plain. The spelling of 1737 is kept.</p>
<div class="twocol">
<div><h3>French</h3><div class="prose">{FRENCH}</div></div>
<div><h3>English</h3><div class="prose">{ENGLISH}</div></div>
</div>
<p class="small muted">Context: Russia had been at war with the Ottoman Empire since 1735, and the Emperor Charles VI was bound to
Russia by their 1726 alliance. Austria entered the war in July 1737, six months after this letter. Edvard Carleson and
Carl Fredrik von Höpken were Sweden's chargés d'affaires at the Porte from December 1734, working toward a Swedish–Ottoman
treaty that Russia's partners watched with suspicion. The letter asks Calkoen to watch them.</p>
</section>

<section id="scan">
<h2>Scan viewer</h2>
<p class="small">Scan 114 (the official IIIF image, reduced). Hover or tap a cipher line to see its letters and its reading.
The overlay writes the key's letters (red) or the reading (blue) on top of each line.</p>
<div class="ctrl"><button id="bLetters">Show letters</button><button id="bReading">Show reading</button>
<button id="bNone" class="on">Plain scan</button><button id="bZoom">Zoom 2×</button></div>
<div id="vinfo" class="muted">Hover a line.</div>
<div id="viewer"><div class="inner"><img src="img/scan114_2000.jpg" alt="Scan 114: the cipher spread of the letter">
<svg viewBox="0 0 4920 3860" preserveAspectRatio="none" id="ov"></svg></div></div>
</section>

<section id="inter">
<h2>Transcription and decipherment, line by line</h2>
<p class="small">Each group shows the number as written (small) and its letter by the key (large); colour follows the letter.
Clear words of the letter are in grey italics; <span class="gap">▒</span> marks a hole or tear; a dashed border marks
an uncertain reading. Small grey letters at the top right are the <b>pencil glosses</b> a later reader wrote above the
groups in lines L16–L20; red ones disagree with the key. Hover a group to light up every occurrence of the same number.
Reading column: [ ] = clear text, &lt; &gt; = letters lost or left out by the encipherer.</p>
<p class="small">Before the cipher, in clear: <i>{E(CLEAR_BEFORE)}</i>, then a margin mark <code>/:54:/</code> (see Open points).</p>
<div class="inter" id="interbox">
{''.join(inter_rows)}
</div>
<p class="small">After the cipher the letter continues in clear: <i>Il y a des gens icy, qui veulent soutenir, qu'il y a des avis de
S<sup>t</sup> Petersbourg …</i></p>
</section>

<section id="key">
<h2>The key</h2>
<p>A homophonic table: each number stands for one letter, and the common letters have up to {NUMW[max_h]} numbers. {distinct} different
numbers occur, from 1 to 186. Laid out in rows of 27, most letters stay in the same column from row to row (e in column 6,
a in 10, d in 11, m in 18, l in 21, …), so the clerk's table was probably a grid with the alphabet in a fixed order. Rows 6 and 7
are shifted by one or two places, and row 3 (55–81) has its own order. In rows 1, 2, 4 and 5, {struct_fit} of the {struct_tot}
entries that share a column with another known entry agree with it.</p>
<div class="kgw">{''.join(grid)}</div>
<p class="small muted">Blank cells: numbers that do not occur in this letter. Dashed: 136 (damaged group, read from context). Red: 186 (unexplained).</p>
<div class="twocol">
<div><h3>Letter → numbers <span class="muted small">(superscript = occurrences)</span></h3>
<table class="t">{''.join(key_rows)}</table></div>
<div><h3>Copyable key</h3><pre>{E(key_copy)}</pre>
<p class="small">Notes: u and v have their own numbers (u 9 36 58 90 117, v 41 63 95), but the clerk wrote <i>gverre</i> with 41.
104 is y, used both in <i>pensés-y</i> and in <i>moy</i>. j, w and the accents do not occur. Plain text file: <a href="results/key.txt">results/key.txt</a>.</p></div>
</div>
</section>

<section id="how">
<h2>How it was read</h2>
<ol>
<li><b>Transcription.</b> All 34 cipher lines were transcribed from the 4920-pixel IIIF image, zooming into each group
(<a href="data/transcription.txt">data/transcription.txt</a>). The hand writes 1 as a dotted <i>i</i> (<code>i3</code> = 13,
<code>ii4</code> = 114), 6 with a tall loop like <i>b</i>, and 9 like <i>g</i>. 36 and 38 need care: <code>3b</code> versus <code>38</code>.</li>
<li><b>Pencil glosses.</b> A later reader wrote letters in pencil over lines L16–L20. They spell <i>…e avant la campagne; l'on croi[t] icy, que la Russie</i>
and gave about 30 numbers. This is key material on the page itself. Three glosses are wrong, though: the reader put <i>o</i> over 87, which the rest of the letter shows is <i>e</i>.</li>
<li><b>Cribs from context.</b> Applying the pencil letters exposed whole words at once: <code>3.26.6.22.49.10.13.19.6.40.33.43.33.49.73.34.46.6</code>
= <i>pressante necessite</i>, <code>72.60.73.51.36.49.73.33</code> = <i>les Russes</i>, <code>38.60.72.37.17.41.6.51.76.33</code> = <i>de la guerre</i>,
<code>13.6.22.33.51.57.34.19</code> = <i>ne seroit</i>. The clear words between the groups helped too: <i>car leur</i> + <code>43.35.40.38.36.34.46.33</code> = <i>conduite</i>,
<i>fort</i> + <code>22.9.3.6.16.19.33</code> = <i>su[s]pecte</i>, <i>en</i> + <code>37.62.44.21.87.100.6.51.76.33</code> = <i>Angleterre</i>.</li>
<li><b>Solver.</b> A homophonic simulated-annealing solver (a C port of AZdecrypt's core, scored on Jarl Van Eycke's French 5-gram table) was run with the clear words
held fixed, first seeded and then <i>blind</i>. It filled in <i>troupp[es] auxiliaires</i>, <i>votre opinion</i>, <i>Suedois</i> and others. Names it could not know
were then read from context: <code>70.64.76.72.73.57.62</code> = <i>Carlson</i> and <code>39.33.30.29.60.40</code> = <i>Hepken</i> (Carleson and Höpken).</li>
<li><b>Table structure.</b> The sequence <code>129.114.126.111.114.132.114.117.132</code> has the letter pattern of <i>l'Empereur</i>.
Every one of its numbers sits in the column the grid gives that letter (l 21, e 6, m 18, p 3, r 24, u 9), so the guess is confirmed
by the table, not just by the sense. The same check gives 18 = m, which turns R01 into <i>user de [186] même</i>.</li>
</ol>
<p class="small">Project method name (Cyphersolver's terms): <b>key from adjacent plaintext</b> (the pencil working letters and the letter's own clear text), extended
by a ciphertext-only solver; a blind run with no key also recovers most of it (next section). No earlier reading was found:
the catalogue entry records searches of editions, DECODE, Tomokiyo's Cryptiana and Lasry's work with no result.</p>
</section>

<section id="check">
<h2>Checks</h2>
<div class="twocol">
<div>
<h3>Blind solve, no key at all</h3>
<p class="small">Only the clear words were fixed. Token agreement with the key above, for the top restarts. Agreement stays below 100%
because the 5-gram table is modern French: it prefers <i>serait</i>, <i>pouvait</i>, <i>troupes</i>, and it cannot know the names or the clerk's slips.</p>
<table class="t"><tr><th>rank</th><th>score</th><th>agreement</th></tr>{blind_rows}</table>
</div>
<div>
<h3>Controls</h3>
<p class="small">Four passages of Voltaire's <i>Candide</i> were enciphered with this table, in the same layout (same positions of groups and clear words,
same length), then solved blind with the same settings. Accuracy is on cipher groups only.</p>
<table class="t"><tr><th>offset</th><th>numbers</th><th>accuracy</th></tr>{ctl_rows}</table>
</div>
</div>
<div class="twocol">
<div>
<h3>Pencil glosses vs key</h3>
<p class="small">{gl_ok} of {len(gl)} pencil letters agree with the key. The three that do not are all in L16, where the reader went wrong:
87 is <i>e</i> in <i>l'Empereur</i>, <i>se faire</i>, <i>le reste</i>, <i>Angle(terre)</i> and {cnt[87]-4} more places (not <i>o</i>);
22 is <i>s</i> (<i>pressante</i>, <i>Suedois</i>), not <i>r</i>; 26 is <i>r</i>, not <i>t</i>.</p>
<details><summary class="small">All {len(gl)} glosses</summary>
<table class="t"><tr><th>line</th><th>group</th><th>pencil</th><th>key</th><th></th></tr>{gl_rows}</table></details>
<figure style="margin-top:10px"><img src="img/pencil_glosses.jpg" alt="Pencil glosses over lines L16-L20">
<figcaption>Lines L16–L20 with the faint pencil letters above the groups.</figcaption></figure>
</div>
<div>
<h3>Off-pattern entries in the grid</h3>
<table class="t"><tr><th>no.</th><th>letter</th><th>col</th><th>column letters elsewhere</th></tr>{off_rows}</table>
<p class="small">Rows 1, 2, 4 and 5 only. Row 3 (55–81) keeps e, a, d, h, c, g in their usual columns but moves i, o, u, n, m, t, l, s, r, x
five or so places left, so it is left out of this check. 50 = p in <i>trouppes</i> sits where rows 1 and 4 have y;
it may be a slip for 30 (p in the same row).</p>
</div>
</div>
</section>

<section id="followup">
<h2>Follow-up: the other letters in inv. 33</h2>
<p>After this reading was confirmed, Cyphersolver suggested the next place to look: the rest of inv. 33, 160 scans of
Hamel Bruynincx's letters to Calkoen from 1734 to 1737. A second text in the same table would test the key and could settle 136 and 186.</p>
<div class="note"><b>Result: there is no second cipher in the folder.</b> Scan 114 is the only enciphered passage. The letters do tell the
story of the key, though. Calkoen asked for it. Hamel Bruynincx sent it on 6 November 1736 and wrote that it "can be changed seven
times". Calkoen then wrote back in it: a letter of his from Pera dated 15 February 1737, "almost all in cipher", reached
Vienna on 22 March. That letter is not in inv. 33, and none of the places where it or the key sheet may survive is online.</div>

<h3>How the folder was checked</h3>
<ul>
<li>All 160 scans were downloaded at full resolution from the Nationaal Archief's IIIF server and laid out on contact sheets, six to a sheet.
A block of dotted numbers like the one on scan 114 is easy to see at that size. There is no other.</li>
<li>Scans 104–160 cover the time the key was in use, from letter no. 30 of 6 November 1736 (which carried it) to no. 16 of
30 December 1737. Every written half-page was read again from the full-resolution file, including margins, P.S.s, sideways notes and
additions between the lines. The only numbers are dates, letter numbers, receipt notes and counts of packets, troops and cannon.</li>
<li>Scans 1–103 are letters written before the key was sent, so they cannot use it.</li>
<li>The cipher on scan 114 stands alone. The clear text before it ends on scan 113, and the text after it carries on, in clear, on scan 115.</li>
</ul>
<p class="small">Notes for each scan, the quotations in full and the archive leads are in <a href="results/followup_inv33.txt">results/followup_inv33.txt</a>.</p>

<h3>The key's history, from the letters</h3>
<div class="tl">
<div class="it"><div class="d">22 June 1736 <span class="muted">· no. 22, from Mannersdorf · {scan(75)}</span></div>
<div class="q">Quant au Chiffre, dont nous pourrions avoir besoign, j'en prepareray un, apres mon retour a Vienne, et Vous l'envoyeray
par la premiere occasion sûre, qui se presentera.</div>
<div class="en">As for the cipher we might need, I will prepare one after I return to Vienna and send it to you by the first safe opportunity.</div>
<figure><img src="img/f0075_chiffre.jpg" alt="Scan 75: Quant au Chiffre ..." loading="lazy"></figure></div>

<div class="it"><div class="d">12 July 1736 <span class="muted">· no. 23, P.S. · {scan(79)}</span></div>
<div class="q">P.S. Le Ciffre que j'ay dessein de vous envoyer, n'attend qu'aprez une occasion sûre, pour vous la pouvoir faire tenir.</div>
<div class="en">The cipher I mean to send you is only waiting for a safe opportunity to get it to you.</div>
<figure style="max-width:420px"><img src="img/f0079_ps.jpg" alt="Scan 79: P.S. Le Ciffre ..." loading="lazy"></figure></div>

<div class="it"><div class="d">Later in July 1736 <span class="muted">· P.S. marked no. 25 · {scan(84)}</span></div>
<div class="q">Je n'ose pas encore hazarder le Ciffre, mais dés qu'il se presentera, ou que vous m'indiquerez Monsieur une occasion sûre, je vous l'envoyeray.</div>
<div class="en">I do not dare risk the cipher yet; as soon as a safe opportunity comes, or you tell me of one, I will send it. This letter itself went
with an Imperial dispatch to Talman, the Emperor's resident at Constantinople, under cover of the commandant of Belgrade.</div>
<figure style="max-width:560px"><img src="img/f0084_ciffre.jpg" alt="Scan 84: Je n'ose pas encore hazarder le Ciffre" loading="lazy"></figure></div>

<div class="it hot"><div class="d">6 November 1736 <span class="muted">· no. 30, P.S. · {scan(106)}, left page</span></div>
<div class="q">P.S. Vous trouverés encore cy joint, Monsieur, Les Chiffres, que vous m'aviés demandé, /: ayant jugé cette occasion pour la plus
sûre :/ du reste on les peut changer sept fois comme vous voyez Monsieur.</div>
<div class="en">You will also find enclosed, Sir, the ciphers you asked me for, as I judged this the safest opportunity. Besides, as you see,
they can be changed seven times. (See the next part for what "seven times" matches in the table.)</div>
<figure style="max-width:520px"><img src="img/f0106_chiffres.jpg" alt="Scan 106: P.S. ... Les Chiffres ... sept fois" loading="lazy"></figure></div>

<div class="it"><div class="d">21 November 1736 <span class="muted">· no. 31 · {scan(106)}, right page, to {scan(107)}</span></div>
<div class="q">Esperant cependant, que vous aurez bien reçu Mon Chiffre, que je vous ay envoyé par le Courrier de Mons.<sup>r</sup> Robinson,
qui est parti d'icy le 6. de ce Mois, avec ma lettre et deux Paquets joints, sub N.<sup>o</sup> 30.</div>
<div class="en">The key travelled with the courier of Thomas Robinson, the British envoy in Vienna.</div>
<figure><img src="img/f0106_mon_chiffre.jpg" alt="Scan 106: vous aurez bien reçu Mon Chiffre" loading="lazy"></figure></div>

<div class="it hot"><div class="d">15 January 1737 <span class="muted">· no. 2 · {scan(114)}</span></div>
<div class="en" style="color:inherit">The passage read in this report: the only text in the key that survives in the folder.</div></div>

<div class="it hot"><div class="d">15 February 1737 <span class="muted">· Calkoen at Pera, reported in no. 6 of 13 April · {scan(124)}–{scan(125, "125")}</span></div>
<div class="en" style="color:inherit">The post at Paraćin had stripped the English courier of all his dispatches except those for England and for Robinson's
secretary. Hamel Bruynincx and the secretary complained to Count Königsegg, President of the War Council. On 22 March the
<i>Conseil de Guerre</i> sent on the packet "taken at the frontier from the English courier". In it was:</div>
<div class="q">une lettre presque toutte en Chiffre [da]tée a Pera le 15. de fevr.<sup>er</sup>; avec deux autres datées de là le 24. de fevr.<sup>er</sup>;
et une quatriéme fermée pour Mons.<sup>r</sup> Gallieri</div>
<div class="en">a letter almost all in cipher, dated Pera 15 February, with two more of the 24th, and a fourth, sealed, for Mr Gallieri
(probably Jacob Gallieris, the Dutch envoy at the Imperial Diet). So Calkoen used the table too.</div>
<div class="twocol" style="margin-top:6px"><figure><img src="img/f0124_parakin.jpg" alt="Scan 124: the post at Parakin stripped the courier" loading="lazy">
<figcaption>{scan(124)}: "Le Courrier avoit declaré qu'a Parakin la Poste l'avoit depoüillé de toutes ses Depeches …"</figcaption></figure>
<figure><img src="img/f0125_conseil.jpg" alt="Scan 125: Le 22. de Mars suivant, le Conseill de Guerre m'envoya le même Paquet" loading="lazy">
<figcaption>{scan(125)}: "Le 22. de Mars suivant, Le Conseill de Guerre m'envoya Le même Paquet …"</figcaption></figure></div>
<figure><img src="img/f0125_pera.jpg" alt="Scan 125: une lettre presque toutte en Chiffre datée a Pera le 15. de fevr." loading="lazy"></figure></div>

<div class="it"><div class="d">13 April 1737 <span class="muted">· no. 6 · {scan(125)}</span></div>
<div class="q">Quant au Contenu de vôtre Lettre en Chiffre, je ne sçaurois, qu'en approuver extremement, et applaudir le contenu […]
Et comme Vous m'en recommendez fort le secret, vous pouvez avoir l'Esprit en repos là dessus, que je n'en ay fait, ni feray autre usage,
que pour le bien public, sans vous exposer a rien.</div>
<div class="en">As for the content of your letter in cipher, I can only approve it highly […] and since you strongly urge secrecy, rest
assured that I have made and will make no use of it except for the public good, without exposing you to anything.</div>
<figure><img src="img/f0125_contenu1.jpg" alt="Scan 125: Quant au Contenu de vôtre Lettre en Chiffre" loading="lazy">
<img src="img/f0125_contenu2.jpg" alt="Scan 125 right: je ne sçaurois, qu'en approuver extremement" loading="lazy" style="margin-top:4px;max-width:620px"></figure></div>

<div class="it"><div class="d">May–December 1737 <span class="muted">· nos. 7–16 · scans 128–160</span></div>
<div class="en" style="color:inherit">No further mention of the cipher. Carlson, enciphered on scan 114, is named in clear in no. 9 ({scan(133)}).
Austria joined the war that July. By December the letters went by Poland and Dresden because the road through Turkey was "trop
dangereux … De peur d'Interception, d'ouverture, et de distraction" ({scan(154)}).</div></div>
</div>

<h3>"On les peut changer sept fois"</h3>
<p>The P.S. sent with the table says the ciphers "can be changed seven times", and the key fits that. The numbers go up to 186, which fills
seven rows of 27 (1–189), and each row is close to a full alphabet. {' and '.join(f'<i>{l}</i>' for l in sorted(full_rows))} {'has' if len(full_rows) == 1 else 'have'} one number in each of the seven rows.
No letter has more than {NUMW[max_h]} numbers. Only {NUMW[len(same_row)]} letters have two numbers in the same row:
{'; '.join(f'<i>{l}</i> ({" and ".join(map(str, ns))}, row {r})' for l, r, ns in same_row)}. 50 is the off-pattern entry noted under Checks.
So the table gives each letter up to seven numbers, one per row, and the encipherer may use any of them. That is a natural reading of
<i>changer sept fois</i>. Rows 6 and 7 are little used in this letter, which is why most letters show five numbers or fewer here.</p>
<div class="kgw"><table class="t rt"><tr><th>letter</th><th>numbers</th>{row_head}</tr>{''.join(row_tab)}</table></div>
<p class="small muted">Shaded: two numbers for one letter in the same row.</p>

<h3>Where the rest of the traffic may be</h3>
<p>None of these items is digitised. The Nationaal Archief viewer lists them as physical only, with no scans, so they need a reading-room
visit or a scan-on-demand order. In order of promise:</p>
<table class="t">
<tr><th>archive · inv.</th><th>what it is</th><th>what it may hold</th></tr>
<tr><td>1.10.16.01 (Calkoen family) · 254</td><td>Calkoen's <i>verbaal</i> for 1737: minutes of his letters, with the numbered pieces he received</td>
<td>His minute of the letter of 15 February 1737, perhaps in clear: a plaintext for the second cipher text, if that turns up</td></tr>
<tr><td>1.10.16.01 · 401</td><td>Letters from Hamel Bruynincx, Dutch envoy in Vienna, 1728–1737, in Calkoen's own papers</td>
<td>The key sheet sent on 6 November 1736, or Calkoen's working copy of it</td></tr>
<tr><td>1.02.05 (Legatie Duitse Keizer) · 50, 51</td><td>Hamel Bruynincx's <i>verbalen</i> for 1736 and 1737 (vols. XLVIII, XLIX)</td>
<td>The Vienna side: his drafts of the letters to Calkoen, and perhaps his decipherment of Calkoen's letter</td></tr>
<tr><td>1.02.05 · 121</td><td>Ciphers "for his secret correspondence with the States-General and with other envoys of the Republic", 1739 and undated</td>
<td>The legation's keys, inherited by Van Burmania; this table may be among them</td></tr>
<tr><td>1.02.05 · 120</td><td>Draft decipherments of secret papers by secretary Dorte, 1741–1742</td>
<td>Later, but shows the legation deciphering in house</td></tr>
<tr><td>1.01.02 (States-General), Secrete kas</td><td>156 letters of Hamel Bruynincx to the States-General (count from Cyphersolver's survey of section VI.C)</td>
<td>Letters to The Hague probably used the States-General's own keys, not this table</td></tr>
</table>
<p class="small">One more possibility, not checked: Calkoen's packet lay with the Imperial War Council from the seizure at Paraćin until
22 March 1737. If Vienna's cipher office copied it, a copy could be in the Haus-, Hof- und Staatsarchiv.</p>

<h3>Other cipher material nearby (other systems)</h3>
<ul class="small">
<li><b>1.02.20 inv. 17</b>, "Sleutels geheimschrift" (undated, digitised): Dutch nomenclators; a Latin table on scan 39 (<i>a</i> = 45, 66, 99);
a French page-and-line code on scan 68; enciphered copies of 1715 on scans 106–107 and 116–128. None of it is this table. Frames 100–101 of the
same folder are Cyphersolver's open catalogue no. 7133: an intercepted French dispatch of 30 April 1715 with about 300 number groups
between clear French words. The keys kept in this folder may bear on it. It has nothing to do with Hamel Bruynincx's table and was not pursued here.</li>
<li><b>1.02.20 inv. 9</b> (Hamel Bruynincx's letters of 1718): no cipher. Inv. 7 and 11 (minutes of 1701–1704 and 1718) date from long before this key.</li>
</ul>
</section>

<section id="open">
<h2>Open points</h2>
<ul>
<li><b>186</b> (R01) stands between <i>de</i> and <i>même</i> and fits no letter. It may be a null, or a slip.</li>
<li><b>Damage, L05–L08.</b> A hole and a tear take out groups. L05 <code>136?</code> is cut at the hole and read as <i>s</i> (<i>les trente</i>) only from
context. L07 <code>57 1· ▒ ·7 8? 103</code> should be <i>hommes</i>, but only <i>o … s</i> is certain. <i>Qu'il doit p[ar le] t[r]aitté</i> is restored from sense.</li>
<li><b>Clerk's slips</b>, kept as written: <i>aute</i> for <i>autre</i>, <i>negotiaions</i>, <i>supecte</i>, <i>gverre</i>; <i>guarde</i> and <i>Hepken</i> (Höpken) are period or phonetic spellings.</li>
<li><b>“l'on croit icy, que la Russie;”</b> has no verb as written: the cipher stops at <i>Russie</i> and the clear text goes on <i>; Et que …</i>.</li>
<li><b>The margin mark <code>/:54:/</code></b> before line L01 is in Dutch round brackets. 54 does not occur in the cipher; it is column 27 of row 2,
a column with no letter in any row. It may be a paragraph or reference mark.</li>
<li><b>No second text in this table is online.</b> The rest of inv. 33 has none (see <a href="#followup">Follow-up</a>). Calkoen's
cipher letter of 15 February 1737, or the key sheet itself, would settle 136 and 186. They may be in the Calkoen papers (1.10.16.01 inv. 254, 401)
or the Vienna legation archive (1.02.05 inv. 51, 121), none of which is digitised.</li>
</ul>
</section>

<section id="tool">
<h2>Encoder / decoder</h2>
<div class="twocol">
<div><h3>Numbers → letters</h3>
<textarea id="dIn">13.6.22.33.51.57.34.19.7.21.30.64.49.80.8.73.103.56.59.72.6</textarea>
<div class="ctrl"><button id="dGo">Decode</button></div><pre id="dOut"></pre></div>
<div><h3>Letters → numbers</h3>
<textarea id="eIn">pensés-y et mandés-moy votre opinion</textarea>
<div class="ctrl"><button id="eGo">Encode (random homophones)</button></div><pre id="eOut"></pre></div>
</div>
</section>

<section id="files">
<h2>Files</h2>
<ul class="small">
<li><a href="data/transcription.txt">data/transcription.txt</a>: transcription, one row per manuscript line, with pencil glosses</li>
<li><a href="results/reading.txt">results/reading.txt</a>: groups, letters and reading per line · <a href="results/key.txt">results/key.txt</a> ·
<a href="results/plaintext_fr.txt">plaintext_fr.txt</a> · <a href="results/translation_en.txt">translation_en.txt</a> · <a href="results/validation.txt">validation.txt</a></li>
<li><a href="results/followup_inv33.txt">results/followup_inv33.txt</a>: the follow-up sweep of inv. 33, with notes for each scan, the passages about the cipher, and the archive leads;
excerpts from the letters in img/f0075_chiffre.jpg … img/f0125_contenu2.jpg</li>
<li><a href="data/NL-HaNA_1.02.20_33_0114.jpg">data/NL-HaNA_1.02.20_33_0114.jpg</a>: full-resolution scan from the Nationaal Archief IIIF server</li>
<li>work/: <code>tx.py</code> (parser), <code>show.py</code> (decode with a key), <code>mkstream.py</code> + <code>azsolve.c</code> (solver), <code>consensus.py</code>, <code>agree.py</code>,
<code>control.py</code>, <code>reading.py</code>, <code>build_report.py</code>; <code>key_seed.txt</code> (pencil + first cribs), <code>key_final.txt</code>; solver runs in work/runs/</li>
</ul>
<pre>cd work
cc -O3 -o azsolve azsolve.c -lm -lpthread
gunzip -c path/to/AZdecrypt/N-grams/Languages/5-grams_french_jarlve_wortschatz_v1.gz &gt; fr5.bin
python3 show.py key_final.txt                      # decode the transcription with the key
python3 mkstream.py runs/blind.txt                 # stream with clear words as fixed letters
./azsolve runs/blind.txt fr5.bin -A 26 -n 5 -factor 59.47 -ew 1 -temp 800 -iters 10000000 -r 64 -out runs/blind.out $(cat runs/blind.txt.fix)
python3 agree.py runs/blind.out key_final.txt 8    # token agreement with the key
python3 build_report.py</pre>
<h3>Sources</h3>
<ul class="small">
<li>Catalogue entry: <a href="https://cyphersolver.com/solve/7101.html">cyphersolver.com/solve/7101.html</a> (Daniel Bourdeau, text CC BY 4.0)</li>
<li>Scan: <a href="https://www.nationaalarchief.nl/onderzoeken/archief/1.02.20/invnr/%4033/file/NL-HaNA_1.02.20_33_0114">Nationaal Archief, 1.02.20 inv. 33, NL-HaNA_1.02.20_33_0114</a>
(<a href="https://service.archief.nl/iip/iipsrv?IIIF=34/fd/7c/b8/c7/d3/44/b7/b9/69/10/ad/45/2c/5e/94/7b027a88-533d-48ef-90cc-883c87a9e955.jp2/full/full/0/default.jpg">IIIF full image</a>)</li>
<li>French 5-grams: AZdecrypt (Jarl Van Eycke), <code>5-grams_french_jarlve_wortschatz_v1</code>. Control text: Voltaire, <i>Candide</i>, Project Gutenberg #4650.</li>
<li>Swedish envoys: <a href="https://en.wikipedia.org/wiki/List_of_ambassadors_of_Sweden_to_Turkey">List of ambassadors of Sweden to Turkey</a>;
<a href="https://runeberg.org/authors/hopkecar.html">Höpken, Carl Fredrik von</a> (Runeberg).</li>
</ul>
<p class="small muted">Deciphered 2026-12-10.</p>
</section>
</main>
<script>
const KEY={KEYJS};
const OV={OVJS};
const NS='http://www.w3.org/2000/svg';
const ov=document.getElementById('ov'), info=document.getElementById('vinfo');
let mode='none';
function drawOv(){{
  ov.innerHTML='';
  for(const o of OV){{
    const r=document.createElementNS(NS,'rect');
    r.setAttribute('x',o.x0-20);r.setAttribute('y',o.y-80);r.setAttribute('width',o.x1-o.x0+40);r.setAttribute('height',105);
    r.setAttribute('class','band');r.dataset.line=o.lab;
    r.addEventListener('mouseenter',()=>hl(o.lab,false));r.addEventListener('click',()=>hl(o.lab,true));
    ov.appendChild(r);
    if(mode!=='none'){{
      const t=document.createElementNS(NS,'text');
      t.setAttribute('x',o.x0);t.setAttribute('y',o.y+38);
      t.setAttribute('class','ovt'+(mode==='reading'?' rd':''));
      if(mode==='letters'){{t.setAttribute('textLength',o.x1-o.x0);t.setAttribute('lengthAdjust','spacing');}}
      t.textContent=mode==='reading'?o.reading:o.text;ov.appendChild(t);
    }}
  }}
}}
function hl(lab,scroll){{
  document.querySelectorAll('.band').forEach(b=>b.classList.toggle('hl',b.dataset.line===lab));
  document.querySelectorAll('.row').forEach(r=>r.classList.toggle('hl',r.dataset.line===lab));
  const o=OV.find(x=>x.lab===lab);
  info.innerHTML='<b>'+lab+'</b> &nbsp;<span class="mono">'+o.text.replace(/</g,'&lt;')+'</span><br><i>'+o.reading.replace(/</g,'&lt;')+'</i>';
  if(scroll){{const r=document.querySelector('.row[data-line="'+lab+'"]');r&&r.scrollIntoView({{behavior:'smooth',block:'center'}});}}
}}
for(const [id,m] of [['bLetters','letters'],['bReading','reading'],['bNone','none']]){{
  document.getElementById(id).onclick=()=>{{mode=m;document.querySelectorAll('#bLetters,#bReading,#bNone').forEach(b=>b.classList.remove('on'));
    document.getElementById(id).classList.add('on');drawOv();}};
}}
let zoom=false;
document.getElementById('bZoom').onclick=e=>{{zoom=!zoom;document.querySelector('#viewer .inner').style.width=zoom?'200%':'100%';e.target.classList.toggle('on',zoom);}};
if(location.search.includes('ov=letters'))mode='letters';if(location.search.includes('ov=reading'))mode='reading';
drawOv();
document.querySelectorAll('.row').forEach(r=>r.addEventListener('mouseenter',()=>hl(r.dataset.line,false)));
// same-number highlight
function same(n,on){{document.querySelectorAll('[data-n="'+n+'"]').forEach(e=>e.classList.toggle('same',on));}}
document.querySelectorAll('.tk[data-n],.kg td[data-n],.kn').forEach(e=>{{
  e.addEventListener('mouseenter',()=>same(e.dataset.n,true));e.addEventListener('mouseleave',()=>same(e.dataset.n,false));
  if(e.classList.contains('tk')){{const n=e.dataset.n;const c=document.querySelectorAll('.tk[data-n="'+n+'"]').length;
    e.title=(e.title?e.title+' · ':'')+n+' = '+(KEY[n]||'?')+' ('+c+'× in the letter)';}}
}});
// decoder / encoder
document.getElementById('dGo').onclick=()=>{{
  const t=document.getElementById('dIn').value;
  document.getElementById('dOut').textContent=t.replace(/\\d+/g,m=>KEY[m]||'['+m+']').replace(/[.\\s]+(?=[a-z\\[])/g,'').replace(/\\./g,'');
}};
const BYL={{}};for(const [n,l] of Object.entries(KEY)){{(BYL[l]=BYL[l]||[]).push(+n);}}
document.getElementById('eGo').onclick=()=>{{
  let t=document.getElementById('eIn').value.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase();
  t=t.replace(/j/g,'i').replace(/w/g,'vv');
  const out=[];for(const ch of t){{if(BYL[ch]){{const a=BYL[ch];out.push(a[Math.floor(Math.random()*a.length)]);}}}}
  document.getElementById('eOut').textContent=out.join('.')+'.';
}};
document.getElementById('dGo').click();document.getElementById('eGo').click();
</script>
</body>
</html>
'''
open(os.path.join(R, 'index.html'), 'w').write(page)
print('wrote index.html', len(page))
