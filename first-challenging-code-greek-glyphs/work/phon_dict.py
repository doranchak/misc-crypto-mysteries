"""Pronunciation dictionary from CMUdict + Norvig count_1w word frequencies.
pron key = tuple of phoneme symbols; value = (log10 P(word), word).
Normalisation: stress dropped, except AH0 -> AX (schwa) kept apart from AH (strut).
Variants per pronunciation: ER -> AX R; IH0 -> AX; AH0(AX) -> IH; final unstressed IY0 kept.
Options: merge AA/AO (cot-caught merger)."""
import math, re
def load(cmu_path, cnt_path, maxwords=80000, merge_aa_ao=True, variants=True):
    cnt = {}
    for i, line in enumerate(open(cnt_path)):
        w, c = line.split('\t'); cnt[w] = int(c)
        if i >= 300000: break
    tot = sum(cnt.values())
    rank = {w: i for i, w in enumerate(cnt)}
    D = {}
    for line in open(cmu_path):
        line = line.split('#')[0].strip()
        if not line: continue
        parts = line.split()
        w = re.sub(r'\(\d+\)$', '', parts[0])
        if w not in cnt or rank[w] >= maxwords: continue
        lp = math.log10(cnt[w] / tot)
        base = []
        for ph in parts[1:]:
            st = ph[-1] if ph[-1].isdigit() else ''
            p = ph.rstrip('012')
            if p == 'AH' and st == '0': p = 'AX'
            if p == 'IH' and st == '0': p = 'IH0'
            if merge_aa_ao and p == 'AO': p = 'AA'
            base.append(p)
        forms = {tuple('IH' if p == 'IH0' else p for p in base)}
        if variants:
            more = set()
            for f in list(forms):
                pass
            def expand(seq):
                out = [[]]
                for p in seq:
                    opts = [p]
                    if p == 'ER': opts = ['ER', ('AX', 'R')]
                    elif p == 'IH0': opts = ['IH', 'AX']
                    elif p == 'AX': opts = ['AX', 'IH', 'AH']
                    new = []
                    for o in out:
                        for op in opts:
                            new.append(o + (list(op) if isinstance(op, tuple) else [op]))
                    out = new
                    if len(out) > 64: break
                return [tuple(o) for o in out]
            forms = set(expand(base))
        for f in forms:
            if f not in D or D[f][0] < lp:
                D[f] = (lp, w)
    return D
