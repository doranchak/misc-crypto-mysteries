import collections, sys
G=[l.split() for l in open('grid.txt')]
flat=[c for r in G for c in r]
print('rows',len(G),'cols',len(G[0]))
print('digit freq',sorted(collections.Counter(flat).items()))
for i,r in enumerate(G):
    rd=[int(x) for x in r if x!='X']
    print(i+1,''.join(r),'sum',sum(rd),'mod10',sum(rd)%10, 'freq',''.join(str(r.count(str(d))) for d in range(10)))
print('col sums')
for j in range(13):
    col=[G[i][j] for i in range(14)]
    cd=[int(x) for x in col if x!='X']
    print(j+1,''.join(col),sum(cd),sum(cd)%10)
