import sys,random
random.seed(int(sys.argv[3])); a=open(sys.argv[1]).read().split(); random.shuffle(a); open(sys.argv[2],'w').write(' '.join(a)+'\n')
