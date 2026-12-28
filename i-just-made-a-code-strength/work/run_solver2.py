# Fairer controls + vowel-constrained runs.
# Control: length-matched word salad sampled from count_1w (1-letter words = a/i), enciphered with the
# same symbol->letter multiplicity profile as the real text; scores tell what English would reach.
import sys, random, json, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wsolve, streams
from multiprocessing import Pool
LMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'count_1w.txt')
lm = None
def init():
    global lm; lm = wsolve.LM(LMP)
def job(a):
    words, seed, iters, allowed = a
    return wsolve.solve(words, lm, iters=iters, seed=seed, allowed=allowed)
def length_matched(words, seed):
    rnd = random.Random(seed); bylen = collections.defaultdict(list)
    for i, ln in enumerate(open(LMP)):
        if i > 30000: break
        w, c = ln.split('\t')
        if w.isalpha() and (len(w) > 1 or w in 'ai'): bylen[len(w)].append((w, int(c)))
    out = []
    for w in words:
        cand = bylen[len(w)]; ws = [c for _, c in cand]
        out.append(rnd.choices([x for x, _ in cand], weights=ws)[0])
    # encipher: letters -> symbols, extra homophones for frequent letters to match type count
    nsym = len({s for w in words for s in w}); letters = collections.Counter(''.join(out))
    syms = {c: [f'S{c}0'] for c in letters}; order = [c for c, _ in letters.most_common()]
    for j in range(max(0, nsym - len(letters))): syms[order[j % len(order)]].append(f'S{order[j % len(order)]}{j+1}')
    return [[rnd.choice(syms[c]) for c in w] for w in out], ' '.join(out)
if __name__ == '__main__':
    tr, outp, iters = sys.argv[1], sys.argv[2], int(sys.argv[3])
    L = streams.load(tr); res = {}
    words = streams.items_to_words(L, 'H1b')
    V = 'aeiouy'; C = 'bcdfghjklmnpqrstvwxyz'
    syms = {s for w in words for s in w}
    vow = {s: V for s in syms if s.startswith('.') or s == 'D'}
    vow.update({s: C for s in syms if s not in vow})
    with Pool(8, initializer=init) as P:
        r = P.map(job, [(words, s, iters, None) for s in range(8)]); b = max(r, key=lambda t: t[0])
        res['H1b_free'] = {'best': b[0], 'key': b[1], 'decode': wsolve.decode(words, b[1])}
        r = P.map(job, [(words, s, iters, vow) for s in range(8)]); b = max(r, key=lambda t: t[0])
        res['H1b_vowel_constrained'] = {'best': b[0], 'key': b[1], 'decode': wsolve.decode(words, b[1])}
        ctl = []
        for cs in range(6):
            pw, truth = length_matched(words, 500 + cs)
            r = P.map(job, [(pw, s, iters, None) for s in range(4)]); b = max(r, key=lambda t: t[0])
            dec = wsolve.decode(pw, b[1])
            acc = sum(x == y for x, y in zip(dec, truth)) / len(truth)
            # score of the true key, for reference
            tk = {s: s[1] for w in pw for s in w}
            true_sc = sum(lm_wlp for lm_wlp in [0])  # placeholder (computed below)
            ctl.append({'score': b[0], 'acc': round(acc, 3)})
        res['length_matched_controls'] = ctl
    for k in ('H1b_free', 'H1b_vowel_constrained'): print(k, round(res[k]['best'], 1))
    print('controls', [(round(c['score'], 1), c['acc']) for c in ctl])
    json.dump(res, open(outp, 'w'), indent=1)
