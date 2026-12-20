# Per-6-letter-block offset (circular median of residual) for chapter 8; print as letters, 100 blocks per line.
import sys
R = [ord(c)-97 for c in open(sys.argv[1]).read().strip()]
start = int(sys.argv[2]); ph = int(sys.argv[3]) if len(sys.argv) > 3 else 0
out = []
for b in range(start+ph, len(R)-5, 6):
    blk = R[b:b+6]
    # circular mode-ish: choose value minimizing circular distance sum
    best = min(range(26), key=lambda o: sum(min((v-o)%26, (o-v)%26) for v in blk))
    out.append(chr(97+best))
s = "".join(out)
for i in range(0, len(s), 100):
    print(start+ph+6*i, s[i:i+100])
