import numpy as np, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
Q = np.load(os.path.join(HERE, 'data', 'quad.npy'))
def qscore(s):
    a = np.frombuffer(re.sub('[^A-Z]', '', s.upper()).encode(), dtype=np.uint8) - 65
    if len(a) < 4: return -99.0
    return float(Q[a[:-3], a[1:-2], a[2:-1], a[3:]].mean())
def qscore_arr(a):
    return float(Q[a[:-3], a[1:-2], a[2:-1], a[3:]].mean())
