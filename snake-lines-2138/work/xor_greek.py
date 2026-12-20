# Recover repeating XOR key assuming Greek UTF-8 plaintext (bytes ce/cf + continuation 80-bf, plus ASCII space/punct/digits)
import sys, numpy as np
by = np.frombuffer(open(sys.argv[1], 'rb').read()[:int(sys.argv[2])], dtype=np.uint8)
K = int(sys.argv[3])
allowed = {0xce, 0xcf} | set(range(0x80, 0xc0)) | set(b' .,;:!?-0123456789\n') | {0xe2, 0xc2, 0xb7}
key = []
for j in range(K):
    col = by[j::K]
    sc = sorted(((sum((int(c) ^ k) in allowed for c in col), k) for k in range(256)), reverse=True)
    key.append(sc[0][1])
    print(j, [(s, hex(k), chr(k) if 32 <= k < 127 else '.') for s, k in sc[:4]], len(col))
print('key', bytes(key))
pt = bytes(int(c) ^ key[i % K] for i, c in enumerate(by))
open(sys.argv[4], 'wb').write(pt)
s = pt.decode('utf-8', 'replace')
print('bad chars', s.count('�'), 'of', len(s))
