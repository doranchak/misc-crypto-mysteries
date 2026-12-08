# Do the grawlix's character codes (ASCII/Latin-1, EBCDIC cp037, IBM 029 digit punches, Selectric unshift)
# turn into English under simple letter mappings?  Score = best share of letters covered by
# dictionary words (>=3 letters, top-20k) in a DP segmentation; print scores only.
import math
S = '@#$%¢&*”?:¼)&*%$#'
words = set()
for i, line in enumerate(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'words60k.txt'))):
    if i >= 20000: break
    w = line.split()[0].lower()
    if w.isalpha() and len(w) >= 3: words.add(w)
def cover(t):
    n = len(t); best = [0]*(n+1)
    for i in range(1, n+1):
        best[i] = best[i-1]
        for L in range(3, min(12, i)+1):
            if t[i-L:i] in words: best[i] = max(best[i], best[i-L] + L)
    return best[n] / n
lat = [ord(c) if c not in '”' else 34 for c in S]
ebc = list(S.replace('”', '"').encode('cp037'))
schemes = {'Latin-1/ASCII code': lat, 'EBCDIC cp037 byte': ebc}
res = []
for name, vals in schemes.items():
    for k in range(26):
        res.append((cover(''.join(chr(97 + (v + k) % 26) for v in vals)), f'{name} (+{k}) mod 26'))
    for k in range(-80, 1):
        t = ''.join(chr(96 + v + k) if 1 <= v + k <= 26 else '?' for v in vals)
        if '?' not in t: res.append((cover(t), f'{name} {k:+d} as A1Z26'))
# digit-pair reading of the decimal codes
dec = ''.join(str(v) for v in lat)
for off in (0, 1):
    pairs = [int(dec[i:i+2]) for i in range(off, len(dec)-1, 2)]
    for k in range(26):
        res.append((cover(''.join(chr(97 + (p + k) % 26) for p in pairs)), f'decimal digit pairs off{off} (+{k}) mod 26'))
res.sort(reverse=True)
print('candidates tested:', len(res))
for sc, name in res[:6]: print(f'{sc:.2f}  {name}')
# control: a real 17-letter English phrase scores
print('control "unplug the machines":', round(cover('unplugthemachines'), 2))
# chance baseline: best of 104 random 17-letter strings, English letter frequencies, 200 repeats
import random
random.seed(7)
F = 'etaoinshrdlcumwfgypbvkjxqz'; wts = [12.7,9.1,8.2,7.5,7.0,6.7,6.3,6.1,6.0,4.3,4.0,2.8,2.8,2.4,2.4,2.2,2.0,2.0,1.9,1.5,1.0,0.8,0.15,0.15,0.1,0.07]
bests = sorted(max(cover(''.join(random.choices(F, wts, k=17))) for _ in range(104)) for _ in range(200))
print('chance: median best-of-104 = %.2f, 95th pct = %.2f' % (bests[100], bests[190]))
