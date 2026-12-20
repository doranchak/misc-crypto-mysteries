# Recover a repeating XOR key (length K) for the layer2 payload, assuming plaintext alphabet sets
import sys, numpy as np, collections
by = np.frombuffer(open(sys.argv[1], 'rb').read()[:int(sys.argv[2])], dtype=np.uint8)
K = int(sys.argv[3])
alph_zip = set(b'0123456789ABCDEF:') | {0xe2, 0x80, 0x94, 0xc2, 0xb7, 0x00}
alph_print = set(range(32, 127)) | {9, 10, 13}
alph_utf8 = set(range(32, 127)) | {10} | set(range(0x80, 0xc0)) | set(range(0xc2, 0xf0))
for nm, A in (('zipfmt', alph_zip), ('printable', alph_print), ('utf8ish', alph_utf8)):
    keys = []
    for j in range(K):
        col = by[j::K]
        cands = []
        for k in range(256):
            ok = sum((int(c) ^ k) in A for c in col)
            cands.append((ok / len(col), k))
        cands.sort(reverse=True)
        keys.append(cands[:3])
    print(nm, [(round(c[0][0], 2), hex(c[0][1])) for c in keys])
