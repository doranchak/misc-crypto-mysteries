"""Sanity check for work/bit_layers_lm.py: plant 13 English letters as 5-bit A0Z25 in a 67-bit layer."""
import os, sys, random, importlib.util
here=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(here,'bit_layers_lm.py')).read().split("random.seed(2)")[0]
g={'__file__':os.path.join(here,'bit_layers_lm.py')}; exec(src,g)
lp,readings=g['lp'],g['readings']
random.seed(9)
msg='MEETMEINTHEWOODS'[:13]
bb=''.join(format(ord(c)-65,'05b') for c in msg)+'10'
best=max(lp(t) for t in readings(bb))
nulls=[max(lp(t) for t in readings(''.join(random.choice('01') for _ in bb))) for _ in range(300)]
m=sum(nulls)/len(nulls); sd=(sum((x-m)**2 for x in nulls)/len(nulls))**.5
print('planted 13-letter message in 67 bits: z = %+.2f'%((best-m)/sd))
