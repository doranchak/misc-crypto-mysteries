import sys, re, numpy as np
sys.path.insert(0, sys.argv[1]); from common import Q, qscore_arr
t = open(sys.argv[2]).read()
P1 = [l.strip() for l in t.split("\n") if l.startswith("    ") and l.strip()][int(sys.argv[3])]
L = np.frombuffer(re.sub('[^A-Z]','',P1.upper()).encode(),dtype=np.uint8)-65
n=len(L)
best=[]
for per in range(1, 31):
    # variants: vig (p = c - k), beaufort (p = k - c), var-beaufort (p = c + k)
    for var in ('vig','beau','vbeau'):
        key = [0]*per
        def dec(key):
            k = np.array([key[i%per] for i in range(n)])
            if var=='vig': return (L-k)%26
            if var=='beau': return (k-L)%26
            return (L+k)%26
        cur = qscore_arr(dec(key))
        improved=True
        while improved:
            improved=False
            for i in range(per):
                for v in range(26):
                    if v==key[i]: continue
                    old=key[i]; key[i]=v; s=qscore_arr(dec(key))
                    if s>cur: cur=s; improved=True
                    else: key[i]=old
        best.append((cur, per, var, ''.join(chr(65+x) for x in key)))
best.sort(reverse=True)
for b in best[:8]: print(round(b[0],3), b[1], b[2], b[3])
