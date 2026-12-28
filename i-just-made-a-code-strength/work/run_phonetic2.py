"""Naive-phonetic tests.  E mode: each mark -> one of A E I O U, glyph -> consonant.  A mode: column -> vowel
or two-vowel string.  Control: real sentence phonemised the same way, enciphered with the same structure.
Usage: run_phonetic2.py phons_1w.tsv cmudict out.json iters MODES"""
import sys, os, json, random, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wsolve, wsolve_multi, streams_orig as so, phonetic_simple as ps
from multiprocessing import Pool
CONS = list('bcdqfghjklmnxprsetovwyzu'); V1 = list('AEIOU')
V2 = V1 + ['AI', 'AU', 'OI', 'EI', 'OU', 'IA', 'IE', 'IO', 'UA', 'UE', 'EA', 'Er', 'Ar', 'Or', 'Ir', 'Ur']
lm = None
def init(p):
    global lm; lm = wsolve.LM(p, keep1=True)
def job(a):
    words, opts, s, it = a; return wsolve_multi.solve(words, lm, opts, iters=it, seed=s)
SENT = ("hello everyone i made this code myself and i want to see if anyone here can crack it so good luck to you all "
        "and let me know what you think of it when you are done i have always loved puzzles and secret writing so last week "
        "i decided to build my own alphabet from simple lines and dots").split()
def isv(s): return s.startswith('[') or (len(s) == 2 and s[0] in 'tmb' and s[1] in 'o*|')
def main():
    tsv, cmup, outp, iters = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
    cmu = ps.load(cmup); L = so.load(); res = {}
    with Pool(4, initializer=init, initargs=(tsv,)) as P:
        for m in sys.argv[5].split(','):
            words = so.words(L, m); syms = {s for w in words for s in w}
            vopts = V1 if m.startswith('E') else V2
            opts = {s: (vopts if isv(s) else CONS) for s in syms}
            r = P.map(job, [(words, opts, s, iters) for s in range(8)]); b = max(r, key=lambda t: t[0])
            n = sum(map(len, words))
            # control: phonemised sentence with about the same number of symbols
            ph = []; tot = 0
            for w in SENT:
                if tot >= n: break
                ph.append(cmu[w]); tot += len(cmu[w])
            rnd = random.Random(4); nG = len([s for s in syms if not isv(s)]); nV = len([s for s in syms if isv(s)])
            letters = collections.Counter(c for w in ph for c in w)
            cons = [c for c, _ in letters.most_common() if c.islower()]; vows = [c for c, _ in letters.most_common() if c.isupper()]
            hm = {c: [f'G{c}0'] for c in cons}; hm.update({c: [f'v{c}0'] for c in vows})
            for j in range(max(0, nG - len(cons))): hm[cons[j % len(cons)]].append(f'G{cons[j % len(cons)]}{j+1}')
            for j in range(max(0, nV - len(vows))): hm[vows[j % len(vows)]].append(f'v{vows[j % len(vows)]}{j+1}')
            cw = [[rnd.choice(hm[c]) for c in w] for w in ph]
            copts = {s: (V1 if s.startswith('v') else CONS) for w in cw for s in w}
            rc = P.map(job, [(cw, copts, s, iters) for s in range(4)]); bc = max(rc, key=lambda t: t[0])
            cdec = ' '.join(''.join(bc[1][s] for s in w) for w in cw); truth = ' '.join(ph)
            acc = sum(x == y for x, y in zip(cdec, truth)) / len(truth)
            dec = ' '.join(''.join(b[1][s] for s in w) for w in words)
            res[m] = {'best': b[0], 'n': n, 'control': bc[0], 'control_n': len(truth.replace(' ', '')), 'control_acc': acc,
                      'key': b[1], 'decode': dec}
            print(f"{m}: n {n} best {b[0]:.1f} ({b[0]/n:.2f}/sym)  control {bc[0]:.1f} on {len(truth.replace(' ', ''))} ({bc[0]/len(truth.replace(' ', '')):.2f}/sym, acc {acc:.2f})", flush=True)
    json.dump(res, open(outp, 'w'), indent=1)
if __name__ == '__main__':
    main()
