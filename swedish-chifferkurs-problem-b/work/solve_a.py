"""Problem A: monoalphabetic substitution, SA with Swedish quadgrams + word bonus."""
import pickle, random, math, re, sys
from cipher import A_TEXT
d = pickle.load(open(sys.argv[1], "rb"))
Q, qf = d["tables"][4]
WORDS = d["words"]
ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
words = re.findall(r"[A-ZÅÄÖ]+", A_TEXT)
ct = " ".join(words)
cletters = sorted(set("".join(words)))
def dec(key, s): return "".join(key.get(c, c) for c in s)
def score(key):
    p = dec(key, ct)
    s = 0
    for w in p.split():
        ww = "#" + w + "#"
        # quadgrams within words only (word-aware)
        for i in range(len(w)-3): s += Q.get(w[i:i+4], qf)
        if w in WORDS: s += 2.0 + 0.4*len(w)
    return s
best_all = None
for restart in range(int(sys.argv[2]) if len(sys.argv) > 2 else 30):
    plain = random.sample(ALPHA, len(cletters))
    key = dict(zip(cletters, plain))
    cur = score(key); best = (cur, dict(key))
    T = 4.0
    for it in range(40000):
        k2 = dict(key)
        a = random.choice(cletters)
        if random.random() < 0.5:
            b = random.choice(cletters); k2[a], k2[b] = k2[b], k2[a]
        else:
            used = set(k2.values()); free = [x for x in ALPHA if x not in used]
            k2[a] = random.choice(free)
        s = score(k2)
        if s > cur or random.random() < math.exp((s-cur)/T):
            key, cur = k2, s
            if cur > best[0]: best = (cur, dict(key))
        T = max(0.2, T*0.9998)
    if best_all is None or best[0] > best_all[0]: best_all = best
    print(round(best[0],1), dec(best[1], ct), flush=True)
print("BEST", round(best_all[0],1), dec(best_all[1], ct))
print("KEY", "".join(cletters), "".join(best_all[1][c] for c in cletters))
