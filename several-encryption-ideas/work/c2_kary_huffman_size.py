# Cipher 2: total length of k-ary Huffman codes for several plaintext alphabets (numbers only)
import os, re, heapq, itertools
from collections import Counter
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
y = open(os.path.join(base, 'private/plaintext_yefim.txt')).read()
def kary_len(text, k):
    c = Counter(text); cnt = itertools.count()
    w = list(c.values())
    while (len(w) - 1) % (k - 1): w.append(0)
    h = [(x, next(cnt)) for x in w]; heapq.heapify(h); total = 0
    while len(h) > 1:
        s = sum(heapq.heappop(h)[0] for _ in range(k)); total += s
        heapq.heappush(h, (s, next(cnt)))
    return total
V = {
 'letters': re.sub(r'[^A-Z]', '', y.upper()),
 'letters+space': re.sub(r' +', ' ', re.sub(r'[^A-Z ]', ' ', y.upper().replace('’', ''))).strip(),
 'letters+space (timeout)': re.sub(r' +', ' ', re.sub(r'[^A-Z ]', ' ', y.upper().replace('’', ''))).strip().replace('TIME OUT', 'TIMEOUT'),
 'lower+punct': y.lower().replace('\n', ' ').strip(),
 'raw': y.replace('\n', ' ').strip(),
 'raw with newlines': y.strip(),
}
for name, t in V.items():
    print(f'{name:28s} len={len(t):5d} distinct={len(set(t)):3d} binary={kary_len(t,2)} ternary={kary_len(t,3)} 4-ary={kary_len(t,4)}')
