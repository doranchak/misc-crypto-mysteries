"""Simulated-annealing word-level solver: glyph -> phoneme key, score = sum of word log10 P
(pronunciation found in CMUdict) with an OOV floor, minus a penalty for two glyphs sharing a phoneme.
Usage: python3.11 -I solve.py CMU COUNT1W RESTARTS ITERS [fix=g:PH,...] [words=file]"""
import sys, os, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import phon_dict, transcription
cmu, cnt, R, IT = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
fix = {}
wordsrc = None
for a in sys.argv[5:]:
    if a.startswith('fix='):
        for kv in a[4:].split(','):
            g, p = kv.split(':'); fix[g] = p
    if a.startswith('words='): wordsrc = a[6:]
D = phon_dict.load(cmu, cnt)
PH = sorted({p for k in D for p in k})
words = transcription.words() if not wordsrc else json.load(open(wordsrc))
glyphs = sorted({g for w in words for g in w})
OOV = -11.0
def score(key):
    s = 0.0
    for w in words:
        e = D.get(tuple(key[g] for g in w))
        s += e[0] if e else OOV
    used = {}
    for g in glyphs: used[key[g]] = used.get(key[g], 0) + 1
    s -= 2.0 * sum(v - 1 for v in used.values())
    return s
def anneal(rng):
    key = {g: fix.get(g, rng.choice(PH)) for g in glyphs}
    free = [g for g in glyphs if g not in fix]
    cur = score(key); best = (cur, dict(key))
    for it in range(IT):
        T = 4.0 * (1 - it / IT) ** 2 + 0.05
        g = rng.choice(free); old = key[g]
        if rng.random() < 0.6:
            key[g] = rng.choice(PH); new = score(key)
            if new >= cur or rng.random() < math.exp((new - cur) / T): cur = new
            else: key[g] = old
        else:
            h = rng.choice(free); key[g], key[h] = key[h], key[g]; new = score(key)
            if new >= cur or rng.random() < math.exp((new - cur) / T): cur = new
            else: key[g], key[h] = key[h], key[g]
        if cur > best[0]: best = (cur, dict(key))
    return best
if __name__ == '__main__':
    out = []
    for r in range(R):
        rng = random.Random(1000 + r)
        sc, key = anneal(rng)
        nmatch = sum(1 for w in words if tuple(key[g] for g in w) in D)
        out.append({'score': round(sc, 2), 'matched': nmatch, 'key': key})
        print(f'restart {r}: score {sc:.2f} matched {nmatch}/{len(words)}', flush=True)
    out.sort(key=lambda o: -o['score'])
    json.dump(out, open(os.environ.get('OUT', 'solve_out.json'), 'w'), indent=1)
