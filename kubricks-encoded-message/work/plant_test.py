import sys,random
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/kubricks-encoded-message/work')
import ng, columnar, numpy as np
pt='HAVEORDEREDTWOARMALITERIFLESANDSIXBOXESOFAMMUNITIONSHIPPINGVIALONDONFRIDAYNIGHTXXZXX'[:80]
random.seed(5)
for w,mode in ((7,0),(11,0),(9,1),(13,0)):
    key=list(range(w)); random.shuffle(key)
    f=columnar.perm_rows_to_cols if mode==0 else columnar.perm_cols_to_rows
    inv=f(80,key); ct=['']*80
    for i in range(80): ct[inv[i]]=pt[i]
    ct=''.join(ct)
    s,k,dec=columnar.solve(ct,w,mode,restarts=12,iters=2500)
    print(w,mode,round(s/77,3),dec==pt,round(ng.score(pt)/77,3))
