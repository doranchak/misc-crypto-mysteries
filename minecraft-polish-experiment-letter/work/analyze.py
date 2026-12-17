"""Full analysis: periodic IC (two key-advance rules), null control, Kasiski,
column-by-column key recovery with Polish letter frequencies, round trip.
Prints statistics and keys only."""
import sys, os, math, random, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vig import crypt, body

CT = body(sys.argv[1])
latin = [c for c in CT.lower() if 'a' <= c <= 'z']
allL = [c for c in CT.lower() if c.isalpha()]

def ic(s):
    n = len(s); f = collections.Counter(s)
    return sum(v * (v - 1) for v in f.values()) / (n * (n - 1)) if n > 1 else 0

def per_ic(seq, p, norm=26):
    return sum(ic(seq[i::p]) for i in range(p)) / p * norm

print('== letters ==')
print('Latin a-z letters:', len(latin), ' all letters incl. diacritics:', len(allL))
print('Diacritic letters:', dict(collections.Counter(c for c in allL if not 'a' <= c <= 'z')))
print('IC (x26) of whole text: %.3f  (random 1.00, Polish without diacritics about 1.6)' % (ic(latin) * 26))
print('frequency:', ' '.join(f'{c}{n}' for c, n in collections.Counter(latin).most_common()))

print('\n== average column IC x26 by period ==')
random.seed(1)
shuf = latin[:]; random.shuffle(shuf)
print(' p  latin-only  all-letters  shuffled-control')
for p in range(1, 31):
    print('%2d  %9.3f  %11.3f  %16.3f%s' % (p, per_ic(latin, p), per_ic(allL, p), per_ic(shuf, p),
          '   <==' if per_ic(latin, p) > 1.4 else ''))

print('\n== Kasiski: repeated Latin-letter sequences (len>=4) ==')
s = ''.join(latin)
seen = collections.defaultdict(list)
L = 4
for i in range(len(s) - L + 1):
    seen[s[i:i+L]].append(i)
rows = []
for g, pos in seen.items():
    if len(pos) > 1:
        d = [b - a for a, b in zip(pos, pos[1:])]
        rows.append((g, pos, d))
for g, pos, d in sorted(rows, key=lambda r: r[1][0]):
    print(f'{g}  positions {pos}  gaps {d}  gap mod 14 = {[x % 14 for x in d]}')

print('\n== key recovery, period 14, Polish monogram log-likelihood ==')
pl = dict(a=8.91,i=8.21,o=7.75,e=7.66,z=5.64,n=5.52,r=4.69,w=4.65,s=4.32,t=3.98,c=3.96,y=3.76,k=3.51,d=3.25,
          p=3.13,m=2.80,u=2.50,j=2.28,l=2.10,b=1.47,g=1.42,h=1.08,f=0.30,q=0.01,v=0.02,x=0.02)
tot = sum(pl.values()); lp = {k: math.log(v / tot) for k, v in pl.items()}
key = ''
for i in range(14):
    col = latin[i::14]
    sc = sorted(((sum(lp[chr((ord(c) - 97 - sh) % 26 + 97)] for c in col), sh) for sh in range(26)), reverse=True)
    key += chr(sc[0][1] + 65)
    print('col %2d  n=%d  best %s %.1f   2nd %s %.1f   margin %.1f' % (i, len(col), chr(sc[0][1] + 65), sc[0][0],
          chr(sc[1][1] + 65), sc[1][0], sc[0][0] - sc[1][0]))
print('KEY =', key)

pt, n = crypt(CT, key, True)
back, _ = crypt(pt, key, False)
print('\nround trip encrypt(decrypt(CT)) == CT:', back == CT, ' letters used:', n)
print('plaintext IC x26: %.3f' % (ic([c for c in pt.lower() if "a" <= c <= "z"]) * 26))
# Beaufort / variant check on column 0 only (Vigenere vs others by total score)
def score(text):
    return sum(lp[c] for c in text.lower() if 'a' <= c <= 'z')
print('Polish monogram score of plaintext: %.1f ; of ciphertext: %.1f' % (score(pt), score(CT)))
# key advancing over diacritics too: best possible key per column at p=14
allpos = [c for c in CT.lower() if c.isalpha()]
tot2 = 0
for i in range(14):
    col = [c for c in allpos[i::14] if 'a' <= c <= 'z']
    tot2 += max(sum(lp[chr((ord(c) - 97 - sh) % 26 + 97)] for c in col) for sh in range(26))
print('best score if key also advanced on ą ę ł ó ś ź ż ć (p=14): %.1f  (vs %.1f)' % (tot2, score(pt)))

# Beaufort (P = K - C) at period 14: best possible per-column score
totb = 0; kb = ''
for i in range(14):
    col = latin[i::14]
    best = max((sum(lp[chr((sh - (ord(c) - 97)) % 26 + 97)] for c in col), sh) for sh in range(26))
    totb += best[0]; kb += chr(best[1] + 65)
print('Beaufort best per-column key at p=14: %s  score %.1f  (Vigenere %.1f)' % (kb, totb, score(pt)))
