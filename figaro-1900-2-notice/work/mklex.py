"""Build a French lexicon (accent-stripped, a-z only) with counts from:
fr_50k (OpenSubtitles freq list), 7 Gutenberg French classics, and Müller's deciphered Figaro notices.
usage: python3.11 -I mklex.py <corpus_dir> <mueller_notices.json> <out.tsv>"""
import sys, re, json, unicodedata, collections, glob, os
def norm(t):
    t = t.replace('œ', 'oe').replace('Œ', 'oe').replace('æ', 'ae')
    t = unicodedata.normalize('NFKD', t)
    return ''.join(c for c in t if not unicodedata.combining(c)).lower()
C = collections.Counter()
cd = sys.argv[1]
for line in open(os.path.join(cd, 'fr_50k.txt'), encoding='utf-8'):
    w, n = line.split()
    w = norm(w)
    if re.fullmatch(r'[a-z]+', w): C[w] += int(n) // 1000 + 1
G = collections.Counter()
for f in glob.glob(os.path.join(cd, 'pg*.txt')):
    t = open(f, encoding='utf-8', errors='ignore').read()
    a = t.find('*** START'); b = t.find('*** END')
    if a > 0: t = t[t.find('\n', a)+1: b if b > 0 else None]
    for w in re.findall(r'[a-z]+', norm(t)): G[w] += 1
F = collections.Counter()
for o in json.load(open(sys.argv[2])):
    if not o['solved']: continue
    t = re.sub(r'\[|\]', '', o['text'])
    for w in re.findall(r'[a-z]+', norm(t)): F[w] += 1
allw = set(C) | set(G) | set(F)
with open(sys.argv[3], 'w') as fo:
    for w in sorted(allw):
        fo.write(f'{w}\t{C[w]}\t{G[w]}\t{F[w]}\n')
print(len(allw), len(C), len(G), len(F))
