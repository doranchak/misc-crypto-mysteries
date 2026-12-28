import sys, numpy as np
sys.path.insert(0, sys.argv[1]); import lm
txt = open(sys.argv[2], encoding='latin-1').read()
l4,l3,l2,l1 = lm.build(txt)
np.save(sys.argv[3], l4)
