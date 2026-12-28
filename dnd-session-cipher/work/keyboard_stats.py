"""Keyboard-geometry statistics of the D&D text vs English text and vs random substitutions of English.
usage: python3.11 -I keyboard_stats.py <ciphertext.txt> <english_corpus.txt>"""
import sys, re, random, collections, json
ct = open(sys.argv[1]).read().lower()
en = open(sys.argv[2]).read().lower()
LEFT = set('qwertasdfgzxcvb'); RIGHT = set('yuiophjklnm')
INDEX = set('rtfgvbyuhjnm')
FINGER = {}
for row in ['qwertyuiop', 'asdfghjkl', 'zxcvbnm']:
    for i, c in enumerate(row):
        FINGER[c] = {0: 'Lp', 1: 'Lr', 2: 'Lm', 3: 'Li', 4: 'Li', 5: 'Ri', 6: 'Ri', 7: 'Rm', 8: 'Rr', 9: 'Rp'}[i]
def stats(words):
    s = ''.join(words); n = len(s)
    big = [(w[i], w[i+1]) for w in words for i in range(len(w)-1)]
    alt = sum((a in LEFT) != (b in LEFT) for a, b in big) / len(big)
    idx = sum(c in INDEX for c in s) / n
    samef = sum(FINGER[a] == FINGER[b] and a != b for a, b in big) / len(big)
    c = collections.Counter(s); ic = sum(v*(v-1) for v in c.values()) / (n*(n-1))
    return dict(alternation=round(alt, 3), index_finger_share=round(idx, 3), same_finger_bigrams=round(samef, 3), IC=round(ic, 4), distinct=len(c))
cw = re.findall('[a-z]+', ct)
res = {'cipher': stats(cw)}
ew = re.findall('[a-z]+', en)
rng = random.Random(1)
# English windows of the same letter count, plain and under random monoalphabetic substitutions
plain, subst = [], []
for k in range(2000):
    i = rng.randrange(len(ew) - 80); w = []
    while sum(map(len, w)) < 158: w.append(ew[i]); i += 1
    plain.append(stats(w))
    perm = list('abcdefghijklmnopqrstuvwxyz'); rng.shuffle(perm); m = dict(zip('abcdefghijklmnopqrstuvwxyz', perm))
    subst.append(stats([''.join(m[c] for c in x) for x in w]))
def summ(L, key):
    v = sorted(d[key] for d in L); return dict(mean=round(sum(v)/len(v), 3), p99=v[int(.99*len(v))], max=v[-1])
for key in ['alternation', 'index_finger_share', 'same_finger_bigrams']:
    res[key] = {'english_plain': summ(plain, key), 'english_random_substitution': summ(subst, key),
                'p_subst_ge_cipher': sum(d[key] >= res['cipher'][key] for d in subst) / len(subst)}
print(json.dumps(res, indent=1))
