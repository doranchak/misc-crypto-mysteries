"""Lymm-style deck (common base shuffle B + m letter-specific swaps; top card shown).
Observed re-agreement after a same-length substitution:
  E4 vs E5: differ at 21-24, then same value at 11 of the 18 positions 25-42
  E1 vs W1: differ at 25-28, same at 29-32 (4/4), differ 33-36, same 37-49 (13/13)
Simulate: English text, copy with a k-letter substitution, count identical outputs in
the following window, as a function of m. Also: after a 1-letter insertion, how often do
outputs agree at the shifted alignment (the eyes' isomorph windows show ~0)?"""
import sys, os, re, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__)); N = 83
t = open(os.path.join(HERE, 'corpus', 'thricegreatesthe02hermuoft.txt'), encoding='utf-8', errors='ignore').read().lower()
T = [ord(c) - 97 for c in re.sub(r'[^a-z]', '', t)]

def make_key(rng, m):
    base = list(range(N)); rng.shuffle(base)
    sh = []
    for _ in range(26):
        while True:
            p = base[:]
            for _ in range(m):
                i, j = rng.randrange(N), rng.randrange(N); p[i], p[j] = p[j], p[i]
            if p[0] != 0: break
        sh.append(p)
    return list(range(N)), sh

def run(deck0, sh, text):
    d = deck0[:]; out = []
    for x in text:
        d = [d[sh[x][i]] for i in range(N)]; out.append(d[0])
    return out

def trial(rng, m, sub_len, window):
    deck0, sh = make_key(rng, m)
    s = rng.randrange(len(T) - 200); a = T[s:s + 60]
    b = a[:]
    for k in range(20, 20 + sub_len):
        b[k] = rng.choice([y for y in range(26) if y != a[k]])
    ca, cb = run(deck0, sh, a), run(deck0, sh, b)
    agree_sub = sum(ca[k] == cb[k] for k in range(20 + sub_len, 20 + sub_len + window))
    # insertion of one letter at 20: compare shifted
    c = a[:20] + [rng.randrange(26)] + a[20:59]
    cc = run(deck0, sh, c)
    agree_ins = sum(ca[k] == cc[k + 1] for k in range(21, 21 + window))
    return agree_sub, agree_ins

if __name__ == '__main__':
    rng = random.Random(2); res = {}
    print('m swaps | mean agreement of 18 after 4-letter substitution | P(>=11) | after 1-letter insertion (shifted)')
    for m in (1, 2, 3, 4, 6, 8, 12, 20, 40, 400):
        subs, ins = [], []
        for _ in range(300):
            a, b = trial(rng, m, 4, 18); subs.append(a); ins.append(b)
        res[m] = dict(sub_mean=sum(subs) / len(subs), p_ge11=sum(x >= 11 for x in subs) / len(subs), ins_mean=sum(ins) / len(ins))
        print('%7d | %5.1f | %.2f | %5.1f' % (m, res[m]['sub_mean'], res[m]['p_ge11'], res[m]['ins_mean']))
    json.dump(res, open(os.path.join(HERE, 'deck_resync.json'), 'w'), indent=1)
