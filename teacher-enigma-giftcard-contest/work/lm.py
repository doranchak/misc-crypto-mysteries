import numpy as np, os
H = os.path.dirname(os.path.abspath(__file__))
Q = np.fromfile(os.path.join(H, 'data/quad.f32'), np.float32)
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def qscore(t):
    a = [ord(c) - 65 for c in t]
    if len(a) < 4: return -9
    return float(sum(Q[((a[i]*26+a[i+1])*26+a[i+2])*26+a[i+3]] for i in range(len(a)-3)) / (len(a)-3))
def ic(t):
    from collections import Counter
    c = Counter(t); n = len(t)
    return sum(v*(v-1) for v in c.values()) / (n*(n-1))
