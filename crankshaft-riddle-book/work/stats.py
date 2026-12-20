# Basic statistics of the enciphered book body text (pages 3-222, body font 11pt).
import json, sys, collections, re, math
S = json.load(open(sys.argv[1]))
body = []
for s in S:
    if s.get('font') == 'TimesNewRomanPSMT' and s.get('size') == 11.0 and 3 <= s['page'] <= 222:
        body.append(s)
text = "\n".join(s['text'] for s in body)
open(sys.argv[2], 'w').write(text)
letters = [c for c in text if c.isalpha() and c.isascii()]
L = "".join(letters).lower()
n = len(L)
cnt = collections.Counter(L)
ic = sum(v*(v-1) for v in cnt.values())/(n*(n-1))
print("letters", n, "IC", round(ic,5), "x26", round(ic*26,3))
print(" ".join(f"{k}:{v/n*100:.2f}" for k,v in sorted(cnt.items())))
nonascii = collections.Counter(c for c in text if not (c.isascii()))
print("non-ascii", nonascii.most_common())
punct = collections.Counter(c for c in text if c.isascii() and not c.isalnum() and c not in ' \n')
print("punct", punct.most_common())
digits = collections.Counter(c for c in text if c.isdigit()); print("digits", digits)
words = re.findall(r"[A-Za-z]+", text)
print("words", len(words))
wl = collections.Counter(len(w) for w in words); print("wordlen", sorted(wl.items()))
print("top words", collections.Counter(w.lower() for w in words).most_common(40))
one = collections.Counter(w for w in words if len(w)==1); print("1-letter", one.most_common())
