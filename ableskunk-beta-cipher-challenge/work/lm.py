"""Quadgram language model from Project Gutenberg texts (corpus in scratch, not committed).
Corpus: Gutenberg #1342, #2701, #84, #98, #1661, #2600, #10 (KJV) from https://www.gutenberg.org/
"""
import os, re, math, pickle, numpy as np
CORP='/private/tmp/claude-501/s/386591563603/scratchpad/corp'
CACHE='/private/tmp/claude-501/s/386591563603/scratchpad/quad.npy'
def letters(t): return re.sub('[^A-Z]','',t.upper())
def build():
    txt=''
    for f in ['pg1342.txt','pg2701.txt','pg84.txt','pg98.txt','pg1661.txt','pg2600.txt','pg10.txt']:
        txt+=letters(open(os.path.join(CORP,f),encoding='utf-8',errors='ignore').read())
    a=np.frombuffer(txt.encode(),dtype=np.uint8)-65
    idx=((a[:-3].astype(np.int64)*26+a[1:-2])*26+a[2:-1])*26+a[3:]
    cnt=np.bincount(idx,minlength=26**4).astype(np.float64)
    q=np.log10((cnt+0.5)/cnt.sum())
    np.save(CACHE,q); return q
def load():
    return np.load(CACHE) if os.path.exists(CACHE) else build()
Q=load()
def score(s):
    a=np.frombuffer(s.encode(),dtype=np.uint8).astype(np.int64)-65
    if len(a)<4: return 0.0
    idx=((a[:-3]*26+a[1:-2])*26+a[2:-1])*26+a[3:]
    return float(Q[idx].sum())/ (len(a)-3)
