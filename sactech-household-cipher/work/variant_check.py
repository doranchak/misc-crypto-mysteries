#!/usr/bin/env python3
"""Robustness check for uniqueness.py: treat the line-1 forms as separate
symbols (tall S 'xi' in PASSPORT, barred U in USA, phi P) that may or may not
share a letter with the short forms.  Prints solution counts and the top few."""
import sys, json
sys.path.insert(0, '.')
import uniqueness as U
U.WORDS = [
    ['P1', 'A', 'S1', 'S1', 'P1', 'O', 'R', 'T'], ['U1', 'S', 'A'],
    ['L', 'X3'], ['L', 'E', 'P2', 'T', 'O'], ['L', 'E', 'V', 'E', 'L', 'S'],
    ['G', 'E', 'T'], ['L', 'A', 'P2', 'T', 'O', 'P2'], ['I', 'N', 'S', 'U', 'R', 'A', 'N', 'C', 'E'],
]
PAIRS = [{'P1', 'P2'}, {'S1', 'S'}, {'U1', 'U'}]
# monkey-patch the sharing rule: any variant pair may share a letter
orig = U.solve
def solve(wf, skip=(), allow_p_share=True, limit=2000000):
    import math
    total = sum(wf.values())
    slots = [i for i in range(len(U.WORDS)) if i not in skip]
    cands = {i: [(w, math.log10(wf[w] / total)) for w in wf if len(w) == len(U.WORDS[i]) and U.pattern_ok(w, U.WORDS[i])] for i in slots}
    order = sorted(slots, key=lambda i: len(cands[i]))
    sols = []
    def rec(k, m, inv, sc, ch):
        if k == len(order):
            sols.append((sc, dict(ch))); return
        i = order[k]; syms = U.WORDS[i]
        for w, lp in cands[i]:
            new = []; ok = True
            for c, s in zip(w, syms):
                if s in m:
                    if m[s] != c: ok = False; break
                else:
                    if any(o != s and {o, s} not in PAIRS for o in inv.get(c, ())): ok = False; break
                    new.append((s, c))
            if not ok: continue
            added = []
            for s, c in new:
                if s not in m:
                    m[s] = c; inv.setdefault(c, set()).add(s); added.append(s)
            ch[i] = w
            rec(k + 1, m, inv, sc + lp, ch)
            del ch[i]
            for s in added:
                inv[m[s]].discard(s); del m[s]
    rec(0, {}, {}, 0.0, {})
    sols.sort(key=lambda t: -t[0])
    return cands, sols
res = {}
for minfreq in (1000, 100):
    wf = U.load(minfreq)
    cands, sols = solve(wf, skip=(2, 3))
    distinct = sorted({' '.join(ch[i] for i in sorted(ch) if i != 5) for sc, ch in sols})
    print(minfreq, 'solutions', len(sols), 'distinct ignoring the G word:', len(distinct))
    for d in distinct[:10]: print('   ', d)
    res[f'minfreq{minfreq}'] = dict(n_solutions=len(sols), distinct_without_G=distinct)
json.dump(res, open('variant_check.json', 'w'), indent=1)
