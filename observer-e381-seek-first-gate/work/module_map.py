# usage: module_map.py grid.json payload.txt (unused) out.json
# Map each lock's ciphertext (and the five hint lines) to the QR modules that carry it, for the report's QR visualizer.
import json, sys, re, numpy as np
from segno import consts
d = json.load(open(sys.argv[1])); G = np.array(d["grid"]); n = d["n"]; V = d["version"]
payload = open(sys.argv[2], encoding="utf-8").read(); pb = payload.encode("utf-8")
# --- rebuild reserved map and module order (same as qr_raw.py) ---
def reserved(V, n):
    R = np.zeros((n, n), bool)
    R[:9, :9] = True; R[:9, n-8:] = True; R[n-8:, :9] = True; R[6, :] = True; R[:, 6] = True
    cnt = V//7 + 2; last = n - 7; step = (V*8 + cnt*3 + 5)//(cnt*4 - 4)*2
    pos = [6] + [last - i*step for i in range(cnt-2, -1, -1)]
    for r in pos:
        for c in pos:
            if (r, c) in ((6, 6), (6, last), (last, 6)): continue
            R[r-2:r+3, c-2:c+3] = True
    R[:6, n-11:n-8] = True; R[n-11:n-8, :6] = True; R[n-8, 8] = True
    return R
R = reserved(V, n)
order = []; c = n-1; up = True
while c > 0:
    if c == 6: c -= 1
    for r in (range(n-1, -1, -1) if up else range(n)):
        for cc in (c, c-1):
            if not R[r, cc]: order.append((r, cc))
    up = not up; c -= 2
blocks = []
for ec in consts.ECC[V][consts.ERROR_LEVEL_H]:
    blocks += [ec.num_data] * ec.num_blocks
# data codeword (block b, index k) -> interleaved position
pos_of = {}; i = 0
for k in range(max(blocks)):
    for b, nd in enumerate(blocks):
        if k < nd: pos_of[(b, k)] = i; i += 1
linear = []  # linear data codeword index -> interleaved index
for b, nd in enumerate(blocks):
    for k in range(nd): linear.append(pos_of[(b, k)])
# bitstream: payload byte offset -> bit range, following the segment list (mode 4 = byte, 2 = alnum)
segs = [("B", 8), ("A", 24), ("B", 140), ("A", 23), ("B", 66), ("A", 35), ("B", 288)]
assert sum(L for _, L in segs) == len(pb), (sum(L for _, L in segs), len(pb))
bitpos = {}; p = 0; off = 0
for m, L in segs:
    if m == "B":
        p += 4 + 16
        for j in range(L): bitpos[off + j] = (p + 8*j, p + 8*j + 8)
        p += 8*L
    else:
        p += 4 + 11
        for j in range(L):
            pair = j//2; start = p + 11*pair
            width = 11 if (pair*2 + 1 < L) else 6
            bitpos[off + j] = (start, start + width)
        p += (L//2)*11 + (L % 2)*6
    off += L
def modules_for(sub):
    i = pb.index(sub.encode("utf-8")); j = i + len(sub.encode("utf-8"))
    b0 = bitpos[i][0]; b1 = bitpos[j-1][1]
    mods = set()
    for bit in range(b0, b1):
        cw = bit // 8; inter = linear[cw]
        mods.add(order[inter*8 + bit % 8])
    return sorted(mods), (b0, b1)
out = {"n": n, "grid": G.tolist(), "locks": {}}
for key, sub in [("I", "GSV UIRHG PVB RH NRIILI"), ("II", "01000101 00110011 00111000 00110001"),
                 ("III", "13-15-18-19-05"), ("IV", "Uif lfz jt uisff."), ("V", "45 33 38 31")]:
    mods, br = modules_for(sub); out["locks"][key] = [[int(a), int(b)] for a, b in mods]
    print(key, "bits", br, "modules", len(mods))
json.dump(out, open(sys.argv[4], "w"))
