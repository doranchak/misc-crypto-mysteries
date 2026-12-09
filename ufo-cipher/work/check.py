#!/opt/homebrew/bin/python3.11
"""Verify every cipher word is an exact anagram of its plaintext under KEY; scrambling statistics."""
import sys, json, itertools
sys.path.insert(0,'.')
from solution import KEY, PLAIN
lines=[l.split() for l in open('transcription.txt').read().split('\n') if l.strip()]
bad=0; stats=dict(words=0,identity=0,first=0,last=0,multi=0); perms=[]
for k,(ln,pl) in enumerate(zip(lines,PLAIN)):
    assert len(ln)==len(pl),k
    for w,p in zip(ln,pl):
        dec=''.join(KEY[c] for c in w)
        ok=sorted(dec)==sorted(p)
        if not ok: bad+=1; print('MISMATCH',k,w,dec,p)
        if len(p)>1:
            stats['multi']+=1
            stats['identity']+= dec==p; stats['first']+= dec[0]==p[0]; stats['last']+= dec[-1]==p[-1]
        stats['words']+=1
        print(f'{k:2d} {w:12s} {dec:12s} {p}')
print('mismatches',bad, stats)
# letter counts
from collections import Counter
c=Counter(''.join(KEY[x] for l in lines for w in l for x in w)); print(sorted(c.items(), key=lambda t:-t[1]))
