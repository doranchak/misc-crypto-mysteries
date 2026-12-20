# Per-page and per-paragraph letter statistics to find regions with non-uniform alphabets.
import json, sys, collections, math
S = json.load(open(sys.argv[1]))
pages = collections.defaultdict(str)
for s in S:
    if s.get('font') == 'TimesNewRomanPSMT' and s.get('size') == 11.0 and 3 <= s['page'] <= 222:
        pages[s['page']] += s['text'] + "\n"
def ent(t):
    L = [c.lower() for c in t if c.isascii() and c.isalpha()]
    n = len(L)
    if n < 2: return n, 0, 0, ""
    c = collections.Counter(L)
    H = -sum(v/n*math.log2(v/n) for v in c.values())
    ic = sum(v*(v-1) for v in c.values())/(n*(n-1))*26
    missing = "".join(ch for ch in "abcdefghijklmnopqrstuvwxyz" if ch not in c)
    return n, H, ic, missing
for p in sorted(pages):
    n, H, ic, miss = ent(pages[p])
    flag = " <==" if H < 4.6 or ic > 1.2 else ""
    print(p, n, round(H,3), round(ic,3), miss, flag)
