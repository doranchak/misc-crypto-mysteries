"""Numbers for the report's 'why the fingerprints look as they do' and
'how close the earlier rounds got' sections.  Writes explain.json.
Run: python3 work/solution/explain.py
"""
import json, os, sys, re, random, collections, difflib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import noita
from verify_solution import initial_deck, decrypt, encrypt, interleave, ALPHA, N

M = noita.load()
P = {n: "".join(ALPHA[p] for p in decrypt(M[n])) for n in noita.NAMES}
S = {n: decrypt(M[n]) for n in noita.NAMES}
INV = {c: k for k, c in ALPHA.items()}
out = {}

# 1. where does the card just shown go?  q = f(p)
def follow(p):
    return 2 * p + 3 if p <= 39 else (2 * p - 80 if p <= 81 else 82)
# check f by brute force on the real deck
d = initial_deck()
for p in range(N):
    e = d.copy(); c = e[p]; e.insert(p, e.pop()); e = interleave(e)
    assert e.index(c) == follow(p)
forb = []
for x, px in INV.items():
    q = follow(px)
    if q in ALPHA:
        forb.append(x + ALPHA[q])
out['forbidden_bigrams'] = sorted(forb)
in_msgs = sum(P[n][i:i + 2] in forb for n in P for i in range(len(P[n]) - 1))
out['forbidden_in_messages'] = in_msgs

# English base rate from local Mead/Waite scans, normalised to the 40-symbol alphabet
txt = ""
for f in sorted(os.listdir(os.path.join(HERE, '..', 'corpus'))):
    txt += open(os.path.join(HERE, '..', 'corpus', f), encoding='utf-8', errors='ignore').read()
txt = re.sub(r"[^A-Za-z0-9.,? ]+", " ", txt)
txt = re.sub(r" +", " ", txt)
sents = [s.strip() + '.' for s in re.split(r"(?<=[.?])\s+", txt) if 60 <= len(s) <= 140 and not re.search(r"\d", s)]
rng = random.Random(7)
bi = sum(txt[i:i + 2] in forb for i in range(len(txt) - 1))
out['corpus_chars'] = len(txt)
out['forbidden_per_1036'] = round(bi / len(txt) * 1036, 2)
# simulate the real cipher on corpus sentences shaped like the messages
def gaps(seq, dmax=6):
    c = collections.Counter()
    for i in range(len(seq)):
        for dd in range(1, dmax + 1):
            if i + dd < len(seq) and seq[i] == seq[i + dd]: c[dd] += 1
    return c
T = 400; tot = collections.Counter(); totlen = 0
for t in range(T):
    msgs = []
    for k in range(9):
        s = rng.choice(sents)
        s = s[0].upper() + s[1:]
        s = "".join(ch for ch in s if ch in INV)
        msgs.append(encrypt(f"{k + 1}. " + s))
    for m in msgs:
        tot.update(gaps(m)); totlen += len(m)
real = collections.Counter(); rl = 0
for n in noita.NAMES:
    real.update(gaps(M[n])); rl += len(M[n])
exp_rand = {dd: round(sum(max(0, len(M[n]) - dd) for n in noita.NAMES) / 83, 1) for dd in range(1, 7)}
out['gap_sim'] = {dd: round(tot[dd] / totlen * rl, 1) for dd in range(1, 7)}
out['gap_eyes'] = {dd: real[dd] for dd in range(1, 7)}
out['gap_random'] = exp_rand

# 2. shared openings: deck divergence between messages with different numbers
def decks(cards):
    d = initial_deck(); seq = [d.copy()]
    for c in cards:
        p = d.index(c); d.insert(p, d.pop()); d = interleave(d); seq.append(d.copy())
    return seq
div = {}
for a, b in [('E1', 'W1'), ('E1', 'E2'), ('E4', 'E5'), ('E4', 'W4'), ('W2', 'E4')]:
    da, db = decks(M[a]), decks(M[b])
    L = min(len(M[a]), len(M[b]))
    rows = []
    for i in range(L):
        diff = sum(x != y for x, y in zip(da[i], db[i]))
        rows.append(dict(i=i, diff=diff, same_ct=M[a][i] == M[b][i], same_pt=P[a][i] == P[b][i]))
    div[a + '-' + b] = rows
