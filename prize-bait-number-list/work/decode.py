#!/usr/bin/env python3
"""Full decoder, with the layer-by-layer table and an exact re-encoding check.

Usage:  python3 -I work/decode.py src/numbers.txt results/

Layers (outermost first):
  1. N = B + 3*M, B = 1904628418159341938826, M a string of 0/1 digits
  2. M is a binary number V (20 bits)
  3. V = 4096*(255 - c) - 1365*r_i, with r_i = 48 + 24*(i mod 2) - i
     (i = row number 0..23 from the top, c = character code)
     Because 4096 = 3*1365 + 1, V mod 1365 = 255 - c whatever r_i is.
  4. The rows hold the message last character first.
"""
import json, sys, os

B = 1904628418159341938826
nums = [l.strip() for l in open(sys.argv[1]) if l.strip()]
out = sys.argv[2] if len(sys.argv) > 2 else None

rows = []
for i, n in enumerate(nums):
    d = int(n) - B
    assert d % 3 == 0
    M = str(d // 3)
    assert set(M) <= {'0', '1'}
    V = int(M, 2)
    s = V % 1365
    T = V // 1365
    c = 255 - s
    r = 3 * s - T                      # the per-row key that falls out
    hi, lo = V >> 12, V & 0xFFF
    rows.append(dict(row=i + 1, i=i, N=n, M=M.zfill(22), V=V, V_hex=f"{V:05X}", hi=hi, lo=lo,
                     T=T, s=s, r=r, code=c, char=chr(c)))
    assert r == 48 + 24 * (i % 2) - i, (i, r)
    assert lo == (16 + 1365 * i + 8 * (i % 2)) % 4096

reading = ''.join(r['char'] for r in rows)
message = reading[::-1]

# exact re-encoding
def encode(msg):
    res = []
    for i, ch in enumerate(msg[::-1]):
        r = 48 + 24 * (i % 2) - i
        V = 4096 * (255 - ord(ch)) - 1365 * r
        res.append(str(B + 3 * int(bin(V)[2:])))
    return res

assert encode(message) == nums, "re-encoding mismatch"

print(f"rows read top to bottom : {reading!r}")
print(f"message (bottom to top) : {message!r}")
print("re-encoding reproduces all 24 numbers digit for digit: True\n")
hdr = "row  N                       M = (N-B)/3              V(hex)  V       V mod 1365  255-s  char  r_i"
print(hdr)
for r in rows:
    print(f"{r['row']:>3}  {r['N']}  {r['M']}  {r['V_hex']}  {r['V']:>6}  {r['s']:>10}  {r['code']:>5}  {r['char']!r:>4}  {r['r']:>3}")

if out:
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'decode.tsv'), 'w') as f:
        keys = ['row', 'N', 'M', 'V', 'V_hex', 'hi', 'lo', 'T', 's', 'r', 'code', 'char']
        f.write('\t'.join(keys) + '\n')
        for r in rows:
            f.write('\t'.join(str(r[k]) for k in keys) + '\n')
    json.dump(dict(B=str(B), rows=rows, reading=reading, message=message), open(os.path.join(out, 'decode.json'), 'w'), indent=1)
