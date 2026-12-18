# Fit the overlay JPEG's quantisation tables (read with +-2 noise) against IJG quality-scaled tables
import sys, numpy as np
raw = np.frombuffer(open(sys.argv[1], 'rb').read(), dtype=np.uint8).astype(int)
ZZ = [0,1,8,16,9,2,3,10,17,24,32,25,18,11,4,5,12,19,26,33,40,48,41,34,27,20,13,6,7,14,21,28,
      35,42,49,56,57,50,43,36,29,22,15,23,30,37,44,51,58,59,52,45,38,31,39,46,53,60,61,54,47,55,62,63]
LUM = [16,11,10,16,24,40,51,61,12,12,14,19,26,58,60,55,14,13,16,24,40,57,69,56,14,17,22,29,51,87,80,62,
       18,22,37,56,68,109,103,77,24,35,55,64,81,104,113,92,49,64,78,87,103,121,120,101,72,92,95,98,112,100,103,99]
CHR = [17,18,24,47,99,99,99,99,18,21,26,66,99,99,99,99,24,26,56,99,99,99,99,99,47,66,99,99,99,99,99,99] + [99]*32
def ijg(base, q):
    s = 5000 // q if q < 50 else 200 - 2*q
    return [min(255, max(1, (b*s + 50)//100)) for b in base]
def circ(a, b):
    d = abs(a - b) % 256
    return min(d, 256 - d)
for name, start, base in [('luma', 117, LUM), ('chroma', 186, CHR)]:
    obs = raw[start:start+64]
    print(name, 'observed (zigzag):', obs.tolist())
    best = []
    for q in range(1, 101):
        t = ijg(base, q)
        tz = [t[ZZ[i]] for i in range(64)]
        err = sum(circ(obs[i], tz[i]) for i in range(64))
        err_odd = sum(circ(obs[i], tz[i]) for i in range(64) if (start + i) % 2 == 1)
        best.append((err, err_odd, q))
    best.sort()
    print('  best IJG fits (total err, odd-byte err, quality):', best[:5])
