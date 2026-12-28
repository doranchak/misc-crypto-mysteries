"""Compact pronunciation dictionary for the in-page English -> rune encoder: the most frequent lyric words (Genius
lyrics word counts) that are in CMUdict, plus every word of the decoded text. Output results/minidict.json
{word: 'ARPAbet with stress digits on vowels'}. usage: make_minidict.py CMUDICT WORDFREQ N"""
import sys, json, re
cmu = {}
for line in open(sys.argv[1], encoding='latin-1'):
    p = line.split('#')[0].split()
    if p and '(' not in p[0]: cmu[p[0]] = ' '.join(p[1:])
freq = [l.split() for l in open(sys.argv[2])]
freq.sort(key=lambda x: -int(x[1]))
N = int(sys.argv[3]); out = {}
dec = json.load(open('results/decoding.json'))
extra = set(re.sub(r"[^a-z' ]", '', w['word'].lower().replace('(e)', 'e').replace('(is)', 'is').replace('-', ' ')).split()) if False else set()
for w in dec['words']:
    for x in re.sub(r"[^a-z' ]", ' ', w['word'].lower().replace('(e)', 'e').replace('(is)', 'is').replace('-', ' ')).split(): extra.add(x)
for w, n in freq:
    if len(out) >= N: break
    if w in cmu and re.fullmatch(r"[a-z']+", w): out[w] = cmu[w]
for w in extra:
    if w in cmu: out[w] = cmu[w]
out.setdefault('runic', 'R UW1 N IH0 K')  # not in CMUdict
json.dump(out, open('results/minidict.json', 'w'), separators=(',', ':'))
print(len(out))
