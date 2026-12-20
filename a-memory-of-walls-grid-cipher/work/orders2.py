# Build ciphertext number files for several reading orders of the OP's 13x23 transcription.
# usage: python3 -I work/orders2.py results/grid_op.json work/
import json,sys,random
rows=json.load(open(sys.argv[1])); outd=sys.argv[2]
norm=lambda t: 'Y' if t=='[Y]' else t
syms=json.load(open('results/symbols.json')); idx={s:i+1 for i,s in enumerate(syms)}
def build(order):
    out=[]
    for i,r in enumerate(rows):          # i = 0-based row, row number = i+1
        rr=[norm(t) for t in r]
        rev = (order=='rl') or (order=='boustro' and i%2==0) or (order=='blocks' and 13<=i<=16)
        if rev: rr=rr[::-1]
        out+=rr
    if order=='rev': out=out[::-1]
    return [t for t in out if t!='B']
for o in ['lr','boustro','rl','rev','blocks']:
    s=[t for t in build(o) if t!='+']
    open(f'{outd}/c_{o}.txt','w').write(' '.join(str(idx[t]) for t in s)+'\n')
# shuffled nulls of the 'blocks' order
s=[t for t in build('blocks') if t!='+']
for k in range(10):
    random.seed(k); z=s[:]; random.shuffle(z)
    open(f'{outd}/null_{k}.txt','w').write(' '.join(str(idx[t]) for t in z)+'\n')
