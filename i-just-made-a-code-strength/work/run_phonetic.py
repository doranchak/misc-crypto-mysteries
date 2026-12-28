"""Phonetic (Pitman-like) test: glyphs -> consonant phonemes, mark columns -> vowel phonemes, scored with a
phoneme-word model built from CMUdict + word counts (work/phonetic_lm.py).  Controls: real English sentences
converted to phonemes and enciphered with the same number of symbol kinds.
Usage: run_phonetic.py phon_1w.tsv cmudict out.json iters MODES"""
import sys, os, json, random, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wsolve, wsolve_multi, streams_orig as so
from multiprocessing import Pool
CONS = list('bcdqfghjklmnxprsetovwyzu'); VOWS = list('ABCDEFGHIJKLMNO')
lm = None
def init(p):
    global lm; lm = wsolve.LM(p, keep1=True)
def job(a):
    words, opts, s, it = a; return wsolve_multi.solve(words, lm, opts, iters=it, seed=s)
SENT = ("hello everyone i made this code myself and i want to see if anyone here can crack it so good luck to you all "
        "and let me know what you think of it when you are done i have always loved puzzles and secret writing").split()
def control(words, cmu, seed):
    # phonemise SENT, take as many words as the cipher has, encipher consonants -> glyph-like symbols, vowels -> column-like
    import phonetic_map as pm
    ph = [pm.phon(w, cmu) for w in SENT][:len(words)]
    rnd = random.Random(seed); nG = len({s for w in words for s in w if not s.startswith('[')}); nV = len({s for w in words for s in w if s.startswith('[')})
    cons = collections.Counter(c for w in ph for c in w if c.islower()); vows = collections.Counter(c for w in ph for c in w if c.isupper())
    def homo(cnt, n, tag):
        order = [c for c, _ in cnt.most_common()]; m = {c: [f'{tag}{c}0'] for c in order}
        for j in range(max(0, n - len(order))): m[order[j % len(order)]].append(f'{tag}{order[j % len(order)]}{j+1}')
        return m
    hc, hv = homo(cons, nG, 'G'), homo(vows, nV, '[')
    enc = [[rnd.choice(hc[c]) if c.islower() else rnd.choice(hv[c]) for c in w] for w in ph]
    return enc, ' '.join(ph)
def main():
    tsv, cmup, outp, iters = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
    import phonetic_map as pm
    cmu = pm.load(cmup); L = so.load(); res = {}
    with Pool(4, initializer=init, initargs=(tsv,)) as P:
        for m in sys.argv[5].split(','):
            free = m.endswith('f'); mm = m[:-1] if free else m
            words = so.words(L, mm); syms = {s for w in words for s in w}
            opts = {s: (CONS + VOWS if free else (VOWS if s.startswith('[') else CONS)) for s in syms}
            r = P.map(job, [(words, opts, s, iters) for s in range(8)]); b = max(r, key=lambda t: t[0])
            rnd = random.Random(3); flat = [s for w in words for s in w]; rnd.shuffle(flat); nw = []; i = 0
            for w in words: nw.append(flat[i:i + len(w)]); i += len(w)
            rn = P.map(job, [(nw, opts, s, iters) for s in range(4)]); null = max(t[0] for t in rn)
            cw, truth = control(words, cmu, 9); copts = {s: (VOWS if s.startswith('[') else CONS) for w in cw for s in w}
            rc = P.map(job, [(cw, copts, s, iters) for s in range(4)]); bc = max(rc, key=lambda t: t[0])
            cdec = ' '.join(''.join(bc[1][s] for s in w) for w in cw)
            acc = sum(a == b for a, b in zip(cdec, truth)) / len(truth)
            dec = ' '.join(''.join(b[1][s] for s in w) for w in words)
            res[m] = {'best': b[0], 'null': null, 'control': bc[0], 'control_acc': acc, 'key': b[1], 'decode': dec}
            print(f"{m}: best {b[0]:.1f} null {null:.1f} control {bc[0]:.1f} (acc {acc:.2f}, n_ctl {len(truth.replace(' ',''))}) n {len(flat)}", flush=True)
    json.dump(res, open(outp, 'w'), indent=1)
if __name__ == '__main__':
    main()
