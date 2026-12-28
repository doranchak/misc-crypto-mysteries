"""Word gaps treated as unreliable: decode the whole stream as one string and score it by the best segmentation
into dictionary words (Viterbi over count_1w unigram probabilities; unknown stretches pay a per-letter penalty).
Tests 'marks are nulls' (Bn: glyphs only, dash words removed) and other streams.  Control: English text without
spaces of the same length, enciphered with the same number of symbol kinds.
Usage: run_segment.py count_1w.txt out.json iters MODES"""
import sys, os, json, math, random, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import streams_orig as so
from multiprocessing import Pool
A = 'abcdefghijklmnopqrstuvwxyz'
LP = None; MAXL = 14; OOV = -12.0
def init(p):
    global LP
    cnt = {}
    for i, ln in enumerate(open(p)):
        w, c = ln.split('\t')
        if w.isalpha() and w.isascii() and (len(w) > 1 or w in 'ai'): cnt[w] = int(c)
        if len(cnt) >= 60000: break
    tot = sum(cnt.values()); LP = {w: math.log(c / tot) for w, c in cnt.items()}
def seg(s):
    n = len(s); best = [0.0] + [-1e18] * n
    for i in range(1, n + 1):
        b = best[i - 1] + OOV
        for L in range(1, min(MAXL, i) + 1):
            v = LP.get(s[i - L:i])
            if v is not None and best[i - L] + v > b: b = best[i - L] + v
        best[i] = b
    return best[n]
def solve2(a):
    flat, seed, iters = a; rnd = random.Random(seed)
    syms = sorted(set(flat)); si = {s: i for i, s in enumerate(syms)}; X = [si[s] for s in flat]
    freq = 'etaoinshrdlcumwfgypbvkjxqz'; key = [A.index(freq[i % 26]) for i in range(len(syms))]; rnd.shuffle(key)
    dec = lambda k: ''.join(A[k[x]] for x in X)
    cur = seg(dec(key)); best = (cur, list(key)); t0, t1 = 3.0, 0.05
    for it in range(iters):
        T = t0 * (t1 / t0) ** (it / iters); k2 = list(key); a = rnd.randrange(len(syms))
        if rnd.random() < 0.5: k2[a] = rnd.randrange(26)
        else:
            b = rnd.randrange(len(syms)); k2[a], k2[b] = k2[b], k2[a]
        new = seg(dec(k2))
        if new >= cur or rnd.random() < math.exp((new - cur) / T): key, cur = k2, new
        if cur > best[0]: best = (cur, list(key))
    return best[0], {syms[i]: A[best[1][i]] for i in range(len(syms))}
TEXT = ("hello everyone i made this code myself and i want to see if anyone here can crack it so good luck to you all "
        "and let me know what you think of it when you are done i have always loved puzzles and secret writing so last week "
        "i decided to build my own alphabet from simple lines and dots on a small grid").replace(' ', '')
def main():
    lmp, outp, iters = sys.argv[1], sys.argv[2], int(sys.argv[3]); L = so.load(); res = {}
    with Pool(4, initializer=init, initargs=(lmp,)) as P:
        for m in sys.argv[4].split(','):
            mm = 'Bd' if m == 'Bn' else m
            W = so.words(L, mm)
            if m == 'Bn': W = [w for w in W if not any('_' in t or t in ('LB', 'TRCB', 'DU', 'TDU', 'U', 'RB', 'C') for t in w)]
            flat = [s for w in W for s in w]
            r = P.map(solve2, [(flat, s, iters) for s in range(4)]); b = max(r, key=lambda t: t[0])
            rnd = random.Random(2); txt = TEXT[:len(flat)]; nsym = len(set(flat)); lc = collections.Counter(txt)
            order = [c for c, _ in lc.most_common()]; hm = {c: [c + '0'] for c in order}
            for j in range(max(0, nsym - len(order))): hm[order[j % len(order)]].append(order[j % len(order)] + str(j + 1))
            ctl = [rnd.choice(hm[c]) for c in txt]
            rc = P.map(solve2, [(ctl, s, iters) for s in range(4)]); bc = max(rc, key=lambda t: t[0])
            cdec = ''.join(bc[1][s] for s in ctl); acc = sum(x == y for x, y in zip(cdec, txt)) / len(txt)
            truth = seg(txt) if LP else None
            res[m] = {'n': len(flat), 'types': nsym, 'best': b[0], 'control': bc[0], 'control_acc': acc, 'key': b[1],
                      'decode': ''.join(b[1][s] for s in flat)}
            print(f"{m}: n {len(flat)} types {nsym} best {b[0]:.1f} ({b[0]/len(flat):.2f}/sym) control {bc[0]:.1f} ({bc[0]/len(flat):.2f}/sym, acc {acc:.2f})", flush=True)
    json.dump(res, open(outp, 'w'), indent=1)
if __name__ == '__main__':
    main()
