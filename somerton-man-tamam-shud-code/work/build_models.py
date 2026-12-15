"""Build letter models (unigram counts and initial-letter n-grams) and held-out control samples.

Usage (venv python with pyarrow):
  python build_models.py <corp-dir>
    <corp-dir>/pg/*.parquet       English Gutenberg shards (manu/project_gutenberg)
    <corp-dir>/lang/*.parquet     one shard per other language
    <corp-dir>/misc/gutenberg-poetry-v001.ndjson.gz, pg10.txt (KJV)
Writes ../results/models.json and ../results/controls.json
"""
import sys, os, re, json, gzip, random, glob
from collections import Counter
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import A, WORD, initials

H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', 'results')
corp = sys.argv[1]
random.seed(1948)
START = re.compile(r"\*\*\* ?START OF (THE|THIS) PROJECT GUTENBERG[^\n]*\n", re.I)
END = re.compile(r"\*\*\* ?END OF (THE|THIS) PROJECT GUTENBERG", re.I)
SENT = re.compile(r"[.!?;:]+|\n\s*\n")

def body(t):
    m = START.search(t); t = t[m.end():] if m else t
    m = END.search(t); t = t[:m.start()] if m else t
    return t

def books(files, n, seed):
    rnd = random.Random(seed); out = []
    for fn in files:
        pf = pq.ParquetFile(fn)
        tb = pf.read_row_group(0, columns=['id', 'text'])
        rows = list(zip(tb.column('id').to_pylist(), tb.column('text').to_pylist()))
        rnd.shuffle(rows)
        out += [(i, body(t)) for i, t in rows[:n] if t and len(t) > 20000]
    return out

def ngram_add(cnt, s, nmax=4):
    for n in range(1, nmax + 1):
        for i in range(len(s) - n + 1):
            cnt[n][s[i:i + n]] += 1

models, controls = {}, {}

# ---------- 1. English prose sample (train) + held-out controls -------------------------
pg = sorted(glob.glob(os.path.join(corp, 'pg', '*.parquet')))
train = books(pg[10:14], 80, 1)          # ~320 books
held = books(pg[20:23], 60, 2)           # ~180 other books
ng = {n: Counter() for n in range(1, 5)}
ini_c, let_c = Counter(), Counter()
for _, t in train:
    for seg in SENT.split(t):
        s = initials(seg)
        if s:
            ngram_add(ng, s); ini_c.update(s)
    let_c.update(ch for ch in t.upper() if ch in A)
models['prose_init'] = [ini_c[c] for c in A]
models['prose_text'] = [let_c[c] for c in A]
models['prose_ngrams'] = {n: dict(ng[n].most_common()) for n in range(2, 5)}
print('prose train books', len(train), 'initials', sum(ini_c.values()))

_inicache = {}
def windows_initials(bk, L, k, rnd):
    out = []
    for _ in range(k):
        bid, t = rnd.choice(bk)
        if bid not in _inicache: _inicache[bid] = initials(t)
        s = _inicache[bid]
        if len(s) < L + 10: continue
        i = rnd.randrange(len(s) - L)
        out.append(s[i:i + L])
    return out

_segcache = {}
def sentence_start_lines(bk, lens, k, rnd):
    """k samples of len(lens) consecutive word windows, each starting at a sentence start."""
    out = []
    while len(out) < k:
        bid, t = rnd.choice(bk)
        if bid not in _segcache:
            segs = [initials(x) for x in SENT.split(t[:400000])]
            _segcache[bid] = [s for s in segs if len(s) >= max(lens)]
        segs = _segcache[bid]
        if len(segs) < 10: continue
        j = rnd.randrange(len(segs) - len(lens))
        out.append([segs[j + i][:L] for i, L in enumerate(lens)])
    return out

rnd = random.Random(7)
controls['prose_init44'] = windows_initials(held, 44, 3000, rnd)
controls['prose_lines'] = sentence_start_lines(held, [9, 11, 11, 13], 2000, rnd)
txt44 = []
for _ in range(3000):
    bid, t = rnd.choice(held)
    s = ''.join(ch for ch in t[:300000].upper() if ch in A)
    i = rnd.randrange(len(s) - 44); txt44.append(s[i:i + 44])
