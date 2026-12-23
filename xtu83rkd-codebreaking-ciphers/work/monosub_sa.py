# Simulated-annealing monoalphabetic solver with word breaks, scored by a 27^5 (A-Z + space) 5-gram table
# (AZdecrypt "5-grams_english+spaces_jarlve_reddit_v1912", one byte per 5-gram). Every glyph type, Latin
# letters included, is treated as an unknown cipher symbol; optional fixed keys. Prints scores + keys only.
import sys, random, math, json
TABLE = sys.argv[1]
tab = open(TABLE, 'rb').read()
assert len(tab) == 27**5
SP = 26
def load(words):
    # words: list of lists of glyph tokens
    syms = sorted({g for w in words for g in w})
    return syms
def score_seq(seq):
    s = 0
    for i in range(len(seq) - 4):
        a, b, c, d, e = seq[i:i+5]
        s += tab[(((a*27 + b)*27 + c)*27 + d)*27 + e]
    return s
def solve(words, fixed, iters=60000, restarts=12, seed=1):
    rnd = random.Random(seed)
    syms = load(words)
    idx = {g: i for i, g in enumerate(syms)}
    flat = [SP]
    for w in words:
        flat += [('g', idx[g]) for g in w] + [SP]
    free = [g for g in syms if g not in fixed]
    fixed_letters = {fixed[g] for g in fixed if g in idx}
    best_all = None
    for r in range(restarts):
        letters = [l for l in range(26) if l not in fixed_letters]
        rnd.shuffle(letters)
        key = {}
        for g in syms:
            key[g] = fixed[g] if g in fixed else None
        pool = letters[:]
        for g in free: key[g] = pool.pop()
        unused = pool  # letters not assigned
        def dec():
            return [x if x == SP else key[syms[x[1]]] for x in flat]
        cur = score_seq(dec()); best = (cur, dict(key))
        T0, T1 = 0.12 * len(flat) * 3, 1.0
        for it in range(iters):
            T = T0 * (T1 / T0) ** (it / iters)
            g = rnd.choice(free)
            if unused and rnd.random() < 0.3:
                j = rnd.randrange(len(unused)); old = key[g]; key[g] = unused[j]; unused[j] = old
                new = score_seq(dec())
                if new >= cur or rnd.random() < math.exp((new - cur) / T): cur = new
                else: unused[j] = key[g]; key[g] = old
            else:
                h = rnd.choice(free)
                if h == g: continue
                key[g], key[h] = key[h], key[g]
                new = score_seq(dec())
                if new >= cur or rnd.random() < math.exp((new - cur) / T): cur = new
                else: key[g], key[h] = key[h], key[g]
            if cur > best[0]: best = (cur, dict(key))
        if best_all is None or best[0] > best_all[0]: best_all = best
    key = best_all[1]
    text = ' '.join(''.join(chr(65 + key[g]) for g in w) for w in words)
    return best_all[0], len(flat), key, text
if __name__ == '__main__':
    cfg = json.load(open(sys.argv[2]))
    out = open(sys.argv[3], 'w')
    for name, item in cfg.items():
        words = item['words']; fixed = {k: ord(v) - 65 for k, v in item.get('fixed', {}).items()}
        sc, n, key, text = solve(words, fixed, iters=item.get('iters', 40000), restarts=item.get('restarts', 8))
        print(f"{name}: score/char {sc/n:.2f}  (n={n})", flush=True)
        out.write(f"## {name}\nscore/char {sc/n:.2f}\nkey {json.dumps({g: chr(65+v) for g, v in key.items()}, ensure_ascii=False)}\n{text}\n\n")
