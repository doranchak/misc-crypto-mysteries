import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dictscore import load_lang
sh={'S':'v','W':'v','T':'>','X':'>','U':'<','Y':'<','V':'^','Z':'^'}
for l in sys.argv[1].split(','):
    lex=load_lang(l,50000)
    ws=[w for w in lex if 2<=len(w)<=6 and all(c in sh for c in w)]
    ws.sort(key=lambda w:-lex[w])
    print(l, ' '.join(f"{w}({''.join(sh[c] for c in w)})" for w in ws[:60]))