controls['prose_text44'] = txt44

# ---------- 2. Poetry (Gutenberg poetry corpus, Parrish) -------------------------------
pl = {}
with gzip.open(os.path.join(corp, 'misc', 'gutenberg-poetry-v001.ndjson.gz'), 'rt') as f:
    for line in f:
        d = json.loads(line); pl.setdefault(d['gid'], []).append(d['s'])
gids = sorted(pl); rnd.shuffle(gids)
ptrain, phold = gids[:len(gids) // 2], gids[len(gids) // 2:]
pi, pli = Counter(), Counter(); png = {n: Counter() for n in range(1, 5)}
for g in ptrain:
    for ln in pl[g]:
        s = initials(ln)
        if s:
            pi.update(s); pli[s[0]] += 1; ngram_add(png, s)
models['poetry_init'] = [pi[c] for c in A]
models['poetry_lineinit'] = [pli[c] for c in A]
models['poetry_ngrams'] = {n: dict(png[n].most_common()) for n in range(2, 5)}
print('poetry train books', len(ptrain), 'initials', sum(pi.values()))
pc44, plines, plines_aligned = [], [], []
while len(pc44) < 3000:
    g = rnd.choice(phold); L = pl[g]
    if len(L) < 40: continue
    i = rnd.randrange(len(L) - 30)
    s = ''.join(initials(x) for x in L[i:i + 30])
    if len(s) >= 44: pc44.append(s[:44])
while len(plines) < 2000:   # 4 windows of 9/11/11/13 initials starting at verse-line starts
    g = rnd.choice(phold); L = pl[g]
    if len(L) < 60: continue
    i = rnd.randrange(len(L) - 50)
    out, j = [], i
    for n in [9, 11, 11, 13]:
        s = ''.join(initials(x) for x in L[j:j + 4])
        out.append(s[:n]); j += 3
    if all(len(x) == n for x, n in zip(out, [9, 11, 11, 13])): plines.append(out)
controls['poetry_init44'] = pc44
controls['poetry_lines'] = plines

# ---------- 3. Rubaiyat editions, KJV, horses ------------------------------------------
for e in range(1, 6):
    t = open(os.path.join(R, f'rubaiyat_ed{e}.txt')).read()
    s = initials(t); c = Counter(s)
    models[f'rubaiyat{e}_init'] = [c[x] for x in A]
    models[f'rubaiyat{e}_lineinit'] = [Counter(initials(l)[:1] for l in t.splitlines() if l.strip())[x] for x in A]
kjv = open(os.path.join(corp, 'misc', 'pg10.txt'), encoding='utf-8', errors='replace').read()
kjv = body(kjv); kjv = re.sub(r'\d+:\d+', ' ', kjv)
c = Counter(initials(kjv)); models['kjv_init'] = [c[x] for x in A]
hn = json.load(open(os.path.join(R, 'horse_names.json')))
c1 = Counter(n[0].upper() for n in hn if n[0].upper() in A)
c2 = Counter(initials(' '.join(hn)))
models['horse_first'] = [c1[x] for x in A]
models['horse_allwords'] = [c2[x] for x in A]
names = list(hn)
controls['horse_list44'] = [''.join(n[0].upper() for n in rnd.sample(names, 44)) for _ in range(3000)]

# ---------- 4. Other languages ---------------------------------------------------------
for fn in sorted(glob.glob(os.path.join(corp, 'lang', '*.parquet'))):
    lang = os.path.basename(fn)[:-8]
    bk = books([fn], 150, 3)
    c = Counter()
    for _, t in bk:
        c.update(initials(t[:500000]))
    models[f'{lang}_init'] = [c[x] for x in A]
    print('lang', lang, len(bk), sum(c.values()))

json.dump(models, open(os.path.join(R, 'models.json'), 'w'))
json.dump(controls, open(os.path.join(R, 'controls.json'), 'w'))
print('models', list(models))
