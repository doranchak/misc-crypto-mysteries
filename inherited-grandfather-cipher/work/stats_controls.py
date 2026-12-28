"""Statistics and null controls for the decoded text.
Usage: python3.11 -I work/stats_controls.py <folder> <quadgrams.json> <wordlist.txt>
quadgrams.json from work/build_quadgrams.py (8 Gutenberg novels); wordlist = google-10000-english-no-swears.txt
(https://github.com/first20hours/google-10000-english). Writes results/stats.json; prints scores only.
"""
import sys, json, math, random, collections
F = sys.argv[1]; sys.path.insert(0, F + '/work')
from codec import decode, encode, dec_pair, CONS, VOW, ALPHA
Q = json.load(open(sys.argv[2])); q, floor = Q['q'], Q['floor']
words = set(w.strip().upper() for w in open(sys.argv[3]) if len(w.strip()) >= 2) | {'A', 'I'}
l1, l2 = open(F + '/src/reddit-saved-page/ciphertext.txt').read().split()[:2]
def qscore(t): return sum(q.get(t[i:i+4], floor) for i in range(len(t)-3)) / (len(t)-3)
def coverage(t):
    # DP: max letters covered by dictionary words of length>=3 (plus A/I), rest = 1-letter junk
    n = len(t); best = [0]*(n+1)
    for i in range(1, n+1):
        best[i] = best[i-1]
        for L in range(1, min(i, 14)+1):
            w = t[i-L:i]
            if (L >= 3 or w in ('A','I','AN','AS','AT','BE','BY','DO','GO','HE','IF','IN','IS','IT','ME','MY','NO','OF','ON','OR','SO','TO','UP','US','WE')) and w in words:
                best[i] = max(best[i], best[i-L] + L)
    return best[n] / n
plain = decode(l1, l2)
res = {'length': len(l1), 'plain_q': qscore(plain), 'plain_cov': coverage(plain)}
rnd = random.Random(1)
def nulls(fn, N):
    s = [fn() for _ in range(N)]
    qs = [qscore(x) for x in s]; cs = [coverage(x) for x in s]
    return {'q_mean': sum(qs)/N, 'q_max': max(qs), 'cov_mean': sum(cs)/N, 'cov_max': max(cs)}
def shuf(s):
    x = list(s); rnd.shuffle(x); return ''.join(x)
res['null_shuffle_line2'] = nulls(lambda: decode(l1, shuf(l2)), 500)
res['null_shuffle_line1'] = nulls(lambda: decode(shuf(l1), l2), 500)
res['null_offsets'] = {o: {'q': qscore(decode(l1, l2[o:]+l2[:o])), 'cov': coverage(decode(l1, l2[o:]+l2[:o]))} for o in range(1, 11)}
res['null_swapped_lines'] = {'q': qscore(decode(l2, l1)), 'cov': coverage(decode(l2, l1))}
# alternative rule families on the same pairs (same-ring: sum / difference instead of midpoint)
def alt(rule):
    out = []
    for s, k in zip(l1, l2):
        r = CONS if s in CONS else VOW; n = len(r)
        if (k in r):
            a, b = r.index(s), r.index(k)
            v = {'sum': a+b, 'diff': a-b, 'rdiff': b-a}[rule]
            out.append(r[v % n])
        else:
            out.append(dec_pair(s, k)[0])
    return ''.join(out)
res['alt_rules'] = {r: {'q': qscore(alt(r)), 'cov': coverage(alt(r))} for r in ('sum', 'diff', 'rdiff')}
# planted control: a different English sentence of 158 letters through encode() then decode()
planted_src = ('THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG WHILE THE OLD MAN WATCHED FROM HIS PORCH AND WONDERED '
               'WHETHER THE RAIN WOULD COME BEFORE THE HARVEST WAS SAFELY STORED IN THE BARN THAT VERY NIGHT BY THE RIVER')
pl = ''.join(c for c in planted_src if c in ALPHA)[:158]
a, b = encode(pl)
res['planted'] = {'len': len(pl), 'roundtrip_ok': decode(a, b) == pl, 'q': qscore(pl), 'cov': coverage(pl),
                  'null_shuffle_line2_q_mean': sum(qscore(decode(a, shuf(b))) for _ in range(200))/200}
# frequency / IC statistics
def ic(t):
    c = collections.Counter(t); n = len(t); return sum(v*(v-1) for v in c.values())/(n*(n-1))
res['ic'] = {'plain': ic(plain), 'line1': ic(l1), 'line2': ic(l2)}
res['freq'] = {name: collections.Counter(t).most_common() for name, t in (('plain', plain), ('line1', l1), ('line2', l2))}
pairs = collections.Counter(zip(l1, l2))
res['repeated_pairs'] = [s+k for (s, k), v in pairs.items() if v > 1]
kinds = collections.Counter(('V' if s in VOW else 'C') + ('V' if k in VOW else 'C') for s, k in zip(l1, l2))
res['pair_kinds'] = dict(kinds)
res['ring_agreement'] = sum((s in VOW) == (p in VOW) for s, p in zip(l1, plain))
json.dump(res, open(F + '/results/stats.json', 'w'), indent=1)
print('decoded   q/char %.3f  coverage %.3f' % (res['plain_q'], res['plain_cov']))
for k in ('null_shuffle_line2', 'null_shuffle_line1'):
    v = res[k]; print('%-19s q mean %.3f max %.3f | cov mean %.3f max %.3f' % (k, v['q_mean'], v['q_max'], v['cov_mean'], v['cov_max']))
print('offsets 1-10 q max %.3f cov max %.3f' % (max(v['q'] for v in res['null_offsets'].values()), max(v['cov'] for v in res['null_offsets'].values())))
print('swapped lines', {k: round(v, 3) for k, v in res['null_swapped_lines'].items()})
print('alt rules', {r: (round(v['q'], 3), round(v['cov'], 3)) for r, v in res['alt_rules'].items()})
print('planted', {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res['planted'].items()})
print('IC', {k: round(v, 4) for k, v in res['ic'].items()}, 'repeated', res['repeated_pairs'], 'kinds', res['pair_kinds'], 'ring agree', res['ring_agreement'])
print('top plain', res['freq']['plain'][:6], 'top l1', res['freq']['line1'][:5], 'top l2', res['freq']['line2'][:5])
