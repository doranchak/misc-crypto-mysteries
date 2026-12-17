# Low-level QR decode: format info, unmask, codewords, RS check, bitstream, padding.
import json, sys, numpy as np
import reedsolo, segno
d = json.load(open(sys.argv[1])); G = np.array(d["grid"]); n = d["n"]; V = d["version"]
# format info (top-left copy)
fmt_bits = []
for c in [0,1,2,3,4,5,7,8]: fmt_bits.append(G[8, c])
for r in [7,5,4,3,2,1,0]: fmt_bits.append(G[r, 8])
f = int("".join(map(str, fmt_bits)), 2)
# second copy
fb2 = [G[n-1-i, 8] for i in range(7)] + [G[8, n-8+i] for i in range(8)]
f2 = int("".join(map(str, fb2)), 2)
def bch_fmt(data):
    g = 0b10100110111; v = data << 10
    for i in range(14, 9, -1):
        if v >> i & 1: v ^= g << (i-10)
    return ((data << 10) | v) ^ 0b101010000010010
table = {bch_fmt(x): x for x in range(32)}
def best(fw):
    return min(table.items(), key=lambda kv: bin(kv[0]^fw).count("1"))
for fw in (f, f2):
    k, x = best(fw); print("format raw", bin(fw), "-> data", x, "dist", bin(k^fw).count("1"), "ecl", ["M","L","H","Q"][x>>3], "mask", x & 7)
k, x = best(f); ecl = ["M","L","H","Q"][x>>3]; mask = x & 7
# version info
vb = [G[i//3, n-11+i%3] for i in range(18)]
print("version info bits", "".join(map(str, vb[::-1])))
# function pattern map via segno (same version, any data) - build reserved map
def reserved(V, n):
    R = np.zeros((n, n), bool)
    R[:9, :9] = True; R[:9, n-8:] = True; R[n-8:, :9] = True
    R[6, :] = True; R[:, 6] = True
    # alignment positions
    import math
    if V > 1:
        cnt = V//7 + 2
        last = n - 7
        step = (V*8 + cnt*3 + 5)//(cnt*4 - 4)*2 if V != 32 else 26
        pos = [6] + [last - i*step for i in range(cnt-2, -1, -1)]
        for r in pos:
            for c in pos:
                if (r == 6 and c == 6) or (r == 6 and c == last) or (r == last and c == 6): continue
                R[r-2:r+3, c-2:c+3] = True
        print("alignment pos", pos)
    if V >= 7:
        R[:6, n-11:n-8] = True; R[n-11:n-8, :6] = True
    R[n-8, 8] = True
    return R
R = reserved(V, n)
masks = [lambda r,c:(r+c)%2==0, lambda r,c:r%2==0, lambda r,c:c%3==0, lambda r,c:(r+c)%3==0,
         lambda r,c:(r//2+c//3)%2==0, lambda r,c:(r*c)%2+(r*c)%3==0, lambda r,c:((r*c)%2+(r*c)%3)%2==0,
         lambda r,c:((r+c)%2+(r*c)%3)%2==0]
bits = []; order = []
c = n-1; up = True
while c > 0:
    if c == 6: c -= 1
    rows = range(n-1, -1, -1) if up else range(n)
    for r in rows:
        for cc in (c, c-1):
            if not R[r, cc]:
                bits.append(G[r, cc] ^ (1 if masks[mask](r, cc) else 0)); order.append((r, cc))
    up = not up; c -= 2
print("data modules", len(bits))
# RS block structure from segno's internal tables
from segno import consts
print([a for a in dir(consts) if 'ECC' in a.upper() or 'BLOCK' in a.upper()])
print("segno ECL consts", consts.ERROR_LEVEL_L, consts.ERROR_LEVEL_M, consts.ERROR_LEVEL_Q, consts.ERROR_LEVEL_H)
lv = {"L": consts.ERROR_LEVEL_L, "M": consts.ERROR_LEVEL_M, "Q": consts.ERROR_LEVEL_Q, "H": consts.ERROR_LEVEL_H}[ecl]
spec = consts.ECC[V][lv]
blocks = []
for ec in spec:
    for _ in range(ec.num_blocks): blocks.append((ec.num_data, ec.num_total - ec.num_data))
cw = [int("".join(map(str, bits[i:i+8])), 2) for i in range(0, len(bits) - len(bits) % 8, 8)]
print("codewords", len(cw), "blocks", len(blocks), "remainder bits", bits[len(cw)*8:])
maxd = max(b[0] for b in blocks); ecn = blocks[0][1]
data_blocks = [[] for _ in blocks]; ec_blocks = [[] for _ in blocks]
i = 0
for k in range(maxd):
    for bi, (nd, ne) in enumerate(blocks):
        if k < nd: data_blocks[bi].append(cw[i]); i += 1
for k in range(ecn):
    for bi in range(len(blocks)): ec_blocks[bi].append(cw[i]); i += 1
assert i == len(cw)
rs = reedsolo.RSCodec(ecn)
data = []; total_err = 0; errpos = []
for bi in range(len(blocks)):
    msg = bytearray(data_blocks[bi] + ec_blocks[bi])
    dec, full, ep = rs.decode(msg)
    total_err += len(ep); errpos.append(list(ep))
    data += list(dec)
print("RS errors per block", [len(e) for e in errpos], "total", total_err)
bs = "".join(f"{x:08b}" for x in data)
# parse segments
p = 0; segs = []
def take(k):
    global p; v = int(bs[p:p+k], 2); p += k; return v
while p + 4 <= len(bs):
    mode = take(4)
    if mode == 0: segs.append(("TERM", p)); break
    if mode == 7:
        eci = take(8); segs.append(("ECI", eci)); continue
    if mode == 4:
        L = take(16); payload = bytes(take(8) for _ in range(L)); segs.append(("BYTE", L, payload)); continue
    if mode == 2:
        L = take(11); segs.append(("ALNUM", L)); p += (L//2)*11 + (L%2)*6; continue
    if mode == 1:
        L = take(10); segs.append(("NUM", L)); p += (L//3)*10 + [0,4,7][L%3]; continue
    segs.append(("MODE?", mode)); break
for s in segs: print(s[:2], (s[2][:80] if len(s) > 2 else ""))
# padding after terminator
pend = (p + 7)//8
pad = data[pend:]
print("terminator at bit", p, "pad start byte", pend, "of", len(data))
print("bits between terminator and byte boundary:", bs[p:pend*8])
print("pad bytes", len(pad), "nonstandard:", [ (j,hex(x)) for j,x in enumerate(pad) if x != [0xEC,0x11][j%2]][:50])
open(sys.argv[2], "wb").write(bytes(data))
