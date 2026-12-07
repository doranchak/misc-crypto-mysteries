"""Stroke-kit test: which English words / two-word phrases can be built from the 11 pen marks
at the foot of the Exorcist letter, if marks may be moved and rotated freely (the freedom the
"TO KILL!" reading uses)?

Kit (from segment.py + manual stroke split):
  7 straight bars (1 long + 6 short), 2 ovals, 1 dot, 1 pin (bar with a round head).
Substitutions used by the published "TO KILL!" reading are allowed:
  an oval may serve as a bar (Brooks's K arm), the pin may serve as a bar, as a dotted 'i', or as '!'.
Letter recipes ('s' bar, 'o' oval, 'd' dot, 'p' pin). C, S, U need curves and are not buildable.

Usage: python3 stroke_kit.py count_1w.txt count_2w.txt out.json [dict]
Words must also be lowercase entries of the dictionary (default /usr/share/dict/words, which drops
names, brands and acronyms); 'a' and 'i' are added.
"""
import json, sys, itertools
from collections import Counter

R = {
 'a': ['sss', 'os'], 'b': ['soo'], 'd': ['so'], 'e': ['ssss'], 'f': ['sss'], 'g': ['os'],
 'h': ['sss'], 'i': ['s', 'sd', 'p'], 'j': ['sd'], 'k': ['sss'], 'l': ['s', 'ss'], 'm': ['ssss'],
 'n': ['sss'], 'o': ['o'], 'p': ['so'], 'q': ['os'], 'r': ['ss', 'sos'], 't': ['ss'], 'v': ['ss'],
 'w': ['ssss'], 'x': ['ss'], 'y': ['ss', 'sss'], 'z': ['sss'],
 '!': ['p', 'sd'], '.': ['d'],
}
KIT = dict(s=7, o=2, d=1, p=1)          # 11 marks


def options(word):
    """Set of (S, O, D, P) slot-count vectors the word can need."""
    vecs = {(0, 0, 0, 0)}
    for ch in word:
        if ch not in R:
            return set()
        nxt = set()
        for v in vecs:
            for rec in R[ch]:
                c = Counter(rec)
                nxt.add((v[0] + c['s'], v[1] + c['o'], v[2] + c['d'], v[3] + c['p']))
        vecs = {v for v in nxt if v[0] <= 10 and v[1] <= 2 and v[2] <= 1 and v[3] <= 1}
    return vecs


def exact(v):
    """Uses all 11 marks exactly: dot used, ovals/pin either in their own role or as bars."""
    S, O, D, P = v
    return D == 1 and O <= 2 and P <= 1 and S + O + P == 10


def fits(v):
    S, O, D, P = v
    return O <= 2 and D <= 1 and P <= 1 and S <= 7 + (2 - O) + (1 - P)


def main(f1, f2, out, dict_path='/usr/share/dict/words'):
    D = {w.strip() for w in open(dict_path) if w.strip() and w.strip().islower()} | {'a', 'i'}
    words = []
    for line in open(f1):
        w, n = line.split('\t')
        if (w.isalpha() and len(w) >= 2 or w in ('a', 'i')) and w in D:
            words.append((w, int(n)))
    words = words[:40000]
    wopt = {w: options(w) for w, _ in words}
    single_exact = [w for w, _ in words if any(exact(v) for v in wopt[w])]
    single_bang = [w for w, _ in words if not any(exact(v) for v in wopt[w]) and
                   any(exact((v[0] + a[0], v[1], v[2] + a[1], v[3] + a[2])) for v in wopt[w]
                       for a in ((0, 0, 1), (1, 1, 0), (0, 1, 0)))]   # + '!' (pin | bar+dot) or '.'
    pairs, pairs_bang = [], []
    for line in open(f2):
        try:
            ws, n = line.rstrip('\n').split('\t')
            a, b = ws.split(' ')
        except ValueError:
            continue
        if not (a.isalpha() and b.isalpha()):
            continue
        if a not in D or b not in D:
            continue
        oa, ob = options(a), options(b)
        if not oa or not ob:
            continue
        comb = {(x[0] + y[0], x[1] + y[1], x[2] + y[2], x[3] + y[3]) for x in oa for y in ob}
        if any(exact(v) for v in comb):
            pairs.append((a + ' ' + b, int(n)))
        elif any(exact((v[0] + d[0], v[1], v[2] + d[1], v[3] + d[2])) for v in comb
                 for d in ((0, 0, 1), (1, 1, 0), (0, 1, 0))):
            pairs_bang.append((a + ' ' + b, int(n)))
    def dedupe(lst):
        best = {}
        for p, n in lst:
            best[p] = best.get(p, 0) + n
        return sorted(best.items(), key=lambda t: -t[1])
    pairs, pairs_bang = dedupe(pairs), dedupe(pairs_bang)
    res = dict(kit=KIT, recipes=R, n_words_scanned=len(words),
               single_exact=single_exact, single_with_punct=single_bang,
               pairs_exact=[p for p, _ in pairs], pairs_with_punct=[p for p, _ in pairs_bang])
    json.dump(res, open(out, 'w'), indent=0)
    print('words scanned', len(words))
    print('single words using all 11 marks', len(single_exact))
    print('single words + ! or . using all 11', len(single_bang))
    print('two-word phrases (count_2w) using all 11', len(pairs))
    print('two-word phrases + ! or . using all 11', len(pairs_bang))
    for t in ('to kill', 'look ill', 'kill me', 'to die', 'knife', 'i kill', 'leigh', 'jfk', 'fry', 'my thing'):
        oo = set()
        for part in [t.replace(' ', '')]:
            oo = options(part)
        print(f'{t!r:12} exact={any(exact(v) for v in oo)} '
              f'with !={any(exact((v[0], v[1], v[2], v[3] + 1)) for v in oo)} fits={any(fits(v) for v in oo)}')


if __name__ == '__main__':
    main(*sys.argv[1:])
