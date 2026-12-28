"""Abugida test: mark columns -> vowel or vowel cluster (or empty), glyphs -> consonant or consonant digraph.
Usage: run_abugida.py count_1w.txt out.json iters MODES   (MODES from streams_orig: A, An)"""
import sys, os, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wsolve, wsolve_multi, streams_orig as so
from multiprocessing import Pool
VOW = ['a', 'e', 'i', 'o', 'u', 'y', 'ea', 'ee', 'oo', 'ou', 'ai', 'ie', 'io', 'oa', 'ue', 'ay', 'ey', 'oi', 'au', 'ei', 'ui', 'ia', 'eo']
CON = list('bcdfghjklmnpqrstvwxyz') + ['th', 'sh', 'ch', 'wh', 'ng', 'ck', 'ph', 'st', 'nd', 'ss', 'll', 'tt']
lm = None
def init(p):
    global lm; lm = wsolve.LM(p)
def job(a):
    words, opts, s, it = a; return wsolve_multi.solve(words, lm, opts, iters=it, seed=s)
def main():
    lmp, outp, iters = sys.argv[1], sys.argv[2], int(sys.argv[3]); L = so.load(); res = {}
    with Pool(4, initializer=init, initargs=(lmp,)) as P:
        for m in sys.argv[4].split(','):
            words = so.words(L, m); syms = {s for w in words for s in w}
            opts = {s: (VOW if s.startswith('[') else CON) for s in syms}
            r = P.map(job, [(words, opts, s, iters) for s in range(8)]); b = max(r, key=lambda t: t[0])
            rnd = random.Random(5); flat = [s for w in words for s in w]; nulls = []
            for k in range(2):
                rnd.shuffle(flat); nw = []; i = 0
                for w in words: nw.append(flat[i:i + len(w)]); i += len(w)
                rn = P.map(job, [(nw, opts, s, iters) for s in range(4)]); nulls.append(max(t[0] for t in rn))
            dec = ' '.join(''.join(b[1][s] for s in w) for w in words)
            res[m] = {'best': b[0], 'nulls': nulls, 'key': b[1], 'decode': dec}
            print(f"{m}: best {b[0]:.1f} nulls {[round(x, 1) for x in nulls]} letters {len(dec.replace(' ', ''))}", flush=True)
    json.dump(res, open(outp, 'w'), indent=1)
if __name__ == '__main__':
    main()
