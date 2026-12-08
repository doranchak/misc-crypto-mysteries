#!/usr/bin/env python3
"""Columnar-transposition hill-climb on the English-like block of leaf 7b (rows 16-21, 23).
Both directions: (a) ciphertext = plaintext written in rows of width w, read off by permuted columns;
(b) inverse. Scores with an English quadgram model (Geneva Bible 1599, u/v/w->v, j->i).
Control: the same solver on a 342-letter English passage enciphered with a random width-9 key.
Prints scores only."""
import json, math, random, re, sys, collections
corpus, geneva = sys.argv[1], sys.argv[2]
d = json.load(open(corpus))
x = [l for l in d['leaves'] if l['id'] == 'l7b'][0]
B = ''.join(x['rows'][i - 1] for i in (16, 17, 18, 19, 20, 21, 23))
g = re.sub(r'[^a-z]', '', open(geneva, errors='ignore').read().lower()).replace('u', 'v').replace('j', 'i').replace('w', 'vv')
q = collections.Counter(g[i:i + 4] for i in range(len(g) - 3)); tq = sum(q.values())
LQ = {k: math.log10(v / tq) for k, v in q.items()}; FL = math.log10(0.01 / tq)
def sc(s): return sum(LQ.get(s[i:i + 4], FL) for i in range(len(s) - 3)) / (len(s) - 3)

def decrypt_a(c, key):  # c was read column-by-column in key order from a row-written grid
    w = len(key); n = len(c); h = -(-n // w); short = w * h - n
    lens = [h - (1 if col >= w - short else 0) for col in range(w)]
    cols = {}; p = 0
    for k in key:  # key = order in which columns were read
        cols[k] = c[p:p + lens[k]]; p += lens[k]
    return ''.join(cols[col][r] for r in range(h) for col in range(w) if r < len(cols[col]))

def encrypt_a(pt, key):
    w = len(key)
    return ''.join(pt[col::w] for col in key)

def decrypt_b(c, key):  # inverse: plaintext read by columns, ciphertext written by rows
    return encrypt_a(c, key)

def climb(c, w, dec, iters=3000, restarts=8, rng=random.Random(1)):
    best = (-99, None)
    for _ in range(restarts):
        key = list(range(w)); rng.shuffle(key); s = sc(dec(c, key))
        for _ in range(iters):
            k2 = key[:]
            if rng.random() < .5:
                i, j = rng.sample(range(w), 2); k2[i], k2[j] = k2[j], k2[i]
            else:
                i = rng.randrange(w); v = k2.pop(i); k2.insert(rng.randrange(w), v)
            s2 = sc(dec(c, k2))
            if s2 >= s: key, s = k2, s2
        if s > best[0]: best = (s, key)
    return best

RESULTS = {}
def run(c, label):
    res = []
    for w in range(2, 15):
        for name, dec in (('a', decrypt_a), ('b', decrypt_b)):
            s, key = climb(c, w, dec)
            res.append((s, w, name))
    res.sort(reverse=True)
    print(label, 'best', [('%.3f' % s, w, n) for s, w, n in res[:4]])
    RESULTS[label] = [[round(s, 3), w, n] for s, w, n in res[:4]]
    return res[0][0]

eng = g[200000:200000 + len(B)]
print('english plaintext score %.3f, block raw %.3f' % (sc(eng), sc(B)))
ctl = encrypt_a(eng, random.Random(5).sample(range(9), 9))
run(ctl, 'control (English, width 9)')
run(B, 'leaf 7b block')

# ---- descriptive tests saved for the report
import statistics
V = set('aeiouy')
ug = collections.Counter(g); n = len(g)
bg = collections.Counter(g[i:i + 2] for i in range(len(g) - 1))
def pmi(s):
    return sum(math.log2((bg[s[i:i + 2]] + 0.5) / n) - math.log2(ug[s[i]] / n) - math.log2(ug[s[i + 1]] / n) for i in range(len(s) - 1)) / (len(s) - 1)
rows = [x['rows'][i - 1] for i in (16, 17, 18, 19, 20, 21, 23)]
rng = random.Random(2)
obs = statistics.mean(pmi(r) for r in rows)
sh = []
for t in range(500):
    l = list(B); rng.shuffle(l); s = ''.join(l)
    sh.append(statistics.mean(pmi(s[i * 49:(i + 1) * 49]) for i in range(7)))
words = collections.Counter(re.findall(r'[a-z]+', open(geneva, errors='ignore').read().lower()))
W = {w.replace('u', 'v').replace('j', 'i').replace('w', 'vv') for w, c in words.items() if len(w) >= 4 and c >= 3}
def wc(s):
    return len({s[i:i + L] for i in range(len(s)) for L in range(4, 10) if s[i:i + L] in W})
wsh = []
for t in range(300):
    l = list(B); rng.shuffle(l); wsh.append(wc(''.join(l)))
c = collections.Counter(B)
loag = ''.join(l['text'] for l in d['leaves'])
cl = collections.Counter(loag)
cg = collections.Counter(g)
out = {'rows': [16, 17, 18, 19, 20, 21, 23], 'letters': len(B),
       'freq_block': {k: round(100 * v / len(B), 1) for k, v in c.most_common()},
       'freq_english': {k: round(100 * v / len(g), 1) for k, v in cg.most_common(20)},
       'freq_loagaeth': {k: round(100 * v / len(loag), 1) for k, v in cl.most_common(20)},
       'pmi_block': round(obs, 3), 'pmi_shuffled_mean': round(statistics.mean(sh), 3), 'pmi_shuffled_sd': round(statistics.pstdev(sh), 3),
       'pmi_english_sample': round(pmi(g[10000:10342]), 3),
       'english_words_found': wc(B), 'english_words_shuffled_mean': round(statistics.mean(wsh), 2), 'english_words_shuffled_95': sorted(wsh)[285],
       'quadgram_english_plain': round(sc(g[200000:200000 + len(B)]), 3), 'quadgram_block_raw': round(sc(B), 3),
       'columnar': RESULTS}
json.dump(out, open(sys.argv[3], 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k not in ('freq_block', 'freq_english', 'freq_loagaeth')}))
