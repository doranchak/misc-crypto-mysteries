# Model chapter-8 letters as W[(i+phase)%6] + offset (mod 26); track best phase/offset per 6-letter block.
import json, sys, collections
S = json.load(open(sys.argv[1]))
txt = ''.join(s['text']+'\n' for s in S if s.get('size')==11.0 and s.get('font')=='TimesNewRomanPSMT' and 158<=s['page']<=186)
L = [ord(c.lower())-97 for c in txt if c.isascii() and c.isalpha()]
W = [0, 8, 4, 8, 11, 12]   # from "sawade" - 18
def circ(d):
    d %= 26
    return min(d, 26-d)
out = []
for b in range(0, len(L)-5, 6):
    blk = L[b:b+6]
    best = None
    for ph in range(6):
        for o in range(26):
            err = sum(circ(blk[j] - (W[(j+ph)%6] + o)) for j in range(6))
            if best is None or err < best[0]:
                best = (err, ph, o)
    out.append((b, best))
line = []
for b, (err, ph, o) in out:
    line.append(f"{ph}{chr(97+o)}{err if err<10 else '+'}")
print(len(out))
for i in range(0, len(line), 20):
    print(out[i][0], " ".join(line[i:i+20]))
