"""Dead-end test: treat each sign as a LETTER (mono-alphabetic substitution) and anneal with Norvig word log-probs.
Prints best score and number of words that are English words, for the real text and 5 shuffled controls."""
import sys, os, math, random, json
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import transcription
cnt = {}
for i, line in enumerate(open(sys.argv[1])):
    w, c = line.split('\t'); cnt[w] = int(c)
    if i >= 100000: break
tot = sum(cnt.values()); LP = {w: math.log10(c / tot) for w, c in cnt.items()}
AL = 'abcdefghijklmnopqrstuvwxyz'; OOV = -11.0; IT = 200000
def anneal(args):
    words, seed = args; rng = random.Random(seed)
    glyphs = sorted({g for w in words for g in w})
    def score(k):
        s = sum(LP.get(''.join(k[g] for g in w), OOV) for w in words)
        used = {}
        for g in glyphs: used[k[g]] = used.get(k[g], 0) + 1
        return s - 2.0 * sum(v - 1 for v in used.values())
    k = {g: rng.choice(AL) for g in glyphs}; cur = score(k); best = (cur, dict(k))
    for it in range(IT):
        T = 4.0 * (1 - it / IT) ** 2 + 0.05
        g = rng.choice(glyphs); old = k[g]; k[g] = rng.choice(AL); new = score(k)
        if new >= cur or rng.random() < math.exp((new - cur) / T): cur = new
        else: k[g] = old
        if cur > best[0]: best = (cur, dict(k))
    sc, k = best
    return round(sc, 2), sum(1 for w in words if ''.join(k[g] for g in w) in LP)
if __name__ == '__main__':
    real = transcription.words(); rng = random.Random(3); toks = [g for w in real for g in w]
    texts = [('real', real)]
    for i in range(5):
        t = toks[:]; rng.shuffle(t); it = iter(t); texts.append((f'shuffled{i}', [''.join(next(it) for _ in w) for w in real]))
    jobs = [(nm, w, 100 * j + r) for j, (nm, w) in enumerate(texts) for r in range(4)]
    with Pool(8) as p: res = p.map(anneal, [(w, s) for _, w, s in jobs])
    out = {}
    for (nm, _, _), (sc, mt) in zip(jobs, res):
        if nm not in out or sc > out[nm][0]: out[nm] = (sc, mt)
    for nm, (sc, mt) in out.items(): print(nm, sc, f'{mt}/36 words')
    json.dump(out, open('results/letter_deadend.json', 'w'), indent=1)
