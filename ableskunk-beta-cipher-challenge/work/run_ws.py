import sys; sys.path.insert(0,'.')
from wordshift_viterbi import *
C=open('../src/ciphertext.txt').read().split('II.')[1].strip()
import random
out=open('../results/wordshift_viterbi.txt','w')
for mode in ('vig','beau'):
  for pen in (2.0,3.0,4.0,5.0,6.0):
    sc,sh,dec=viterbi(C,pen=pen,mode=mode)
    nr=len(runs(sh))
    # null: shuffled ciphertext
    l=list(C); random.seed(5); random.shuffle(l)
    scn,_,_=viterbi(''.join(l),pen=pen,mode=mode)
    print(mode,pen,'score',round(sc,1),'null',round(scn,1),'runs',nr, 'per-char',round(sc/len(C),3))
    out.write(f'{mode} pen={pen} score={sc:.1f} null={scn:.1f} runs={nr}\n{dec}\n{runs(sh)}\n\n')
