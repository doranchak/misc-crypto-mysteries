# Run wsolve on each hypothesis + shuffled nulls + a planted English control; parallel restarts.
import sys, random, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wsolve, streams
from multiprocessing import Pool
LMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'count_1w.txt')
lm = None
def init():
    global lm; lm = wsolve.LM(LMP)
def job(args):
    words, seed, iters = args
    sc, k = wsolve.solve(words, lm, iters=iters, seed=seed)
    return sc, k
def shuffled(words, seed):
    rnd = random.Random(seed); flat = [s for w in words for s in w]; rnd.shuffle(flat)
    out, i = [], 0
    for w in words: out.append(flat[i:i+len(w)]); i += len(w)
    return out
def planted(words, seed):
    # English text with the same word-length sequence where possible, enciphered homophonically
    rnd = random.Random(seed)
    text = ("i just made a code and i am curious to see how strong it is so here it is and good luck to "
            "everyone who tries to solve it because i think it will be hard for most people to crack "
            "but maybe not for you since you have done this kind of thing many times before now").split()
    nsym = len({s for w in words for s in w}); n = sum(len(w) for w in words)
    # pick consecutive words until length ~ n
    out = []; tot = 0; i = rnd.randrange(5)
    while tot < n: out.append(text[i % len(text)]); tot += len(text[i % len(text)]); i += 1
    letters = sorted({c for w in out for c in w}); syms = {c: [f'S{c}'] for c in letters}
    extra = nsym - len(letters)
    cnt = sorted(letters, key=lambda c: -sum(w.count(c) for w in out))
    for j in range(max(0, extra)): syms[cnt[j % len(cnt)]].append(f'S{cnt[j % len(cnt)]}{j}')
    return [[rnd.choice(syms[c]) for c in w] for w in out], ' '.join(out)
if __name__ == '__main__':
    tr, outp = sys.argv[1], sys.argv[2]; iters = int(sys.argv[3]) if len(sys.argv) > 3 else 60000
    L = streams.load(tr); res = {}
    with Pool(8, initializer=init) as P:
        for mode in sys.argv[4].split(','):
            words = streams.items_to_words(L, mode)
            r = P.map(job, [(words, s, iters) for s in range(8)])
            best = max(r, key=lambda t: t[0])
            nulls = []
            for ns in range(4):
                nw = shuffled(words, 100+ns)
                rn = P.map(job, [(nw, s, iters) for s in range(4)])
                nulls.append(max(t[0] for t in rn))
            pw, ptxt = planted(words, 7)
            rp = P.map(job, [(pw, s, iters) for s in range(4)])
            bp = max(rp, key=lambda t: t[0])
            res[mode] = {'best': best[0], 'per_symbol': best[0]/sum(map(len, words)), 'nulls': nulls,
                         'key': best[1], 'decode': wsolve.decode(words, best[1]),
                         'planted_score': bp[0], 'planted_decode': wsolve.decode(pw, bp[1]), 'planted_truth': ptxt}
            print(f"{mode}: best {best[0]:.1f}  nulls {[round(v,1) for v in nulls]}  planted solved: {wsolve.decode(pw, bp[1]) == ptxt}", flush=True)
    json.dump(res, open(outp, 'w'), indent=1)
