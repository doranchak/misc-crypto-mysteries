"""Calibrate the blind phoneme word solver (solve.py logic, no fixed glyphs):
 real text vs. shuffled-glyph controls (same word lengths and glyph counts) vs. planted controls
 (three English sentences written for this test, turned into CMUdict phonemes, enciphered with random sign ids).
Usage: python3.11 -I controls.py CMU COUNT1W OUT.json"""
import sys, os, math, random, json
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import phon_dict, transcription
CMU, CNT, OUT = sys.argv[1:4]
D = phon_dict.load(CMU, CNT)
PH = sorted({p for k in D for p in k})
IT = 200000
OOV = -11.0
def anneal(args):
    words, seed = args
    rng = random.Random(seed)
    glyphs = sorted({g for w in words for g in w})
    def score(key):
        s = 0.0
        for w in words:
            e = D.get(tuple(key[g] for g in w)); s += e[0] if e else OOV
        used = {}
        for g in glyphs: used[key[g]] = used.get(key[g], 0) + 1
        return s - 2.0 * sum(v - 1 for v in used.values())
    key = {g: rng.choice(PH) for g in glyphs}
    cur = score(key); best = (cur, dict(key))
    for it in range(IT):
        T = 4.0 * (1 - it / IT) ** 2 + 0.05
        g = rng.choice(glyphs); old = key[g]
        if rng.random() < 0.6:
            key[g] = rng.choice(PH); new = score(key)
            if new >= cur or rng.random() < math.exp((new - cur) / T): cur = new
            else: key[g] = old
        else:
            h = rng.choice(glyphs); key[g], key[h] = key[h], key[g]; new = score(key)
            if new >= cur or rng.random() < math.exp((new - cur) / T): cur = new
            else: key[g], key[h] = key[h], key[g]
        if cur > best[0]: best = (cur, dict(key))
    sc, k = best
    matched = sum(1 for w in words if tuple(k[g] for g in w) in D)
    return sc, matched, k
def first_pron(cmu):
    P = {}
    for line in open(cmu):
        parts = line.split('#')[0].split()
        if not parts or '(' in parts[0]: continue
        out = []
        for ph in parts[1:]:
            p = ph.rstrip('012')
            if p == 'AH' and ph.endswith('0'): p = 'AX'
            if p == 'AO': p = 'AA'
            out.append(p)
        P[parts[0]] = out
    return P
PLANT = [
 "the old man walked down to the river every morning and sat on a stone to watch the boats go by while the sun came up over the hills behind the town",
 "she said that the letter had been lost in the mail but nobody believed her because the envelope was found on her desk the next day under a pile of books",
 "when the rain stopped we went outside to look for the cat which had been hiding under the car all night and was now cold and very hungry",
]
if __name__ == '__main__':
    real = transcription.words()
    real = [w.replace('L', 'c') for w in real]  # < and round c are one sign
    rng = random.Random(7)
    toks = [g for w in real for g in w]
    shuffled = []
    for i in range(20):
        t = toks[:]; rng.shuffle(t); it = iter(t)
        shuffled.append([''.join(next(it) for _ in w) for w in real])
    P = first_pron(CMU)
    planted = []
    for s in PLANT:
        prons = [P[w] for w in s.split()]
        syms = sorted({p for pr in prons for p in pr})
        ids = [chr(c) for c in range(0x100, 0x100 + len(syms))]
        rng.shuffle(ids); m = dict(zip(syms, ids))
        planted.append([''.join(m[p] for p in pr) for pr in prons])
    jobs = [('real', 0, real, 5000 + r) for r in range(16)]
    jobs += [('shuffled', i, w, 6000 + 10 * i + r) for i, w in enumerate(shuffled) for r in range(4)]
    jobs += [('planted', i, w, 7000 + 10 * i + r) for i, w in enumerate(planted) for r in range(8)]
    with Pool(8) as pool:
        res = pool.map(anneal, [(w, s) for _, _, w, s in jobs])
    out = []
    for (kind, i, w, s), (sc, mt, k) in zip(jobs, res):
        out.append({'kind': kind, 'idx': i, 'seed': s, 'nwords': len(w), 'score': round(sc, 2), 'matched': mt})
    json.dump(out, open(OUT, 'w'), indent=1)
    import statistics as st
    for kind in ['real', 'shuffled', 'planted']:
        rows = [o for o in out if o['kind'] == kind]
        idxs = sorted({o['idx'] for o in rows})
        bests = [max(rows_i, key=lambda o: o['score']) for rows_i in ([o for o in rows if o['idx'] == i] for i in idxs)]
        print(kind, 'texts', len(idxs), 'best score per text', [b['score'] for b in bests], 'matched', [f"{b['matched']}/{b['nwords']}" for b in bests])
