import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dictscore import load_lang
pats = {'2.1':'[ENDMFO][ENDM]','2.3':'[CL][AJ][IR][GP][ENDM]','2.4':'[FO][VZ][ENDM]','3.1':'[CL][AJ][SW]',
'3.2':'[BKCL][ENDM]','3.4':'[ENDM][TX]','3.7':'[SW][ENDM]','3.8':'[CL][AJ][SW][SW][ENDM]',
'4.3':'[ENDMFO][ENDM]','4.4':'[UY][IRHQGP][ENDM]','4.5':'[GP][AJBK][IR]','4.6':'[AJ][ENDM]','4.8':'[IR][ENDM][GP][IR][ENDM][TX][TX][ENDM]','4.9':'[IR][IR][ENDM][ENDM]','1.1':'[VZ][ENDM]','3.9':'[GP][AJBK][IR][ENDM]'}
for l in sys.argv[1].split(','):
    lex = load_lang(l, 50000)
    hit = {}
    for k,p in pats.items():
        r = re.compile('^'+p+'$')
        hs = sorted([w for w in lex if r.match(w)], key=lambda w:-lex[w])
        hit[k] = hs[:4]
    n = sum(1 for v in hit.values() if v)
    print(l, n, ' | '.join(f"{k}:{','.join(v)}" for k,v in hit.items()))
