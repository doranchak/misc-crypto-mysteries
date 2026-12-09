"""Brute-force search for method 6 ('the arcane method') as max/min of a card feature.

Only prints feature names and hit counts (no junk plaintext).
"""
import sys, itertools
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import decode as D
from fronts import front, letters, checklist_name

D.plan()
T = {r['n']: r for r in D.TWEETS}
EXP = {33: "LGIFAN", 49: "NENINL"}

MORSE = dict(A='.-', B='-...', C='-.-.', D='-..', E='.', F='..-.', G='--.', H='....', I='..', J='.---',
             K='-.-', L='.-..', M='--', N='-.', O='---', P='.--.', Q='--.-', R='.-.', S='...', T='-',
             U='..-', V='...-', W='.--', X='-..-', Y='-.--', Z='--..')
SCR = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", [1,3,3,2,1,4,2,4,1,8,5,1,3,1,1,3,10,1,1,1,1,4,4,8,4,10]))
PHONE = {c: d for d, cs in {2:'ABC',3:'DEF',4:'GHI',5:'JKL',6:'MNO',7:'PQRS',8:'TUV',9:'WXYZ'}.items() for c in cs}
QW = {c: i for i, c in enumerate("QWERTYUIOPASDFGHJKLZXCVBNM")}
ROWQ = {c: r for r, row in enumerate(["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]) for c in row}
DOTTED = set("IJ")
VOW = set("AEIOU")
STROKES = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", [3,2,1,2,4,3,2,3,1,1,3,2,4,3,1,2,2,3,1,2,1,2,4,2,3,3]))
ENC = {c: i+1 for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ")}
FREQ = "ETAOINSHRDLCUMWFGYPBVKJXQZ"
FRANK = {c: i+1 for i, c in enumerate(FREQ)}
CLOSED = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", [1,2,0,1,0,0,0,0,0,0,0,0,0,0,1,1,1,1,0,0,0,0,0,0,0,0]))  # holes
SYMV = set("AHIMOTUVWXY")  # vertical symmetry
SYMH = set("BCDEHIKOX")
STRAIGHT = set("AEFHIKLMNTVWXYZ")

def per_letter(tab):
    return lambda N: [tab[c] for c in N if c in tab]

SYS = {'az': per_letter(ENC), 'scr': per_letter(SCR), 'phone': per_letter(PHONE), 'qw': per_letter(QW),
       'row': per_letter(ROWQ), 'morse_len': lambda N: [len(MORSE[c]) for c in N],
       'morse_dot': lambda N: [MORSE[c].count('.') for c in N], 'morse_dash': lambda N: [MORSE[c].count('-') for c in N],
       'morse_units': lambda N: [sum(1 if s=='.' else 3 for s in MORSE[c]) + len(MORSE[c]) - 1 for c in N],
       'holes': per_letter(CLOSED), 'freq': per_letter(FRANK), 'strokes': per_letter(STROKES),
       'dotted': lambda N: [1 if c in DOTTED else 0 for c in N], 'vow': lambda N: [1 if c in VOW else 0 for c in N],
       'symv': lambda N: [1 if c in SYMV else 0 for c in N], 'symh': lambda N: [1 if c in SYMH else 0 for c in N],
       'straight': lambda N: [1 if c in STRAIGHT else 0 for c in N], 'rev': lambda N: [27-ENC[c] for c in N]}
AGG = {'max': max, 'min': min, 'sum': sum, 'avg': lambda v: sum(v)/len(v) if v else 0, 'first': lambda v: v[0],
       'last': lambda v: v[-1], 'distinct': lambda v: len(set(v)), 'prod_mod26': lambda v: __import__('math').prod(v) % 26 if v else 0,
       'sum_mod26': lambda v: sum(v) % 26, 'sum_mod10': lambda v: sum(v) % 10, 'sum_mod9': lambda v: sum(v) % 9,
       'digroot': lambda v: (sum(v)-1) % 9 + 1 if sum(v) else 0}

def name_variants(y, num):
    f = front(y, num)
    full = checklist_name(y, num)
    out = {'front': letters(f), 'full': letters(full)}
    out['first'] = letters(full.split()[0]) if full.split() else ''
    return out

cases = []
for tn in (33, 49):
    r = T[tn]; txt = r['letters']
    for ci, (a, b) in enumerate(r['ab']):
        chunk = txt[10*ci:10*ci+10]; num = r['base'] + a - 1
        want = EXP[tn][ci]
        ok = {j for j in range(10) if chunk[j] == want}
        cards = [(2006+j, chunk[j], name_variants(2006+j, num)) for j in range(10)]
        cases.append((tn, ci, num, chunk, ok, cards))

def feats(y, ch, nv, j):
    """yield (fname, value)"""
    for vk, N in nv.items():
        if not N: continue
        for sk, sf in SYS.items():
            vals = sf(N)
            if not vals: continue
            for ak, af in AGG.items():
                v = af(vals)
                yield f'{vk}:{sk}:{ak}', v
                # relation with chunk letter
                lv = sf(ch)[0] if sf(ch) else 0
                yield f'{vk}:{sk}:{ak}-L', v - lv
                yield f'{vk}:{sk}:{ak}|absL', abs(v - lv)
                yield f'{vk}:{sk}:{ak}%L', (v % lv) if lv else -1
        yield f'{vk}:len', len(N)
        yield f'{vk}:count_L', N.count(ch)
        yield f'{vk}:pos_L', N.find(ch)
        yield f'{vk}:rpos_L', N[::-1].find(ch)
        yield f'{vk}:len-Lval', len(N) - ENC[ch]
        yield f'{vk}:Lval%len', ENC[ch] % len(N)
        yield f'{vk}:letter_at_Lval', ENC[N[(ENC[ch]-1) % len(N)]]
        yield f'{vk}:letter_at_j', ENC[N[j % len(N)]]
        yield f'{vk}:letter_at_j-L', ENC[N[j % len(N)]] - ENC[ch]
        yield f'{vk}:vowel_count', sum(c in VOW for c in N)
        yield f'{vk}:cons_count', sum(c not in VOW for c in N)
        yield f'{vk}:distinct', len(set(N))
        yield f'{vk}:repeats', len(N) - len(set(N))
        yield f'{vk}:alpha_lt_L', sum(c < ch for c in N)
        yield f'{vk}:alpha_gt_L', sum(c > ch for c in N)
    for sk, sf in SYS.items():
        v = sf(ch)
        if v: yield f'letter:{sk}', v[0]
    yield 'year', y

def unique_ext(vals, ok):
    hits = []
    for mode in ('max', 'min'):
        best = max(vals) if mode == 'max' else min(vals)
        idx = [j for j, v in enumerate(vals) if v == best]
        hits.append((mode, len(idx) == 1 and idx[0] in ok, set(idx) <= ok))
    return hits

# collect
table = {}
for k, (tn, ci, num, chunk, ok, cards) in enumerate(cases):
    for j, (y, ch, nv) in enumerate(cards):
        for fn, v in feats(y, ch, nv, j):
            table.setdefault(fn, [[None]*10 for _ in cases])[k][j] = v

res = []
for fn, rows in table.items():
    if any(v is None for row in rows for v in row):
        continue
    for mode in ('max', 'min'):
        strict = loose = 0
        oddeven = 0
        for (tn, ci, num, chunk, ok, cards), row in zip(cases, rows):
            best = max(row) if mode == 'max' else min(row)
            idx = [j for j, v in enumerate(row) if v == best]
            strict += (len(idx) == 1 and idx[0] in ok)
            loose += bool(set(idx) & ok)
        res.append((strict, loose, fn, mode))
    # odd-one-out: unique value
    s = 0
    for (tn, ci, num, chunk, ok, cards), row in zip(cases, rows):
        from collections import Counter
        c = Counter(row)
        u = [j for j, v in enumerate(row) if c[v] == 1]
        s += (len(u) == 1 and u[0] in ok)
    res.append((s, s, fn, 'unique'))
res.sort(reverse=True)
print(len(table), 'features; best (strict hits of 12, loose, feature, mode):')
for r in res[:25]:
    print(r)
