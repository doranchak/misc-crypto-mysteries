"""Pack the first N digits of pi (from a digits file) as base64 BCD (2 digits per byte) for the report's encoder."""
import sys, base64
src, N, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
d = open(src).read().strip()[:N]
if len(d) % 2: d += '0'
b = bytes(int(d[i]) * 16 + int(d[i+1]) for i in range(0, len(d), 2))
open(out, 'w').write(base64.b64encode(b).decode())
print(len(d), 'digits ->', len(b), 'bytes')
