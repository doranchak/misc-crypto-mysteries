"""Write patterns.tsv for initscan: the code lines (with ambiguity sets), within-line permutation
controls, and planted controls (initials of real 9-13 word windows from random Gutenberg books).
Usage: python make_patterns.py <one_shard.parquet>   (writes ../results/patterns.tsv, ../results/planted.json)"""
import sys, random, re, json, os
import pyarrow.parquet as pq
H = os.path.dirname(os.path.abspath(__file__))
random.seed(1948)
LINES = {  # name: (pattern, maxmis, repmis)
    'L1':  ('[MW]RGOABABD', 3, 1),
    'L2x': ('[MW]LIAOI', 1, -1),
    'L3':  ('[MWN]TBIMPANETP', 4, 2),
    'L4':  ('MLIABOAIAQC', 4, 2),
    'L4noO': ('MLIABAIAQC', 4, 2),
    'L5':  ('[IV]TTMTSAMST[GC]A[BR]', 5, 3),
    'L1W': ('WRGOABABD', 3, 1),
    'L1M': ('MRGOABABD', 3, 1),
}
rows = []
for k, (p, mm, rm) in LINES.items():
    rows.append((k, mm, rm, p))
# within-line permutation controls (letters only, ambiguity sets kept on their letter)
def toks(p):
    return re.findall(r'\[[A-Z]+\]|[A-Z]', p)
for k in ['L1', 'L3', 'L4', 'L5']:
    p, mm, rm = LINES[k]
    t = toks(p)
    for i in range(20):
        u = t[:]
        random.shuffle(u)
        rows.append((f'{k}_perm{i:02d}', mm, -1, ''.join(u)))
# planted controls
pf = pq.ParquetFile(sys.argv[1])
tb = pf.read_row_group(0, columns=['id', 'text'])
ids, texts = tb.column('id').to_pylist(), tb.column('text').to_pylist()
planted = []
WORD = re.compile(r"[A-Za-z\x80-￿]+(?:'[A-Za-z]+)*")
for i in range(6):
    while True:
        j = random.randrange(len(ids))
        t = texts[j]
        if not t or len(t) < 200000: continue
        m = re.search(r"\*\*\* ?START OF (THE|THIS) PROJECT GUTENBERG[^\n]*\n", t, re.I)
        a = m.end() if m else 0
        pos = random.randrange(a + 50000, len(t) - 50000)
        words = [w for w in WORD.findall(t[pos:pos + 2000]) if re.match('[A-Za-z]', w)][3:]
        L = [9, 11, 11, 13, 9, 13][i]
        ini = ''.join(w[0].upper() for w in words[:L])
        planted.append(dict(name=f'PLANT{i}', book=ids[j], initials=ini))
        rows.append((f'PLANT{i}', 2, 0, ini))
        break
with open(os.path.join(H, '..', 'results', 'patterns.tsv'), 'w') as f:
    for r in rows:
        f.write('%s\t%d\t%d\t%s\n' % r)
json.dump(planted, open(os.path.join(H, '..', 'results', 'planted.json'), 'w'), indent=1)
print(len(rows), 'patterns;', 'planted:', planted)
