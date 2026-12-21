import json, sys, collections, unicodedata
d = json.load(open(sys.argv[1]))
txt = [p['selftext'] for p in d['data'] if p['selftext'] != '[removed]'][0]
open('results/ciphertext.txt', 'w').write(txt)
# CP437 glyphs for control codes 1..31
cp437 = '☺☻♥♦♣♠•◘○◙♂♀♪♫☼►◄↕‼¶§▬↨↑↓→←∟↔▲▼'
code = {ch: i+1 for i, ch in enumerate(cp437)}
cnt = collections.Counter(txt)
for ch, n in cnt.most_common():
    print(repr(ch), 'U+%04X' % ord(ch), code.get(ch, '-'), n)
