"""Check published simple-substitution claims against the transcription."""
import sys, os, json, re
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from runner import LM
T = np.fromfile(LM["en"], dtype=np.uint8)
def score(p):
    p = [ord(c) - 65 for c in p]; s = 0
    for i in range(len(p) - 4):
        a, b, c, d, e = p[i:i + 5]; s += int(T[(((a * 26 + b) * 26 + c) * 26 + d) * 26 + e])
    return s / (len(p) - 4)
claims = {
 "Roberts (simple substitution)": "P.S. Now droop beige weeds set in it - pure idiocy - one entire bed! Luigi Ccibunud luv'ngly tuned liuto studo two.",
 "Henderson 2011 (substitution, 2 nulls)": "whY AM I VERY SAD, BELLE. I SAG AS WE SEE ROSES DO. E.E. IS EVER FOND OF U, DORA. I kNOw I PeN ONE I LOVe. All Of My Affection.",
 "Sams 1970 (phonetic)": "STARTS: LARKS! IT'S CHAOTIC, BUT A CLOAK OBSCURES MY NEW LETTERS, A, B BELOW: I OWN THE DARK MAKES E. E. SIGH WHEN YOU ARE TOO LONG GONE.",
 "Packwood 2020 (rearranged)": "A WOMAN IS LIKE CHESS ONE HAS TO MAKE MANY SACRIFICES FOR ITS QUEEN IT IS VICTORY SHE COMMANDS NOT DO BETTER",
}
out = {}
for name, t in claims.items():
    L = re.sub(r"[^A-Za-z]", "", t).upper()
    row = {"letters": len(L), "score": round(score(L), 1)}
    if len(L) == 87:
        for tname, codes in (("user", USER_CODES), ("hauer", HAUER)):
            m = {}
            for c, l in zip(codes, L): m.setdefault(c, set()).add(l)
            inv = {}
            for c, l in zip(codes, L): inv.setdefault(l, set()).add(c)
            row[f"conflicting_symbols_{tname}"] = sum(len(v) > 1 for v in m.values())
            row[f"letters_with_2plus_symbols_{tname}"] = sum(len(v) > 1 for v in inv.values())
            # minimum number of positions to change so the mapping is functional
            bad = 0
            for c in m:
                ls = [l for cc, l in zip(codes, L) if cc == c]
                bad += len(ls) - max(ls.count(x) for x in set(ls))
            row[f"positions_off_{tname}"] = bad
    out[name] = row
    print(name, row)
json.dump(out, open(os.path.join(ROOT, "data", "claims.json"), "w"), indent=1)
