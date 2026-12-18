"""Basic statistics of the hidden page-1 block. Usage: python3 stats.py ../src/hidden_text_page1.txt"""
import sys
from collections import Counter, defaultdict
rows = open(sys.argv[1]).read().split()
ct = ''.join(rows); n = len(ct); c = Counter(ct)
print(f"rows {len(rows)} x {len(rows[0])} = {n} letters")
print("frequency:", ' '.join(f"{k}{v}" for k, v in sorted(c.items(), key=lambda x: -x[1])))
print("absent:", ''.join(ch for ch in 'abcdefghijklmnopqrstuvwxyz' if ch not in c))
ioc = sum(v * (v - 1) for v in c.values()) / (n * (n - 1))
print(f"IoC {ioc:.4f} (x26 = {ioc*26:.3f}; English ~1.73, random 1.00)")
for L in (5, 4, 3):
    d = defaultdict(list)
    for i in range(n - L + 1): d[ct[i:i+L]].append(i)
    reps = {k: v for k, v in d.items() if len(v) > 1}
    print(f"repeated {L}-grams: {len(reps)}", dict(sorted(reps.items(), key=lambda x: -len(x[1]))[:12]))
for ch in 'jbzmw':
    print(ch, [(i, i // 26, i % 26) for i, x in enumerate(ct) if x == ch])
names = 'davidfaradaybettyloujensendarleneferrinmichaelmageaubryanhartnellceceliashepardpaulstine'
rem = c - Counter(names); miss = Counter(names) - c
print("seven Zodiac victims' names inside the multiset:", 'yes' if not miss else f'no {dict(miss)}',
      '| left over:', ''.join(sorted(rem.elements())))
