# Search large-lag repetition in the zip payload stream (hidden raw image row length), in pixels-of-stream units (3 bits)
import sys, numpy as np
bits = np.load(sys.argv[1]); N = int(sys.argv[2])
b = bits[:N].astype(float)
res = []
for lag in range(24, 6000, 3):
    eq = (b[lag:] == b[:-lag]).mean()
    res.append((eq, lag))
res.sort(reverse=True)
print([(round(e, 3), l, l / 24) for e, l in res[:25]])
