G=[l.split() for l in open('grid.txt')]
tests={'odd':lambda d:d%2==1,'lt5':lambda d:d<5,'prime':lambda d:d in(2,3,5,7),'mult3':lambda d:d%3==0,'0/1':lambda d:d in(0,1),'>=7':lambda d:d>=7}
for name,f in tests.items():
    print(name)
    for r in G:
        print(' '+''.join('#' if c!='X' and f(int(c)) else ('?' if c=='X' else '.') for c in r))
for d in range(10):
    print('digit',d)
    for r in G: print(' '+''.join('#' if c==str(d) else '.' for c in r))
