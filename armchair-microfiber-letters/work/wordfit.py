# Which dictionary words fit the traced glyph sequence, if each glyph may stand for any of its look-alike letters?
# Prints counts and the most frequent fits only (dictionary words).
import sys, re, json, unicodedata
wl = sys.argv[1]; out = sys.argv[2]
def strip(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn').replace('ς','σ')
def load(fn, n=50000):
    ws = []
    for line in open(fn, encoding='utf-8'):
        p = line.split()
        if len(p) >= 2 and p[0].isalpha(): ws.append((strip(p[0]), int(p[1])))
    return ws[:n]
LAT = [('c','[ceo]'),('a','[aodq]'),('v','(?:v|u|w|b|y|r)'),('L1','(?:a|l|f|h|b|d|t|j|i)'),
       ('P','(?:n|m|u|ll|ii|h|r|ri|n)'),('L2','(?:a|n|u|v|ll|l|o|r)'),('Y','(?:y|l|v|f|t|i)'),
       ('K','(?:k|e|le|ll|l|r|x|h)'),('r','(?:r|i|l|v|t)'),('o','[oeac]')]
GRK = [('c','[σεο]'),('a','[αοδ]'),('v','[νυγ]'),('L1','[λαδι]'),('P','(?:π|η|μ|ν|ιι|λλ)'),('L2','[λαδν]'),
       ('Y','[υγψλ]'),('K','(?:κ|χ|ε|λ|ρ|ν)'),('r','[ρτγι]'),('o','[οσωθ]')]
def pat(slots, order, optional_first=0):
    parts = [slots[i][1] for i in order]
    for k in range(optional_first): parts[k] = '(?:' + parts[k] + ')?'
    return ''.join(parts)
full = list(range(10)); vis = list(range(3,10))
mir = list(reversed(full))  # mirror image: read right-to-left, same look-alike sets (approximation)
lists = {'Spanish (es_50k)': ('es_50k.txt', LAT), 'Portuguese (pt_50k)': ('pt_50k.txt', LAT),
         'English (count_1w top 50k)': ('en_count_1w_top50k.txt', LAT), 'Greek (el_50k, accents stripped)': ('el_50k.txt', GRK)}
res = {}
for name, (fn, slots) in lists.items():
    ws = load(wl + '/' + fn)
    tests = {
      'whole sequence c a v Λ Π Λ Y K r o (first 3 optional)': '^' + pat(slots, full, 3) + '$',
      'right half Λ Π Λ Y K r o as a whole word': '^' + pat(slots, vis) + '$',
      'right half Λ Π Λ Y K r o as the END of a longer word': '^.{1,6}' + pat(slots, vis) + '$',
      'mirror order o r K Y Λ Π Λ v a c (last 3 optional)': '^' + ''.join([slots[i][1] for i in mir][:7]) + ''.join('(?:'+slots[i][1]+')?' for i in mir[7:]) + '$',
    }
    res[name] = {}
    for t, p in tests.items():
        rx = re.compile(p)
        hits = [(w, c) for w, c in ws if rx.match(w)]
        res[name][t] = {'regex': p, 'n_hits': len(hits), 'hits': hits}
        print(f'{name:34s} | {t:58s} | {len(hits):4d} | ' + ', '.join(w for w, _ in hits[:8]))
json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1)
