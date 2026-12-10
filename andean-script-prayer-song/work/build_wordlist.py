"""Word list for the pattern finder: top of Norvig's count_1w.txt, kept if the word is
in /usr/share/dict/words (web2) or ranks in the top 15,000 (web2 lacks many inflected
forms). Usage: build_wordlist.py count_1w.txt out.js"""
import sys, re
web2 = {w.strip().lower() for w in open('/usr/share/dict/words')}
out = []
for rank, line in enumerate(open(sys.argv[1])):
    w = line.split('\t')[0]
    if not re.fullmatch(r'[a-z]+', w):
        continue
    if len(w) == 1 and w not in ('a', 'i'):
        continue
    if rank < 15000 or w in web2:
        out.append(w.upper())
    if len(out) >= 50000:
        break
open(sys.argv[2], 'w').write('// %d English words, frequency order (Norvig count_1w.txt, filtered by web2), for the pattern finder\nwindow.WORDS="%s";\n' % (len(out), ' '.join(out)))
print(len(out), [w for w in ('HYMN','PENANCE','FACELESS','SORROW','GUILT') if w in out])
