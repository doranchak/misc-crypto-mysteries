# Check secondary channels in the filler: mid-sentence capitals, single-letter words, punctuation and word-length stats.
import json, sys, re, collections
S = json.load(open(sys.argv[1]))
B = [s for s in S if s.get('size')==11.0 and s.get('font')=='TimesNewRomanPSMT' and 3 <= s['page'] <= 222]
txt = ' '.join(s['text'] for s in B)
txt = re.sub(r'-\s+', '', txt)  # join hyphenated line breaks
toks = re.findall(r"[A-Za-z]+|[.,;:!?–]", txt)
mid = []
prev = '.'
for t in toks:
    if t.isalpha():
        if t[0].isupper() and prev not in '.!?':
            mid.append(t)
        prev = t
    else:
        prev = t
print("mid-sentence capitalised words:", len(mid))
print("initials (first 300):", "".join(w[0] for w in mid[:300]))
c = collections.Counter(w[0] for w in mid); print("initial freq:", sorted(c.items(), key=lambda x: -x[1])[:10])
words = [t for t in toks if t.isalpha()]
print("words:", len(words), "sentences ~", sum(1 for t in toks if t in '.!?'))
print("punct:", collections.Counter(t for t in toks if not t.isalpha()))
wl = collections.Counter(len(w) for w in words); print("word lengths:", sorted(wl.items()))
