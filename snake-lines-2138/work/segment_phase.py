# Find maximal 24-bit-periodic segments in a bit stream and histogram their start/end phases mod 24
import sys, numpy as np, collections
bits = np.load(sys.argv[1]); N = int(sys.argv[2]); P = int(sys.argv[3]) if len(sys.argv) > 3 else 24
b = bits[:N]
eq = (b[P:] == b[:-P])  # eq[i]: b[i+P]==b[i]
# segments: runs of eq true of length >= 2P
segs = []
i = 0
while i < len(eq):
    if eq[i]:
        j = i
        while j < len(eq) and eq[j]: j += 1
        if j - i >= 2 * P: segs.append((i, j + P))  # periodic span [i, j+P)
        i = j
    else: i += 1
print('segments', len(segs), 'covered bits', sum(e - s for s, e in segs), 'of', N)
st = collections.Counter(s % P for s, e in segs); en = collections.Counter(e % P for s, e in segs)
print('start phase mod', P, sorted(st.items(), key=lambda t: -t[1])[:10])
print('end phase mod', P, sorted(en.items(), key=lambda t: -t[1])[:10])
print('first segments', segs[:20])
