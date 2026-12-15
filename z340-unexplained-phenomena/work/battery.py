"""Battery of famous Z340 observations, each measured against three reference distributions:
 (1) pre-solution null: all 340 symbols shuffled;
 (2) solution-conditional null: Zodiac's plaintext, transposition and key fixed, homophones assigned at random
     (each letter's actual symbols permuted among that letter's cells);
 (3) fitted rule model: same, but homophones chosen by the conditional-logit 'row rule' fitted to Z340."""
import numpy as np, os, sys, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
from nulls import CS, perm_symbols, SYMS, SID
from pivots import find_pivots
N = 3000
rng = np.random.default_rng(41)
PRE = np.array([rng.permutation(CS) for _ in range(N)])
COND = perm_symbols(rng, N)
MODEL = np.load(os.path.join(z.HERE, '..', 'results', 'model_sims.npy'))[:N]
PRIMES = np.array([all(n % d for d in range(2, int(n ** .5) + 1)) and n > 1 for n in range(1, 341)])
PLUS, BSYM = SID['+'], SID['B']
def brep(s, p=1):
    c = collections.Counter(zip(s[:-p].tolist(), s[p:].tolist())); return sum(v - 1 for v in c.values() if v > 1)
def mirror(s): return s.reshape(20, 17)[:, ::-1].reshape(-1)
def run17(s):
    L = []; s = s.tolist()
    for i in range(340):
        seen = set(); j = i
        while j < 340 and s[j] not in seen: seen.add(s[j]); j += 1
        L.append(j - i)
    return sum(1 for x in L if x == 17)
def first_repeat(s):
    seen = set()
    for i, x in enumerate(s.tolist()):
        if x in seen: return i + 1
        seen.add(x)
def halves(s): return brep(s[:170]) - brep(s[170:])
def evenodd(s): return brep(s[1::2]) - brep(s[0::2])   # odd 1-based positions = s[0::2]
def ngrep(s, n):
    c = collections.Counter(tuple(s[i:i + n].tolist()) for i in range(340 - n + 1)); return sum(v - 1 for v in c.values() if v > 1)
def absent_band(s):
    inb = np.zeros(340, bool); inb[6 * 17:14 * 17] = True
    return sum(1 for x in np.unique(s) if (s == x).sum() >= 2 and not (inb & (s == x)).any())
def same_row_dups(s): return sum(17 - len(set(s[r * 17:(r + 1) * 17].tolist())) for r in range(20))
def ioc(s):
    c = np.bincount(s, minlength=63); return float((c * (c - 1)).sum() / (340 * 339))
STATS = {
 'period-1 bigram repeats': lambda s: brep(s, 1),
 'period-19 bigram repeats': lambda s: brep(s, 19),
 'mirrored period-15 bigram repeats': lambda s: brep(mirror(s), 15),
 'period-39 bigram repeats': lambda s: brep(s, 39),
 'Kasiski doublets at shift 78': lambda s: int((s[:-78] == s[78:]).sum()),
 'repeated trigrams': lambda s: ngrep(s, 3),
 'rows with no repeated symbol': lambda s: sum(len(set(s[r * 17:(r + 1) * 17].tolist())) == 17 for r in range(20)),
 'within-row duplicate symbols': same_row_dups,
 'starts whose longest non-repeating run is exactly 17': run17,
 'position of first repeated symbol': first_repeat,
 'bigram repeats: top half minus bottom half': halves,
 'bigram repeats: even positions minus odd positions': evenodd,
 "'+' symbols on prime positions": lambda s: int(((s == PLUS) & PRIMES).sum()),
 "'B' symbols on prime positions": lambda s: int(((s == BSYM) & PRIMES).sum()),
 'pivots (arms of 3)': lambda s: len(find_pivots(s.tolist())),
 'symbols (n>=2) absent from rows 7-14': absent_band,
 'index of coincidence': ioc,
}
res = {}
for name, f in STATS.items():
    obs = f(CS)
    row = dict(obs=obs)
    for lab, arr in (('pre', PRE), ('cond', COND), ('model', MODEL)):
        v = np.array([f(arr[i]) for i in range(N if name not in ('pivots (arms of 3)', 'starts whose longest non-repeating run is exactly 17') else 1000)], float)
        row[lab] = dict(mean=float(v.mean()), sd=float(v.std()), p_ge=float((v >= obs).mean()), p_le=float((v <= obs).mean()))
    res[name] = row
    print(f"{name:52s} obs={obs if not isinstance(obs, float) else round(obs, 4)} | pre {row['pre']['mean']:.2f} (p>={row['pre']['p_ge']:.4f}, p<={row['pre']['p_le']:.4f}) | cond {row['cond']['mean']:.2f} (p>={row['cond']['p_ge']:.4f}, p<={row['cond']['p_le']:.4f}) | model {row['model']['mean']:.2f} (p>={row['model']['p_ge']:.4f}, p<={row['model']['p_le']:.4f})", flush=True)
json.dump(res, open(os.path.join(z.HERE, '..', 'results', 'battery.json'), 'w'), indent=1)
