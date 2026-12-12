"""Cross-check the API digits against a locally computed pi (Chudnovsky, pi_digits.py) and
test whether each token's position is the FIRST occurrence of its digit string in pi
(i.e. the encoder used a pi-search tool).  usage: verify_local.py <pi digits file>"""
import sys, os, json
here=os.path.dirname(os.path.abspath(__file__))
d=open(sys.argv[1]).read().strip(); N=len(d)
out=[f'local pi digits: {N:,} (after the decimal point)']
seen=set()
for line in open(os.path.join(here,'../results/pi_digits.tsv')):
    t,r,ctx=line.rstrip('\n').split('\t')
    if t in seen: continue
    seen.add(t)
    x,n=map(int,t.split('+')); s=json.loads(r)['content']
    if x+n<=N:
        local=d[x-1:x+n]
        ok='match' if local==s else 'MISMATCH'
        f1=d.find(s)+1
        msg=f'{t:14s} API={s:10s} local={local:10s} {ok}; first at {f1:,}' + (' = x (FIRST)' if f1==x else ' (NOT first)')
        if t=='167+3':
            f2=d.find('01')+1
            msg+=f'; "01" first at {f2:,}'
    else:
        # first occurrence can only be checked as "not earlier than N"
        f1=d.find(s)+1
        msg=f'{t:14s} API={s:10s} beyond local range; '+('not in first %s digits (consistent)'%f'{N:,}' if f1==0 else f'found earlier at {f1:,} (NOT first)')
    out.append(msg)
open(os.path.join(here,'../results/verify_local.txt'),'w').write('\n'.join(out)+'\n')
print('\n'.join(out))
