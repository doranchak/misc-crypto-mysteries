import sys, numpy as np
sys.path.insert(0, sys.argv[1]); import lm
txt = open(sys.argv[2], encoding='latin-1').read()
for extra in sys.argv[4:]: txt += ' ' + open(extra, encoding='utf-8', errors='ignore').read()
l4,l3,l2,l1 = lm.build(txt)
np.concatenate([l4.ravel(), l3.ravel(), l2.ravel(), l1.ravel()]).astype(np.float32).tofile(sys.argv[3])
