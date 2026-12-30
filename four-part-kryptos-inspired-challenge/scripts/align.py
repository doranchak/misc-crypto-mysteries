import sys; sys.path.insert(0,'.')
from data import *
def align(D,B,maxv=39):
    n,m=len(D),len(B)
    INF=10**9
    # dp[i][j] = min cost having consumed i digits, j bits
    dp=[[INF]*(m+1) for _ in range(n+1)]
    bp=[[None]*(m+1) for _ in range(n+1)]
    dp[0][0]=0
    for i in range(n+1):
        for j in range(m+1):
            c=dp[i][j]
            if c>=INF: continue
            # token of length L
            for L in (1,2):
                if i+L>n: continue
                if L==2:
                    v=int(D[i:i+2])
                    if D[i]=='0' or v>maxv: continue
                f='1' if L==2 else '0'
                # consume a bit
                if j<m:
                    cost=c+(0 if B[j]==f else 1)
                    if cost<dp[i+L][j+1]: dp[i+L][j+1]=cost; bp[i+L][j+1]=(i,j,L,'m')
                # token without bit (bit deletion)
                cost=c+1
                if cost<dp[i+L][j]: dp[i+L][j]=cost; bp[i+L][j]=(i,j,L,'t')
            if j<m:
                cost=c+1
                if cost<dp[i][j+1]: dp[i][j+1]=cost; bp[i][j+1]=(i,j,0,'b')
    # traceback
    i,j=n,m; ops=[]
    while (i,j)!=(0,0):
        pi,pj,L,k=bp[i][j]
        ops.append((pi,pj,L,k)); i,j=pi,pj
    ops.reverse()
    return dp[n][m],ops
if __name__=='__main__':
    D=P1_NUM[1:]; B=P1_BIN
    cost,ops=align(D,B)
    print('cost',cost)
    out=[]
    for pi,pj,L,k in ops:
        tok=D[pi:pi+L] if L else '_'
        bit=B[pj] if k in('m','b') else '_'
        out.append(f'{tok}{"" if k=="m" and ((L==2)==(bit=="1")) else "*"+k+bit}')
    print(' '.join(out))
