"""Which dictionary words (5+ letters) sit inside the simple layers, and how often
would a word that long show up by chance in the same layers of a shuffled string?

Run:  /opt/homebrew/bin/python3.11 -I work/hidden_words.py   (from the report folder)
Writes results/hidden_words.txt
"""
import os, random, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CT = open(os.path.join(ROOT, 'results', 'ciphertext.txt')).read().strip()
LET = CT.replace(' ', '')
LOW = LET.lower()
N = len(LOW)
random.seed(77)

def words(path, nmax=30000):
    ws = []
    for line in open(path, encoding='utf-8', errors='ignore'):
        p = line.split()
        if not p:
            continue
        w = unicodedata.normalize('NFD', p[0].lower())
        w = ''.join(ch for ch in w if not unicodedata.combining(ch))
        if w and all('a' <= ch <= 'z' for ch in w):
            ws.append(w)
        if len(ws) >= nmax:
            break
    return ws
EN = words(os.path.join(HERE, 'count_1w_top50k.txt'))
ES = words(os.path.join(ROOT, 'src', 'wordlists', 'es_50k.txt'))
EN_RANK = {w: i + 1 for i, w in enumerate(EN)}
ES_RANK = {w: i + 1 for i, w in enumerate(ES)}
D = set(w for w in EN + ES if len(w) >= 5)

def layers(letters):
    """letters = case-carrying string; returns the simple reading layers"""
    low = letters.lower()
    return {
        'all letters': low,
        'all letters reversed': low[::-1],
        'uppercase letters': ''.join(c for c in letters if c.isupper()).lower(),
        'lowercase letters': ''.join(c for c in letters if c.islower()),
    }

def found(s, minlen=5):
    hits = set()
    for i in range(len(s)):
        for L in range(minlen, min(14, len(s) - i) + 1):
            if s[i:i + L] in D:
                hits.add(s[i:i + L])
    return hits

out = ['Dictionary words of 5+ letters (top-30k English or Spanish) found as substrings', '']
obs_best = 0
for name, s in layers(LET).items():
    h = sorted(found(s), key=lambda w: (-len(w), w))
    for w in h:
        out.append(f'  {name:22s} {w:10s} len {len(w)}  en rank {EN_RANK.get(w, "-")}  es rank {ES_RANK.get(w, "-")}')
        obs_best = max(obs_best, len(w))
    if not h:
        out.append(f'  {name:22s} (none)')
out.append('')

# control: shuffle the 77 letters, re-apply strict alternating case (random phase),
# look for the longest word in the same four layers
TRIALS = 20000
ge = {5: 0, 6: 0, 7: 0}
for _ in range(TRIALS):
    sh = random.sample(LOW, N)
    ph = random.randrange(2)
    cased = ''.join(c.upper() if (i + ph) % 2 == 0 else c for i, c in enumerate(sh))
    best = 0
    for s in layers(cased).values():
        for w in found(s):
            best = max(best, len(w))
    for k in ge:
        if best >= k:
            ge[k] += 1
out.append(f'Control: same 77 letters shuffled, alternating case re-applied, {TRIALS} trials.')
for k, v in ge.items():
    out.append(f'  P(some layer holds a word of >= {k} letters) = {v / TRIALS:.3f}')
out.append(f'Observed longest word: {obs_best} letters')
open(os.path.join(ROOT, 'results', 'hidden_words.txt'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))

# ---------------------------------------------------------------------------
# Control 2 (structure-preserving): keep the keyboard runs and the observed
# case pattern; refill the 24 free letters and the 7 doubled pairs at random
# (a) from the observed free+double letters, (b) uniformly from a-z.
import json
stats = json.load(open(os.path.join(ROOT, 'results', 'stats.json')))
segs = stats['segments']
casepat = [c.isupper() for c in LET]
pool = [c for k, t in segs if k == 'free' for c in t.lower()] + \
       [t[0].lower() for k, t in segs if k == 'double']
ABC = 'abcdefghijklmnopqrstuvwxyz'
def refill(mode):
    p = pool[:]
    random.shuffle(p)
    it = iter(p)
    s = ''
    for k, t in segs:
        if k == 'run':
            s += t.lower()
        elif k == 'double':
            c = next(it) if mode == 'pool' else random.choice(ABC)
            s += c + c
        else:
            s += ''.join((next(it) if mode == 'pool' else random.choice(ABC)) for _ in t)
    return ''.join(c.upper() if u else c for c, u in zip(s, casepat))
out2 = ['', 'Control 2: keyboard runs and case pattern kept; free letters and doubled pairs refilled at random.']
for mode in ('pool', 'uniform'):
    ge = {5: 0, 6: 0, 7: 0}
    upper6 = 0
    for _ in range(TRIALS):
        cased = refill(mode)
        best = 0
        for nm, s in layers(cased).items():
            for w in found(s):
                best = max(best, len(w))
        for k in ge:
            if best >= k:
                ge[k] += 1
    out2.append(f'  refill from {mode}: ' + ', '.join(f'P(word >= {k}) = {v / TRIALS:.3f}' for k, v in ge.items()))
open(os.path.join(ROOT, 'results', 'hidden_words.txt'), 'a').write('\n'.join(out2) + '\n')
print('\n'.join(out2))
