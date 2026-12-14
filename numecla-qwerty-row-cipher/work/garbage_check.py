"""Is the 'garbage text' tail hiding a second layer? Score simple transforms with a
quadgram log-frequency model built from Norvig count_1w (top 50k words, freq-weighted), compare
with English sentences and shuffled controls. Prints scores only."""
import math, random, collections, re, sys, os
here = os.path.dirname(os.path.abspath(__file__))
cnt = collections.Counter()
for line in open(os.path.join(here, 'count_1w_top50k.txt')):
    w, c = line.split()
    w = '_' + w + '_'
    for i in range(len(w) - 3):
        cnt[w[i:i+4]] += int(c)
TOT = sum(cnt.values())  # standard quadgram log-frequency score, floor = 1e-11
def score(s):  # per-char avg log prob of letters only, no spaces (word boundaries unknown)
    s = re.sub('[^a-z]', '', s.lower())
    # strip '_' grams: use only within-word grams for a no-space text -> crude but consistent
    tot = 0
    for i in range(len(s) - 3):
        g = s[i:i+4]
        tot += math.log((cnt[g] + 0.01 * TOT / 1e9) / TOT)
    return tot / max(1, len(s) - 3)
garb = 'qwoqwiairbirwautwbqyeauwoiebriweawet'
eng = ['decipher me you probably dont know this but', 'the following will show you some garbage text',
       'hello this is a secret message that you found', 'meet me at the old bridge tomorrow at noon ok']
rnd = random.Random(1)
print('English refs :', [round(score(e), 2) for e in eng])
sh = []
for e in eng:
    for _ in range(50):
        l = list(re.sub('[^a-z]', '', e)); rnd.shuffle(l); sh.append(score(''.join(l)))
print('shuffled refs: mean %.2f max %.2f' % (sum(sh)/len(sh), max(sh)))
print('garbage as-is: %.2f' % score(garb))
def caesar(s, k): return ''.join(chr((ord(c) - 97 + k) % 26 + 97) for c in s)
best = max((score(caesar(garb, k)), k) for k in range(26)); print('best caesar   : %.2f (shift %d)' % best)
best = max((score(caesar(garb[::-1], k)), k) for k in range(26)); print('best rev+caes : %.2f (shift %d)' % best)
print('atbash       : %.2f' % score(''.join(chr(219 - ord(c)) for c in garb)))
rows = ['qwertyuiop', 'asdfghjkl', 'zxcvbnm']
def kshift(s, d):
    out = ''
    for c in s:
        for r in rows:
            if c in r: out += r[(r.index(c) + d) % len(r)]
    return out
for d in (-2, -1, 1, 2): print('kbd shift %+d : %.2f' % (d, score(kshift(garb, d))))
# row swap: read plain digits as A-row / B-row instead
digs = re.findall(r'\d[AB]?', '1291281A845B8421A7525B1631A729835B48231A235')
for name, r in (('home row', rows[1]), ('bottom row', rows[2])):
    s = ''.join((r[('1234567890'.index(t[0])) % len(r)] if len(t) == 1 else 'x') for t in digs)
    print('digits->%-10s: %.2f' % (name, score(s)))
for k in (2, 3):
    for o in range(k): print('every %d off %d: %.2f' % (k, o, score(garb[o::k])))
