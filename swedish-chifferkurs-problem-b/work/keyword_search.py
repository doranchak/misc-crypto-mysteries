"""Look for a Swedish keyword / phrase whose alphabetical ranks give the recovered column numbers."""
import pickle, sys
d = pickle.load(open(sys.argv[1], "rb"))
AL = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
ORDER = [8, 10, 9, 6, 0, 5, 3, 1, 7, 11, 4, 2]            # columns in reading order
RANK = [ORDER.index(c) + 1 for c in range(12)]             # number written over each column
def make_ok(rank):
    def ok(s, off=0):
        v = [AL.index(c) for c in s]; r = rank[off:off+len(s)]
        for i in range(len(s)):
            for j in range(i+1, len(s)):
                if r[i] < r[j]:
                    if v[i] > v[j]: return False
                elif v[i] >= v[j]: return False
        return True
    return ok
words = [w for w in list(d["words"])[:30000] if 2 <= len(w) <= 12] + ["I", "Å", "Ö"]
for label, rank in (("ranks", RANK), ("reading order", [o+1 for o in ORDER]),
                    ("reversed ranks", [13 - r for r in RANK])):
    ok = make_ok(rank)
    per_off = {o: [w for w in words if o + len(w) <= 12 and ok(w, o)] for o in range(12)}
    hits = []
    def dfs(pref, parts):
        if len(pref) == 12: hits.append(" ".join(parts)); return
        if len(parts) == 4: return
        for w in per_off[len(pref)]:
            if ok(pref + w): dfs(pref + w, parts + [w])
    dfs("", [])
    hits.sort(key=lambda h: -min(d["words"].get(w, 1) for w in h.split()))
    print(label, rank, len(hits), hits[:25])
