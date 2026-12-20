# Cipher 1: test window-sum hypotheses for the shift stream (numbers only)
import re, os
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = re.sub(r'[^A-Z]', '', open(os.path.join(base, 'results/c1_ciphertext.txt')).read())
P = re.sub(r'[^A-Z]', '', open(os.path.join(base, 'private/plaintext_yefim.txt')).read().upper())
n = len(C)
k = [(ord(C[i]) - ord(P[i])) % 26 for i in range(n)]
best = []
for off in (0, 1):
    pv = [ord(x) - 65 + off for x in P]; cv = [ord(x) - 65 + off for x in C]
    for nm, src in (('P', pv), ('C', cv)):
        for W in range(1, 41):
            for start in (0, 1):   # window includes current (0) or only previous (1)
                for sign in (1, -1):
                    hits = 0
                    for i in range(W + 1, n):
                        s = sum(src[i - start - j] for j in range(W)) if start == 1 else sum(src[i - j] for j in range(W))
                        # for start==0 current letter included (only meaningful for P)
                        for const in [0]:
                            pass
                        d = (k[i] - sign * s) % 26
                        best.append(d)
                    from collections import Counter
                    cnt = Counter(best); best = []
                    top = cnt.most_common(1)[0]
                    if top[1] > 0.2 * (n - W - 1):
                        print(nm, 'off', off, 'W', W, 'start', start, 'sign', sign, 'top const', top, 'of', n - W - 1)
print('done')
