"""Build the language-model files used by the Z32 solver.
- cache/ng5.bin : AZdecrypt 5-gram table (26^5 bytes, one log-score byte per 5-gram)
- cache/dict.txt: WORD<TAB>ln-prob, top English words (Gutenberg+subtitles counts)
                  plus every word Zodiac used in his letters.
"""
import gzip, math, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(HERE, 'cache')
NG = os.path.expanduser('~/projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams/5-grams_english_jarlve_reddit_v1912.gz')
out = os.path.join(C, 'ng5.bin')
if not os.path.exists(out):
    data = gzip.open(NG).read(); assert len(data) == 26**5
    open(out, 'wb').write(data)
# dictionary
SHORT_OK = set('A I AM AN AS AT BE BY DO GO HE IF IN IS IT ME MY NO OF OH OK ON OR SO TO UP US WE'.split())
cnt = {}
for line in open(os.path.join(C, 'wordfreq_top.tsv')):
    w, c = line.split('\t'); w = w.upper(); c = int(c)
    if not re.fullmatch(r'[A-Z]+', w): continue
    if len(w) <= 2 and w not in SHORT_OK: continue
    if len(w) > 16: continue
    cnt[w] = cnt.get(w, 0) + c
# keep top 60k
top = sorted(cnt.items(), key=lambda x: -x[1])[:60000]
total = sum(c for _, c in top)
d = {w: math.log(c / total) for w, c in top}
floor = min(d.values())
zw = set()
for line in open(os.path.join(HERE, '..', 'data', 'zodiac-letter-word-counts.txt')):
    p = line.split()
    if len(p) == 2 and re.fullmatch(r'[a-z]+', p[1]):
        w = p[1].upper()
        if len(w) <= 2 and w not in SHORT_OK: continue
        zw.add(w)
        if w not in d: d[w] = floor
with open(os.path.join(C, 'dict.txt'), 'w') as f:
    for w, lp in sorted(d.items()):
        f.write(f'{w}\t{lp:.4f}\n')
with open(os.path.join(C, 'zodiac_words.txt'), 'w') as f:
    f.write('\n'.join(sorted(zw)))
print(len(d), 'dict words;', len(zw), 'zodiac words; floor', round(floor, 2))
