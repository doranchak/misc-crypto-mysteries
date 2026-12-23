"""Does the dark-sum stream have English-like letter contacts, or only English-like frequencies?"""
import sys, random; sys.path.insert(0, 'work')
from k25lib import *
from ngram import solve_mono
from collections import Counter
import numpy as np
def bigram_ic(s):
    c = Counter((s[i], s[i+1]) for i in range(len(s)-1)); n = len(s)-1
    return sum(v*(v-1) for v in c.values())/(n*(n-1))*676
def z(s, trials=2000, seed=0):
    rnd = random.Random(seed); obs = bigram_ic(s); L = list(s); vals = []
    for _ in range(trials):
        rnd.shuffle(L); vals.append(bigram_ic(L))
    return obs, (obs-np.mean(vals))/np.std(vals)
x = [AZ.index(c) for c in K4D]
d = ''.join(AZ[(x[i]+x[i-1]) % 26] for i in range(1, len(x)))

src = ("TIMESGLORYISTOCALMCONTENDINGKINGSTOUNMASKFALSEHOODANDBRINGTRUTHTOLIGHTTOSTAMPTHESEALOFTIMEINAGEDTHINGS"
       "TOWAKETHEMORNANDSENTINELTHENIGHTTOWRONGTHEWRONGERTILLHERENDERRIGHTTORUINATEPROUDBUILDINGSWITHTHYHOURS"
       "SOMEWORDSTHATHAVEBEENDISGUISEDFORTHEPUZZLEMENTOFFRIENDSANDOTHERSHARPCRYPTANALYSTSDEAROLDFRODOSAIDPIPPIN")
print('dark sum stream: bigram IC %.3f z=%.2f' % z(d))
print('English 161 contiguous: bigram IC %.3f z=%.2f' % z(src[:161]))
print('English every 2nd letter: bigram IC %.3f z=%.2f' % z(src[0::2][:161]))
rnd = random.Random(3); perm = list(range(26)); rnd.shuffle(perm)
sc, _ = solve_mono([perm[ord(c)-65] for c in src[0::2][:161]], restarts=8, iters=6000)
print('every-2nd-letter English, mono-sub solved score: %.3f' % sc)
