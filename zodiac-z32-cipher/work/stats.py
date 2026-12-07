"""Structural statistics: which key does the Z32 alphabet resemble, and do Zodiac's
solved keys give same-letter treatment to look-alike glyph families?"""
import json, math, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from itertools import combinations
from collections import Counter
from zdata import *

R = random.Random(7)
out = {}

# 1. inventory ------------------------------------------------------------
s408, s340, z = set(K408), set(K340), set(Z32)
union = s408 | s340
known = z & union
only408, only340, shared = s408 - s340, s340 - s408, s408 & s340


def hyper_p_le(k, N, K, n):  # P(X <= k), X ~ Hypergeom(N, K, n)
    return sum(math.comb(K, i) * math.comb(N - K, n - i) for i in range(0, k + 1)) / math.comb(N, n)


out['inventory'] = {
    'union': len(union), 'shared': len(shared), 'only408': sorted(only408), 'only340': sorted(only340),
    'z32_types': len(z), 'z32_known': len(known),
    'z32_shared': sorted(known & shared), 'z32_only340': sorted(known & only340),
    'z32_only408': sorted(known & only408), 'z32_new': sorted(z - union),
    'p_only408_zero': hyper_p_le(0, len(union), len(only408), len(known)),
    'p_only340_le2': hyper_p_le(len(known & only340), len(union), len(only340), len(known)),
    'exp_only408': len(known) * len(only408) / len(union), 'exp_only340': len(known) * len(only340) / len(union),
}

# 2. homophone pairs shared by both keys ------------------------------------
sh = sorted(shared)
pairs = [(a, b) for a, b in combinations(sh, 2) if K408[a] == K408[b] and K340[a] == K340[b]]
null = []
lab = [K340[s] for s in sh]
for _ in range(20000):
    R.shuffle(lab)
    m = dict(zip(sh, lab))
    null.append(sum(1 for a, b in combinations(sh, 2) if K408[a] == K408[b] and m[a] == m[b]))
obs = len(pairs)
out['shared_pairs'] = {
    'pairs': [[a, b, K408[a], K340[a]] for a, b in pairs], 'observed': obs,
    'null_mean': sum(null) / len(null), 'p_ge': sum(1 for x in null if x >= obs) / len(null),
    'in_z32': [[a, b] for a, b in pairs if a in z and b in z],
}

# 3. glyph families ----------------------------------------------------------
fam_res = {}
for name, fam in FAMILY.items():
    row = {}
    for kn, key in (('Z408', K408), ('Z340', K340)):
        members = sorted(fam & set(key))
        if len(members) < 2:
            row[kn] = None; continue
        letters = {m: key[m] for m in members}
        obs = sum(1 for a, b in combinations(members, 2) if key[a] == key[b])
        syms = sorted(key); labs = [key[s] for s in syms]
        cnt = 0; tot = 0; T = 20000
        for _ in range(T):
            R.shuffle(labs)
            m = dict(zip(syms, labs))
            x = sum(1 for a, b in combinations(members, 2) if m[a] == m[b])
            tot += x; cnt += x >= obs
        row[kn] = {'members': {m: letters[m] for m in members}, 'same_pairs': obs,
                   'pairs': len(members) * (len(members) - 1) // 2, 'null_mean': tot / T,
                   'p_ge': cnt / T}
    fam_res[name] = row
out['families'] = fam_res

# 4. letters the two keys give the Z32 ----------------------------------------
out['z32_under_keys'] = {'Z408': letters_of(K408, Z32), 'Z340': letters_of(K340, Z32)}
both = [(i + 1, c, K408.get(c), K340.get(c)) for i, c in enumerate(Z32)]
out['z32_symbol_table'] = both
out['agree'] = [[i, c, a] for i, c, a, b in both if a and a == b]

json.dump(out, open(os.path.join(HERE, 'results', 'stats.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'z32_symbol_table'}, indent=1)[:6000])
