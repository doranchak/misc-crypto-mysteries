# Stage 1: trailing-whitespace steganography in the site's index.html
# each of 53 lines ends in 8 whitespace chars: space = 0, tab = 1 -> one byte per line;
# 16-bit big-endian length prefix, then ASCII.  usage: python3 -I whitespace_decode.py <html> [json_out]
import sys, re, json
lines = open(sys.argv[1], encoding='utf-8').read().split('\n')
rows = []
for i, l in enumerate(lines):
    m = re.search(r'[ \t]+$', l)
    if m:
        bits = m.group(0).replace(' ', '0').replace('\t', '1')
        rows.append({'line': i + 1, 'text': l[:m.start()], 'bits': bits, 'byte': int(bits, 2)})
data = bytes(r['byte'] for r in rows)
n = int.from_bytes(data[:2], 'big')
print(len(rows), 'lines with trailing whitespace; length prefix', n)
print(data[2:2 + n].decode('ascii'))
if len(sys.argv) > 2:
    json.dump(rows, open(sys.argv[2], 'w'), indent=1)
