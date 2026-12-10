import os, sys, re, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dictscore import load_lang
lang=sys.argv[1]; pats=sys.argv[2:]
lex=load_lang(lang, 50000)
for p in pats:
    r=re.compile('^'+p+'$')
    hits=[(w,f) for w,f in lex.items() if r.match(w)]
    hits.sort(key=lambda x:-x[1])
    print(p, len(hits), ' '.join(w for w,f in hits[:40]))