out['divergence'] = div
# first steps detail for E1 vs W1
da, db = decks(M['E1']), decks(M['W1'])
out['e1w1_after_digit'] = [k for k in range(N) if da[1][k] != db[1][k]]
out['e1w1_before_interleave_digit'] = None

# 3. header: openings are the last 9 slots of the shuffled deck
d0 = initial_deck()
out['deck0'] = d0
out['headers'] = [M[n][0] for n in noita.NAMES]
assert d0[74:] == out['headers']

# 4. alignments vs truth
al = json.load(open(os.path.join(HERE, '..', 'alignments.json')))
lit = []
for w in al['literal']:
    a, b, s, i0, i1 = w['a'], w['b'], w['shift'], w['start'], w['end']
    ok = all(P[a][i] == P[b][i + s] for i in range(i0, i1 + 1))
    lit.append(dict(a=a, b=b, s=s, i0=i0, i1=i1, ok=ok, text=P[a][i0:i1 + 1]))
iso = []
for w in al['isomorph']:
    a, b, s = w['a'], w['b'], w['shift']
    pairs = [(i, j, P[a][i + 1:j + 1] == P[b][i + 1 + s:j + s + 1]) for i, j in w['pairs']]
    iso.append(dict(a=a, b=b, s=s, i0=w['start'], i1=w['end'], npairs=len(pairs),
                    ok=sum(p[2] for p in pairs),
                    ta=P[a][w['start']:w['end'] + 1], tb=P[b][w['start'] + s:w['end'] + s + 1]))
out['literal'] = lit; out['isomorph'] = iso

# 5. claim letters vs truth
claim = json.load(open(os.path.join(HERE, '..', 'claim_plaintexts.json')))
cl = {}
for v in 'AB':
    known = right = 0
    for n in noita.NAMES:
        t = claim[v + n]
        pt = P[n]
        for i, ch in enumerate(t):
            if ch in '?*' or i >= len(pt): continue
            known += 1
            # the claim removed spaces, so compare against the space-free text index-free:
            right += ch == pt[i]
    cl[v] = dict(known=known, same_index=right)
out['claim'] = cl
# chance baseline: slide the claim against the truth by 1..39 places
base = {}
for v in 'AB':
    rates = []
    for off in range(1, 40):
        k = r = 0
        for n in noita.NAMES:
            t = claim[v + n]; pt = P[n]
            for i, ch in enumerate(t):
                if ch in '?*' or i + off >= len(pt): continue
                k += 1; r += ch == pt[i + off]
        rates.append(r / k)
    base[v] = round(sum(rates) / len(rates), 4)
out['claim_base'] = base
with open(os.path.join(HERE, 'plaintexts.txt'), 'w') as f:
    order = ['E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5']
    for n in order:
        f.write(f"{n}\t{P[n]}\n")
out['plaintexts'] = P
out['slots'] = S
json.dump(out, open(os.path.join(HERE, 'explain.json'), 'w'), indent=0)
print('forbidden bigrams', out['forbidden_bigrams'])
print('forbidden in messages', in_msgs, 'per 1036 corpus chars', out['forbidden_per_1036'])
print('gaps eyes', out['gap_eyes']); print('gaps sim ', out['gap_sim']); print('gaps rand', out['gap_random'])
print('E1/W1 deck slots differing after digit', out['e1w1_after_digit'])
for k, rows in div.items():
    print(k, 'first ct diff at', next((r['i'] for r in rows[1:] if not r['same_ct']), None),
          'diff slots by step', [r['diff'] for r in rows[:30]])
print('literal true', sum(x['ok'] for x in lit), len(lit))
print('isomorph pairs true', sum(x['ok'] for x in iso), sum(x['npairs'] for x in iso))
print('claim', cl)
