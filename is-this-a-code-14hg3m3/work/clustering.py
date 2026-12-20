# Clustering tests vs shuffled nulls: chart-order neighbours, shape families, consonant/vowel runs, non-stationarity
import sys, os, random, collections, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from variants import variant
seq = variant(pairs=['kk', 'bb', 'ss', 'e'], canon=True)
VOW = 'ㅏㅑㅓㅕㅗㅛㅜㅠㅡㅣ'; CON = 'ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ'
base = {'ㄲ': 'ㄱ', 'ㅃ': 'ㅂ', 'ㅆ': 'ㅅ', 'ㅐ': 'ㅏ', 'ㅒ': 'ㅑ', 'ㅔ': 'ㅓ'}
def pos(g):
    b = base.get(g, g)
    if b in VOW: return ('V', VOW.index(b))
    if b in CON: return ('C', CON.index(b))
    return None
def chart_nb(s):
    n = 0
    for a, b in zip(s, s[1:]):
        pa, pb = pos(a), pos(b)
        if pa and pb and pa[0] == pb[0] and abs(pa[1] - pb[1]) == 1: n += 1
    return n
HOR = set('ㅗㅛㅜㅠ'); VER = set('ㅏㅑㅓㅕㅐㅒㅔ')
def fam(s, F): return sum(1 for a, b in zip(s, s[1:]) if a in F and b in F and a != b)
CONS = set('ㄱㄲㅁㅂㅃㅅㅆㅇㅈㅊㅌㅎ')
def cvsame(s): return sum(1 for a, b in zip(s, s[1:]) if (a in CONS) == (b in CONS))
tests = {'chart-neighbour pairs': chart_nb, 'horizontal-vowel family pairs (ㅗㅛㅜㅠ)': lambda s: fam(s, HOR),
         'vertical-vowel family pairs (ㅏㅑㅓㅕㅐㅒㅔ)': lambda s: fam(s, VER), 'same-class (C-C or V-V) pairs': cvsame}
out = {}
for name, fn in tests.items():
    r = fn(seq); null = []
    for k in range(2000):
        t = list(seq); random.Random(k).shuffle(t); null.append(fn(t))
    m = sum(null) / len(null); sd = (sum((x - m) ** 2 for x in null) / len(null)) ** .5
    p = sum(x >= r for x in null) / len(null)
    out[name] = dict(real=r, null_mean=round(m, 1), null_sd=round(sd, 1), z=round((r - m) / sd, 1), p=p)
    print(f"{name:45s} real {r:4d}  null {m:6.1f} +- {sd:4.1f}  z={(r-m)/sd:5.1f}  p(null>=real)={p}")
# first occurrence position of each symbol
first = {}
for i, g in enumerate(seq): first.setdefault(g, i)
print('first occurrence index (of', len(seq), '):', sorted(first.items(), key=lambda kv: kv[1]))
out['first_occurrence'] = first
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'clustering.json'), 'w'), ensure_ascii=False, indent=1)
