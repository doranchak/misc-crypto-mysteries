# Cipher 2: expected Huffman bit counts for several plaintext alphabets (numbers only)
import os, re, heapq
from collections import Counter
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
y = open(os.path.join(base, 'private/plaintext_yefim.txt')).read()
def huff_len(text):
    c = Counter(text)
    h = [(v, i, None) for i, v in enumerate(c.values())]
    heapq.heapify(h); total = 0; k = len(h)
    while len(h) > 1:
        a = heapq.heappop(h); b = heapq.heappop(h)
        total += a[0] + b[0]; k += 1
        heapq.heappush(h, (a[0] + b[0], k, None))
    return total, len(c)
variants = {
 'letters only upper': re.sub(r'[^A-Z]', '', y.upper()),
 'letters+space upper': re.sub(r' +', ' ', re.sub(r'[^A-Z ]', ' ', y.upper().replace('’', ''))).strip(),
 'raw text (case+punct)': y.replace('\n', ' ').strip(),
 'lower+punct': y.lower().replace('\n', ' ').strip(),
}
for k, t in variants.items():
    print(f'{k:25s} len={len(t):5d}', 'huffman bits/distinct', huff_len(t))
