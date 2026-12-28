"""Key searches on the letter pages, scored with English quadgrams (log10 per letter).
Usage: python3.11 -I work/key_search.py <quad.json> <english_sample.txt> -> results/key_search.json
For every page: Caesar (26 shifts), Vigenere/Gronsfeld periods 1-12 (column hill-climb),
simple substitution (swap hill-climb, restarts), reversal, every-k-th letter (nulls), and reading
orders of the grid pages. The same solvers are run on English samples of equal length (control:
shows what a success looks like) and on shuffled copies of the page (control: what noise scores).
Only scores/keys are printed; candidate texts go to results/key_search.json.
"""
import sys, json, math, random, re
random.seed(7)
Q = json.load(open(sys.argv[1])); q = Q['q']; fl = Q['floor']
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def sc(t):
    return sum(q.get(t[i:i+4], fl) for i in range(len(t)-3))/max(1, len(t)-3)
def shift(t, k): return ''.join(A[(A.index(c)+k) % 26] for c in t)
def vig_dec(t, key): return ''.join(A[(A.index(c)-key[i % len(key)]) % 26] for i, c in enumerate(t))
EF = [8.17,1.49,2.78,4.25,12.70,2.23,2.02,6.09,6.97,0.15,0.77,4.03,2.41,6.75,7.51,1.93,0.10,5.99,6.33,9.06,2.76,0.98,2.36,0.15,1.97,0.07]
def chi_best(col):
    best = None
    for k in range(26):
        d = [A[(A.index(c)-k) % 26] for c in col]
        x = sum((d.count(A[i]) - len(d)*EF[i]/100)**2/(len(d)*EF[i]/100+1e-9) for i in range(26))
        if best is None or x < best[0]: best = (x, k)
    return best[1]
def vig_solve(t, p):
    key = [chi_best(t[i::p]) for i in range(p)]
    cur = sc(vig_dec(t, key)); improved = True
    while improved:
        improved = False
        for i in range(p):
            for k in range(26):
                if k == key[i]: continue
                kk = key[:]; kk[i] = k; s = sc(vig_dec(t, kk))
                if s > cur + 1e-9: cur, key, improved = s, kk, True
    return cur, key
def mono_solve(t, restarts=8, iters=2500):
    best = (-99, None)
    for r in range(restarts):
        key = list(A); random.shuffle(key)
        dec = lambda k: t.translate(str.maketrans(''.join(k), A))
        cur = sc(dec(key))
        for it in range(iters):
            i, j = random.sample(range(26), 2)
            key[i], key[j] = key[j], key[i]
            s = sc(dec(key))
            if s >= cur: cur = s
            else: key[i], key[j] = key[j], key[i]
        if cur > best[0]: best = (cur, ''.join(key))
    return best
def battery(t, do_mono=True):
    r = {}
    r['plain'] = round(sc(t), 3)
    r['reversed'] = round(sc(t[::-1]), 3)
    r['caesar'] = max((round(sc(shift(t, -k)), 3), k) for k in range(26))
    r['vig'] = {}
    for p in range(1, 13):
        s, key = vig_solve(t, p); r['vig'][p] = (round(s, 3), key)
    r['every_k'] = max((round(sc(t[o::k]), 3), k, o) for k in range(2, 5) for o in range(k))
    if do_mono:
        s, key = mono_solve(t); r['mono'] = (round(s, 3), key)
    return r
S = json.load(open('results/segments.json'))
eng = re.sub(r'[^A-Z]', '', open(sys.argv[2], encoding='utf-8').read().upper())[5000:-20000]
out = {}
for p in sorted(S):
    t = S[p]['letters']
    if len(t) < 80: continue
    r = battery(t)
    i = random.randrange(len(eng)-len(t)); e = eng[i:i+len(t)]
    # controls: English through a random Vigenere key of period 5, and through a random mono key
    k5 = [random.randrange(26) for _ in range(5)]
    ev = ''.join(A[(A.index(c)+k5[j % 5]) % 26] for j, c in enumerate(e))
    mk = ''.join(random.sample(A, 26)); em = e.translate(str.maketrans(A, mk))
    ctrl_v = vig_solve(ev, 5)[0]; ctrl_m = mono_solve(em)[0]
    sh = list(t); random.shuffle(sh); shs = battery(''.join(sh), do_mono=False)
    bestvig = max(r['vig'].items(), key=lambda kv: kv[1][0])
    out[p] = {'n': len(t), 'page': r, 'control_english_plain': round(sc(e), 3),
              'control_english_vig5_solved': round(ctrl_v, 3), 'control_english_mono_solved': round(ctrl_m, 3),
              'shuffled_best_vig': max(v[0] for v in shs['vig'].values())}
    print(f"{p} n={len(t):3d} plain {r['plain']:.2f} rev {r['reversed']:.2f} caesar {r['caesar'][0]:.2f}(k{r['caesar'][1]}) "
          f"vig best {bestvig[1][0]:.2f}(p{bestvig[0]}) mono {r['mono'][0]:.2f} every-k {r['every_k'][0]:.2f} | "
          f"controls: Eng {sc(e):.2f} Eng-vig5 solved {ctrl_v:.2f} Eng-mono solved {ctrl_m:.2f} shuffled-vig {out[p]['shuffled_best_vig']:.2f}", flush=True)
json.dump(out, open('results/key_search.json', 'w'), indent=1)
