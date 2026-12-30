import sys; sys.path.insert(0,'.')
from data import *
def align(D,B,lens,maxv,lead0):
    """lens: {'0':a,'1':b}; token length L determines flag. returns cost, ops"""
    n,m=len(D),len(B)
    INF=10**9
    inv={v:k for k,v in lens.items()}
    dp=[[INF]*(m+1) for _ in range(n+1)]
    bp=[[None]*(m+1) for _ in range(n+1)]
    dp[0][0]=0
    for i in range(n+1):
        for j in range(m+1):
            c=dp[i][j]
            if c>=INF: continue
            for L,f in inv.items():
                if i+L>n: continue
                if L>1:
                    if D[i]=='0' and not lead0: continue
                    if int(D[i:i+L])>maxv: continue
                if j<m:
                    cost=c+(0 if B[j]==f else 1)
                    if cost<dp[i+L][j+1]: dp[i+L][j+1]=cost; bp[i+L][j+1]=(i,j,L,'m')
                cost=c+1
                if cost<dp[i+L][j]: dp[i+L][j]=cost; bp[i+L][j]=(i,j,L,'t')
            if j<m:
                cost=c+1
                if cost<dp[i][j+1]: dp[i][j+1]=cost; bp[i][j+1]=(i,j,0,'b')
    i,j=n,m; ops=[]
    while (i,j)!=(0,0):
        pi,pj,L,k=bp[i][j]; ops.append((pi,pj,L,k)); i,j=pi,pj
    ops.reverse()
    return dp[n][m],ops
if __name__=='__main__':
    import itertools
    for nm,N,B in [('P1',P1_NUM,P1_BIN),('P2',P2_NUM,P2_BIN),('P4',P4_NUM,P4_BIN)]:
        for a,b in [(1,2),(2,1),(1,3),(3,1),(2,3),(3,2)]:
            for maxv,lead0 in [(39,False),(39,True),(99,True),(999,True)]:
                best=min(align(N[off:],B,{'0':a,'1':b},maxv,lead0)[0] for off in (0,1))
                print(nm,(a,b),maxv,lead0,best)
