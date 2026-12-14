#!/opt/homebrew/bin/python3.11
"""Build ../index.html (self-contained apart from the img/ crops) from the transcription and key tables."""
import sys, json, html; sys.path.insert(0, '.')
from tr import toks, GLYPH
K = json.load(open('../results/key_table.json'))
META = json.load(open('../results/glyph_meta.json'))
PER = json.load(open('../results/period_test.json'))

ROWNAME = {'a': 'α', 'b': 'β', 'c': 'γ'}
# predicted alchemical code points for row gamma letters that do not occur in the message
ALCH = {'A': 0x1F701, 'B': 0x1F702, 'C': 0x1F703, 'D': 0x1F704, 'E': 0x1F705, 'F': 0x1F706, 'G': 0x1F707, 'H': 0x1F708,
        'I': 0x1F709, 'J': 0x1F70A, 'K': 0x1F70B, 'L': 0x1F70C, 'M': 0x1F70D, 'N': 0x1F70E, 'O': 0x1F70F,
        'R': 0x1F715, 'S': 0x1F716, 'T': 0x1F717, 'U': 0x1F718, 'V': 0x1F719, 'W': 0x1F71A, 'X': 0x1F71B, 'Y': 0x1F71C, 'Z': 0x1F71D}
OBS_C = set(K['letter_to_symbols']['c'])
SHORT = {'TE': 'Ŧ-like', 'C': 'C', 'HASH': '#', 'EPS': '€'}

# per-symbol stats
symrow = {}; symcount = {}
for m in META:
    symrow[m['sym']] = m['row']; symcount[m['sym']] = symcount.get(m['sym'], 0) + 1

data = dict(toks=toks, meta=META, key=K['key'], inv=K['letter_to_symbols'], glyph=GLYPH,
            alch={L: v for L, v in ALCH.items()}, obs_c=sorted(OBS_C))

def symimg(s, h=46):
    return f'<img class="sy" src="img/sym/{s}.png" style="height:{h}px" alt="{html.escape(GLYPH[s])}" title="{s}: {html.escape(GLYPH[s])}">'

# key grid per row
def row_grid(r):
    inv = K['letter_to_symbols'][r]; out = []
    for i in range(26):
        L = chr(65 + i)
        if L in inv:
            cells = ''.join(symimg(s, 40) for s, n in inv[L])
            note = ' '.join(f'{s}×{n}' for s, n in inv[L])
            cls = 'kc'
            if (r, L) in (('a', 'R'), ('a', 'T'), ('b', 'P'), ('c', 'P')): cls += ' warn'
            out.append(f'<div class="{cls}" title="{note}"><b>{L}</b>{cells}<span>{html.escape(" / ".join(SHORT.get(s, GLYPH[s].split(" ")[0]) for s, n in inv[L]))}</span></div>')
        elif r == 'c' and L in ALCH:
            out.append(f'<div class="kc pred" title="not in the message; predicted from the Unicode order"><b>{L}</b><span class="al">{chr(ALCH[L])}</span><span>U+{ALCH[L]:X}?</span></div>')
        elif r == 'c' and L in 'PQ':
            out.append(f'<div class="kc pred" title="not in the message (P only as a slip); two of U+1F710 to U+1F714"><b>{L}</b><span class="al">?</span><span>1F710–14</span></div>')
        else:
            out.append(f'<div class="kc none"><b>{L}</b><span class="al">·</span><span>not used</span></div>')
    return '<div class="kgrid">' + ''.join(out) + '</div>'

# symbol -> letter table
sym_rows = []
for r in 'abc':
    for s, L in sorted(K['key'][r].items(), key=lambda x: (x[1], x[0])):
        letters = [f'{l}×{n}' for l, ns in K['letter_to_symbols'][r].items() for (ss, n) in ns if ss == s]
        sym_rows.append(f'<tr><td>{symimg(s, 34)}</td><td><code>{s}</code></td><td>{html.escape(GLYPH[s])}</td><td>{ROWNAME[r]}</td><td><b>{", ".join(letters)}</b></td></tr>')

# transcription strip, line by line (lines of the paper)
lines_txt = open('../results/transcription.txt').read().strip().split('\n')
strip = []; gi = 0
for ln, line in enumerate(lines_txt):
    cells = []
    for t in line.split():
        if t in ('|', '||'):
            cells.append(f'<div class="bar">{"‖" if t == "||" else "|"}</div>')
        else:
            m = META[gi]; slip = any(s[0] == gi for s in K['slips'])
            cells.append(f'<div class="gl r{m["row"]}{" slip" if slip else ""}" title="#{gi} {m["sym"]} = {html.escape(GLYPH[m["sym"]])}; row {ROWNAME[m["row"]]}">'
                         f'<img src="img/g/{gi:03d}.png" alt="{m["sym"]}"><span class="nm">{m["sym"]}</span><span class="lt">{m["plain"]}{"*" if slip else ""}</span></div>')
            gi += 1
    strip.append(f'<div class="pline"><div class="lno">line {ln + 1}</div>' + ''.join(cells) + '</div>')

per_rows = ''.join(f'<tr><td>{p}</td><td>{c}</td><td>{r_}</td></tr>' for (p, c, _), (_, r_, _) in zip(PER['continuous'], PER['restart_each_sentence']))
rep_rows = ''.join(f'<tr><td><code>{" ".join(x["ngram"])}</code></td><td>{", ".join(map(str, x["abs"]))}</td><td>{", ".join(map(str, x["abs_gaps"]))}</td><td>{", ".join(map(str, x["rel"]))}</td></tr>' for x in PER['repeats'])

nulls = sorted(float(open(f'../results/null/null_{k}_out.txt').read().split('BEST ')[1].split()[0]) for k in range(20))

T = open('report_template.html').read()
out = (T.replace('%%DATA%%', json.dumps(data, ensure_ascii=False))
        .replace('%%GRID_A%%', row_grid('a')).replace('%%GRID_B%%', row_grid('b')).replace('%%GRID_C%%', row_grid('c'))
        .replace('%%SYMROWS%%', '\n'.join(sym_rows)).replace('%%STRIP%%', '\n'.join(strip))
        .replace('%%PERROWS%%', per_rows).replace('%%REPROWS%%', rep_rows)
        .replace('%%TRANSCRIPTION%%', html.escape(open('../results/transcription.txt').read().strip()))
        .replace('%%NULLS%%', ', '.join(f'{v:.0f}' for v in nulls)))
open('../index.html', 'w').write(out)
print('ok', len(out))
