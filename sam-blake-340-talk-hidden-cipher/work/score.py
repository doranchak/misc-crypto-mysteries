import numpy as np
Q=np.load('/private/tmp/claude-501/s/845569979731/scratchpad/work/quadgrams_en.npy')
def sc(s):
    a=np.frombuffer(s.upper().encode(),dtype=np.uint8)-65
    return float(Q[a[:-3],a[1:-2],a[2:-1],a[3:]].sum())/(len(a)-3)
CT=''.join(open('/private/tmp/claude-501/s/845569979731/scratchpad/work/ct.txt').read().split())
