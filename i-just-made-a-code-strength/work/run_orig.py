"""Word-aware homophonic solver on the original-image streams, with shuffled nulls and length-matched
English controls.  Usage: run_orig.py count_1w.txt out.json iters MODE[,MODE...]  (4 workers)"""
import sys, os, json, random, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wsolve, streams_orig as so
from multiprocessing import Pool
LMP = None; lm = None
def init(p):
    global lm; lm = wsolve.LM(p)
def job(a):
    words, seed, iters, allowed = a
    return wsolve.solve(words, lm, iters=iters, seed=seed, allowed=allowed)
def shuffled(words, seed):
    rnd = random.Random(seed); flat = [s for w in words for s in w]; rnd.shuffle(flat); out = []; i = 0
    for w in words: out.append(flat[i:i + len(w)]); i += len(w)
    return out
def length_matched(words, seed, lmp):
    rnd = random.Random(seed); bylen = collections.defaultdict(list)
    for i, ln in enumerate(open(lmp)):
        if i > 30000: break
        w, c = ln.split('\t')
        if w.isalpha() and (len(w) > 1 or w in 'ai'): bylen[len(w)].append((w, int(c)))
    out = [rnd.choices([x for x, _ in bylen[len(w)]], weights=[c for _, c in bylen[len(w)]])[0] for w in words]
    nsym = len({s for w in words for s in w}); letters = collections.Counter(''.join(out))
    syms = {c: [f'S{c}0'] for c in letters}; order = [c for c, _ in letters.most_common()]
    for j in range(max(0, nsym - len(letters))): syms[order[j % len(order)]].append(f'S{order[j % len(order)]}{j + 1}')
    return [[rnd.choice(syms[c]) for c in w] for w in out], ' '.join(out)
def main():
    lmp, outp, iters = sys.argv[1], sys.argv[2], int(sys.argv[3])
    L = so.load(); res = {}
    with Pool(4, initializer=init, initargs=(lmp,)) as P:
        for mode in sys.argv[4].split(','):
            allowed = None; m = mode
            if mode.endswith('v'):   # abugida test: mark columns -> vowels, glyphs -> consonants
                m = mode[:-1]
            words = so.words(L, m)
            if mode.endswith('v'):
                allowed = {s: ('aeiouy' if s.startswith('[') or (s[0] in 'tmb' and len(s) == 2 and s[1] in 'o*|') else 'bcdfghjklmnpqrstvwxyz')
                           for w in words for s in w}
            r = P.map(job, [(words, s, iters, allowed) for s in range(8)]); b = max(r, key=lambda t: t[0])
            nulls = []
            for ns in range(3):
                nw = shuffled(words, 100 + ns)
                rn = P.map(job, [(nw, s, iters, None) for s in range(4)]); nulls.append(max(t[0] for t in rn))
            ctl = []
            for cs in range(3):
                pw, truth = length_matched(words, 500 + cs, lmp)
                rp = P.map(job, [(pw, s, iters, None) for s in range(4)]); bp = max(rp, key=lambda t: t[0])
                dec = wsolve.decode(pw, bp[1]); acc = sum(x == y for x, y in zip(dec, truth)) / len(truth)
                ctl.append({'score': bp[0], 'acc': round(acc, 3)})
            n = sum(map(len, words))
            res[mode] = {'best': b[0], 'n': n, 'types': len({s for w in words for s in w}), 'nulls': nulls,
                         'controls': ctl, 'key': b[1], 'decode': wsolve.decode(words, b[1])}
            print(f"{mode}: n={n} types={res[mode]['types']} best {b[0]:.1f} ({b[0]/n:.2f}/sym) nulls {[round(x,1) for x in nulls]} "
                  f"controls {[(round(c['score'],1), c['acc']) for c in ctl]}", flush=True)
    json.dump(res, open(outp, 'w'), indent=1)
if __name__ == '__main__':
    main()
