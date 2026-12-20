# "Where the letters lead": follow pointer chains (jump = letter value) through the whole body letter stream.
# Reports the coalesced path(s) and the letters on them, for a=1..z=26 (and a=0..z=25 variants).
import json, sys, collections
S = json.load(open(sys.argv[1]))
txt = ''.join(s['text']+'\n' for s in S if s.get('size')==11.0 and s.get('font')=='TimesNewRomanPSMT' and 3 <= s['page'] <= 222)
mode = sys.argv[2]   # 'letters' or 'chars'
if mode == 'letters':
    seq = [c for c in txt if c.isascii() and c.isalpha()]
else:
    seq = [c for c in txt.replace('\n', ' ')]
N = len(seq)
def val(c, base):
    if c.isascii() and c.isalpha(): return ord(c.lower())-97+base
    return None
for base in (1, 0):
    nxt = [None]*N
    for i, c in enumerate(seq):
        v = val(c, base)
        if v is None or v == 0: v = 1
        nxt[i] = i+v if i+v < N else None
    # count how many starts (first 300 positions) pass through each position
    visits = collections.Counter()
    for s0 in range(0, 300):
        p = s0; seen = 0
        while p is not None:
            visits[p] += 1; p = nxt[p]
    common = [p for p, v in visits.items() if v == 300]
    common.sort()
    print(f"mode={mode} base={base}: positions visited by all 300 starts: {len(common)}; first at {common[0] if common else None}")
    path = common[:200]
    print("  letters on common path:", "".join(seq[p] for p in path[:150]))
