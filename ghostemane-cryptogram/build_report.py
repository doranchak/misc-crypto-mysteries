"""Build index.html from template.html.

Inputs (all in this folder):
  transcription_numbers.txt   25x25 symbol numbers 0-67 (ShadowWolf's numbering, Norbert's corrections)
  transcription_letters.txt   the same grid in Matthew Brown's letter alphabet (Norbert's corrections)
  work/final_key.json         symbol number -> plaintext character
  results/red_marks.json      red blobs found in images/ghostemane-cipher-1133.jpg (work/make_glyphs.py)
  results/solver_results.json reading-order scan, controls and shuffled nulls (work/run_scan.sh)
  results/bigram_repeats.json repeated-bigram counts vs 5000 shuffles
The script re-derives both plaintexts and stops if they differ from the expected text."""
import json, collections, hashlib
from pathlib import Path

D = Path(__file__).resolve().parent
G = [[int(x) for x in l.split()] for l in (D / 'transcription_numbers.txt').read_text().split('\n') if l.strip()]
L = [l for l in (D / 'transcription_letters.txt').read_text().split('\n') if l.strip()]
N = 25
assert len(G) == N and all(len(r) == N for r in G) and len(L) == N and all(len(r) == N for r in L)
key = {int(k): v for k, v in json.loads((D / 'work/final_key.json').read_text()).items()}
assert sorted(key) == list(range(68))

# the two transcriptions must be the same partition of the 625 cells
m1, m2 = {}, {}
for r in range(N):
    for c in range(N):
        assert m1.setdefault(G[r][c], L[r][c]) == L[r][c] and m2.setdefault(L[r][c], G[r][c]) == G[r][c]


def spiral(n):
    top, bot, l, r = 0, n - 1, 0, n - 1
    out = []
    while top <= bot and l <= r:
        out += [(top, c) for c in range(l, r + 1)]
        out += [(rr, r) for rr in range(top + 1, bot + 1)]
        if top < bot:
            out += [(bot, c) for c in range(r - 1, l - 1, -1)]
        if l < r:
            out += [(rr, l) for rr in range(bot - 1, top, -1)]
        top += 1; bot -= 1; l += 1; r -= 1
    return out


SP = spiral(N)
pt = ''.join(key[G[r][c]] for r, c in SP)
sha = hashlib.sha256(pt.encode()).hexdigest()
assert pt.startswith('UHAVEFOUNDTHEFRAME') and pt.endswith('ENTER…'), pt[:40]

red = json.loads((D / 'results/red_marks.json').read_text())
blobs = red['blobs']
rows1 = []
for c in range(1, N + 1):
    mine = [b for b in blobs if b['col'] == c]
    rows1.append(max(mine, key=lambda b: b['area'])['row'] if mine else None)
layer1 = ''.join(chr(64 + r) if r else '' for r in rows1)
assert layer1 == 'FRAMEDECODEATGMAILDOTCOM', layer1

solver = json.loads((D / 'results/solver_results.json').read_text())
bigr = json.loads((D / 'results/bigram_repeats.json').read_text())

# readings for the chart: forward and reversed score per reading family
sc = {r['reading']: r['score'] for r in solver['readings']}
LABELS = [
    ('spiralcw', 'Clockwise spiral from the top-left corner'),
    ('spiralccw', 'Counter-clockwise spiral from the top-left corner'),
    ('rows', 'Rows, left to right'),
    ('rowsRL', 'Rows, right to left'),
    ('rboust', 'Rows, alternating direction'),
    ('cols', 'Columns, top to bottom'),
    ('colsBT', 'Columns, bottom to top'),
    ('cboust', 'Columns, alternating direction'),
    ('diag', 'Diagonals'),
    ('adiag', 'Anti-diagonals'),
    ('dboust', 'Diagonals, zigzag'),
]
chart = [{'id': k, 'label': lab, 'fwd': sc[k], 'rev': sc[k + '_rev']} for k, lab in LABELS]
per = [k for k in sc if k.startswith('per') and not k.endswith('_rev')]
pk = max(per, key=lambda k: max(sc[k], sc[k + '_rev']))
chart.append({'id': 'per', 'label': f'Period-p transposition, best of {len(per)} periods (p={pk[3:]})', 'fwd': sc[pk], 'rev': sc[pk + '_rev']})
wd = [k for k in sc if k.startswith('wrapdiag') and not k.endswith('_rev')]
wk = max(wd, key=lambda k: max(sc[k], sc[k + '_rev']))
chart.append({'id': 'wrap', 'label': f'Wrapped diagonals, best of {len(wd)} slopes', 'fwd': sc[wk], 'rev': sc[wk + '_rev']})
nreadings = sum(1 for k in sc if not k.startswith('spiralin_out'))

cnt = collections.Counter(G[r][c] for r in range(N) for c in range(N))
hom = collections.defaultdict(list)
for s in sorted(key):
    hom[key[s]].append(s)
ptc = collections.Counter(pt)

data = dict(
    grid=G, letters=L, key={str(k): v for k, v in key.items()}, counts={str(k): cnt[k] for k in range(68)},
    plaintext=pt, sha=sha, layer1rows=rows1, layer1=layer1, blobs=blobs,
    chart=chart, controls=solver['controls'], nulls=solver['nulls'], nreadings=nreadings,
    bigram=bigr, ptcounts=dict(ptc), homs={k: v for k, v in hom.items()},
)
html = (D / 'template.html').read_text()
assert html.count('/*DATA*/null') == 1
html = html.replace('/*DATA*/null', json.dumps(data, ensure_ascii=False, separators=(',', ':')))
(D / 'index.html').write_text(html)
print('index.html', len(html), 'bytes; layer1', layer1, '; layer2 sha256', sha[:16])
