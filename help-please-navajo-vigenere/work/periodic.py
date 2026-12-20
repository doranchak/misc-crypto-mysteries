# Periodic IC and best per-column Caesar shifts (Vigenere / Beaufort / variant) for periods 1-12.
import math
import os
CT = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'ciphertext.txt')).read()
L = ''.join(c for c in CT if c.isalpha())
EN = [8.17,1.49,2.78,4.25,12.7,2.23,2.02,6.09,6.97,.15,.77,4.03,2.41,6.75,7.51,1.93,.1,5.99,6.33,9.06,2.76,.98,2.36,.15,1.97,.07]
EN = [x/100 for x in EN]
def ic(s):
    from collections import Counter
    c = Counter(s); n = len(s)
    return sum(v*(v-1) for v in c.values())/(n*(n-1))*26 if n > 1 else 0
for p in range(1, 13):
    cols = [L[i::p] for i in range(p)]
    print(p, round(sum(ic(c) for c in cols)/p, 3))
def best(col, mode):
    res = []
    for k in range(26):
        ll = 0
        for c in col:
            x = ord(c)-65
            if mode == 'vig': pt = (x-k) % 26
            elif mode == 'beau': pt = (k-x) % 26
            else: pt = (x+k) % 26
            ll += math.log(EN[pt])
        res.append((ll, k))
    res.sort(reverse=True)
    return res
for p in (1,2,3,6,9):
    for mode in ('vig', 'beau'):
        tot = 0; key = ''
        for i in range(p):
            b = best(L[i::p], mode)[0]
            tot += b[0]; key += chr(65+b[1])
        print(p, mode, key, round(tot/len(L), 3))
