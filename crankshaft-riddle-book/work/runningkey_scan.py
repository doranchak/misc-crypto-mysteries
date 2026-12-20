# Search for an image hidden with a running key taken from other text in the book:
# if X = img + B(shifted), the first differences dX and dB coincide far more often than 1/26 when aligned.
# Coincidences of first-difference sequences are counted for all offsets via FFT.
import json, sys
import numpy as np
S = json.load(open(sys.argv[1]))
chap_start = [3, 28, 48, 67, 89, 114, 141, 158, 186, 223]
seqs = {}
for k in range(9):
    txt = ''.join(s['text']+'\n' for s in S if s.get('size')==11.0 and s.get('font')=='TimesNewRomanPSMT' and chap_start[k] <= s['page'] < chap_start[k+1])
    L = np.array([ord(c.lower())-97 for c in txt if c.isascii() and c.isalpha()])
    if k == 7:
        seqs['8a'] = L[:7263]; seqs['8img'] = L[7263:]
    else:
        seqs[str(k+1)] = L
def coinc(a, b):
    da = (a[1:] - a[:-1]) % 26; db = (b[1:] - b[:-1]) % 26
    n = len(da) + len(db)
    N = 1 << int(np.ceil(np.log2(n)))
    tot = np.zeros(N)
    for v in range(26):
        fa = np.fft.rfft((da == v).astype(float), N)
        fb = np.fft.rfft((db == v).astype(float)[::-1], N)
        tot += np.fft.irfft(fa*fb, N)
    return tot, len(da), len(db)
names = list(seqs)
results = []
for i, a in enumerate(names):
    for b in names[i:]:
        tot, la, lb = coinc(seqs[a], seqs[b])
        # overlap length for each lag index
        idx = np.arange(len(tot))
        lag = idx - (lb - 1)          # alignment of da[j] with db[j-lag]
        ov = np.minimum(la, lb + lag) - np.maximum(0, lag)
        ok = ov > 2000
        if a == b: ok &= (lag != 0)
        rate = np.where(ok, tot/np.maximum(ov, 1), 0)*26
        j = np.argmax(rate)
        results.append((rate[j], a, b, int(lag[j]), int(ov[j])))
results.sort(reverse=True)
for r in results[:12]:
    print("rate x26 = %.3f  %s vs %s  lag %d  overlap %d" % r)
