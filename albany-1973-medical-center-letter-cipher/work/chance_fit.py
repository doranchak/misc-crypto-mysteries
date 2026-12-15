"""How surprising is it that the 9 key-forced letters C O N . . E . H E N L Y fit a real name at all?
Draw random letters (English monogram frequencies) at the 9 forced positions (1,2,3,6,8,9,10,11,12), leave 4, 5, 7
free (as in the 'MINE' scenario), and test whether ANY census female first name + (initial) + surname fits.
Also: with the observed letters, how many fits are there (CONNIE ? HENLY only)?  Writes results/chance_fit.txt."""
import os, random
D = "/Users/doranchak/projects/github/zkc-server/data"
HERE = os.path.dirname(os.path.abspath(__file__))
def names(fn): return [l.split()[0] for l in open(os.path.join(D, fn)) if l.strip()]
FEM, LAST = names("dist.female.first.txt"), names("dist.all.last.txt")
MALE = names("dist.male.first.txt")
FIXED = [1, 2, 3, 6, 8, 9, 10, 11, 12]
FREQ = dict(zip("ETAOINSHRDLCUMWFGYPBVKJXQZ", [12.7,9.1,8.2,7.5,7.0,6.7,6.3,6.1,6.0,4.3,4.0,2.8,2.8,2.4,2.4,2.2,2.0,2.0,1.9,1.5,1.0,.8,.15,.15,.1,.07]))
LET, W = zip(*FREQ.items())

def index(words, start, length):
    """set of tuples (letters at fixed positions) for words of given length placed at 'start'"""
    s = set()
    for w in words:
        if len(w) != length: continue
        s.add(tuple(w[p - start] for p in FIXED if start <= p < start + length))
    return s
IDX = {}
for k in range(2, 11):
    IDX[("F", k)] = index(FEM, 1, k)
    IDX[("L", k + 1, 12 - k)] = index(LAST, k + 1, 12 - k)       # first(k)+last
    if k <= 9: IDX[("L", k + 2, 11 - k)] = index(LAST, k + 2, 11 - k)  # first(k)+initial+last

def key(pat, start, length):
    return tuple(pat[p] for p in FIXED if start <= p < start + length)

MID = {}   # first-name list used as a middle name: index by (start, length)
def mid_ok(pat, start, length):
    k = (start, length)
    if k not in MID: MID[k] = index(FEM + MALE, start, length)
    return key(pat, start, length) in MID[k]
LAST_ANY = {}
def last_ok(pat, start, length):
    k = (start, length)
    if k not in LAST_ANY: LAST_ANY[k] = index(LAST, start, length)
    return key(pat, start, length) in LAST_ANY[k]
def fits3(pat):
    """FIRST + MIDDLE NAME (>=2 letters, from the first-name lists) + LAST"""
    hits = []
    for k in range(2, 9):
        if key(pat, 1, k) not in IDX[("F", k)]: continue
        for m in range(2, 11 - k):
            if 12 - k - m < 2: continue
            if mid_ok(pat, k + 1, m) and last_ok(pat, k + m + 1, 12 - k - m): hits.append(("F+M+L", k, m))
    return hits

def fits(pat):
    hits = []
    for k in range(2, 11):
        if key(pat, 1, k) not in IDX[("F", k)]: continue
        if key(pat, k + 1, 12 - k) in IDX[("L", k + 1, 12 - k)]: hits.append(("F+L", k))
        if k <= 9 and key(pat, k + 2, 11 - k) in IDX[("L", k + 2, 11 - k)]: hits.append(("F+I+L", k))
    return hits

obs = {1: "C", 2: "O", 3: "N", 6: "E", 8: "H", 9: "E", 10: "N", 11: "L", 12: "Y"}
out = [f"observed C O N . . E . H E N L Y -> fits: {fits(obs)}; with a middle NAME: {fits3(obs)}"]
rng = random.Random(2026)
N = 200000; hit = 0; hit_fl = 0; hit3 = 0; N3 = 20000
for it in range(N):
    pat = {p: rng.choices(LET, W)[0] for p in FIXED}
    h = fits(pat)
    hit += bool(h); hit_fl += any(t == "F+L" for t, _ in h)
    if it < N3: hit3 += bool(h) or bool(fits3(pat))
out.append(f"including FIRST+MIDDLE-NAME+LAST splits (first {N3} patterns): {hit3}/{N3} = {hit3/N3:.3%} admit any fit")
out.append(f"random English-frequency letters at the 9 forced positions: {hit}/{N} = {hit/N:.4%} admit any census "
           f"female-first(+initial)+surname fit; {hit_fl}/{N} = {hit_fl/N:.4%} a plain first+surname fit")
# control: real names do fit (sanity)
ok = 0; M = 2000
fem12 = [f for f in FEM if 4 <= len(f) <= 8]
for _ in range(M):
    while True:
        f = rng.choice(fem12); l = rng.choice([x for x in LAST[:20000] if len(x) == 11 - len(f)] or ["X"])
        if len(f) + 1 + len(l) == 12: break
    s = f + "Q" + l
    pat = {p: s[p - 1] for p in FIXED}
    ok += bool(fits(pat))
out.append(f"sanity: planted real 'FIRST I LAST' 12-letter names recovered by the matcher: {ok}/{M}")
open(os.path.join(HERE, "..", "results", "chance_fit.txt"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
