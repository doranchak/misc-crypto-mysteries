import sys; sys.path.insert(0,'.')
from data import *
def align3(D,B,core='123',skipD=1,skipB=1,mis=1):
    n,m=len(D),len(B); INF=10**9
    dp=[[INF]*(m+1) for _ in range(n+1)]; bp=[[None]*(m+1) for _ in range(n+1)]
    dp[0][0]=0
    for i in range(n+1):
        for j in range(m+1):
            c=dp[i][j]
            if c>=INF: continue
            # single token
            if i<n:
                if j<m:
                    cost=c+(0 if B[j]=='0' else mis)
                    if cost<dp[i+1][j+1]: dp[i+1][j+1]=cost; bp[i+1][j+1]=(i,j,'s1')
                # digit skipped (noise)
                cost=c+skipD
                if cost<dp[i+1][j]: dp[i+1][j]=cost; bp[i+1][j]=(i,j,'dskip')
            if i+1<n and D[i+1] in core:
                if j<m:
                    cost=c+(0 if B[j]=='1' else mis)
                    if cost<dp[i+2][j+1]: dp[i+2][j+1]=cost; bp[i+2][j+1]=(i,j,'s2')
            if j<m:
                cost=c+skipB
                if cost<dp[i][j+1]: dp[i][j+1]=cost; bp[i][j+1]=(i,j,'bskip')
    i,j=n,m; ops=[]
    while (i,j)!=(0,0):
        pi,pj,k=bp[i][j]; ops.append((pi,pj,k)); i,j=pi,pj
    ops.reverse()
    return dp[n][m],ops
def show(D,B,ops):
    out=[]
    for pi,pj,k in ops:
        if k=='s1': out.append(D[pi]+('' if B[pj]=='0' else '*'))
        elif k=='s2': out.append(D[pi:pi+2]+('' if B[pj]=='1' else '*'))
        elif k=='dskip': out.append('<'+D[pi]+'>')
        else: out.append('{'+B[pj]+'}')
    return ' '.join(out)
if __name__=='__main__':
    cost,ops=align3(P1_NUM,P1_BIN)
    print(cost); print(show(P1_NUM,P1_BIN,ops))
