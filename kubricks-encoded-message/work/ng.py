"""Quadgram scorer (English, colossus quadgram counts). Digits/other chars -> floor."""
import math, numpy as np
QF='/Users/doranchak/projects/github/colossus/ngram_data/english/english_quadgrams.txt'
CT_GROUPS='SGOAF HENNO MLEEA THEII SNFNA OLTNN CCRTF AIRRL RVNXY IRS6Y SUTOV AAR7Z AIUXZ RDIOX VE8XZ HSNXX'
CT=CT_GROUPS.replace(' ','')
CT_COLL=CT[:-5]+'HNYXX'   # collation (check) copy ends HNYXX
_t=None
def table():
    global _t
    if _t is not None: return _t
    a=np.zeros(27**4,dtype=np.float32); tot=0; rows=[]
    for line in open(QF):
        g,c=line.split(); c=int(c); tot+=c; rows.append((g,c))
    floor=math.log10(0.01/tot)
    a[:]=floor
    for g,c in rows:
        i=0
        for ch in g: i=i*27+ord(ch)-65
        a[i]=math.log10(c/tot)
    # any gram containing index 26 (non-letter) stays floor
    _t=(a,floor); return _t
def enc(s):
    return np.array([ord(c)-65 if 'A'<=c<='Z' else 26 for c in s],dtype=np.int64)
def score_idx(x):
    a,_=table()
    i=((x[:-3]*27+x[1:-2])*27+x[2:-1])*27+x[3:]
    return float(a[i].sum())
def score(s): return score_idx(enc(s))
