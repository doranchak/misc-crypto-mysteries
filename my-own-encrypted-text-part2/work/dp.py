import sys
w=open('../sources/arany_lacinak.wiki',encoding='utf-8').read()
body=w[w.index('<poem>')+6:w.index('</poem')].strip('\n')
part=body[body.index('Volt egy ember'):].rstrip()
pb=part.replace('\n','\r\n').encode('utf-8')
ct=open('ct.bin','rb').read()
M16={0x00,0xff,0x01,0xfe,0x06,0xf9,0x0e,0xf1,0x18,0xe7,0x1c,0xe3,0x20,0xdf,0x78,0x87}
def ok(c,p):
    if (c^p) in M16: return True
    if c==0x20 and p in M16: return True
    return False
n,m=len(ct),len(pb)
INF=10**9
D=[[INF]*(m+1) for _ in range(n+1)]; B=[[None]*(m+1) for _ in range(n+1)]
D[0][0]=0
for i in range(n+1):
    for j in range(m+1):
        d=D[i][j]
        if d==INF: continue
        if i<n and j<m:
            cst=0 if ok(ct[i],pb[j]) else 1
            if d+cst<D[i+1][j+1]: D[i+1][j+1]=d+cst; B[i+1][j+1]=(i,j,'M' if cst==0 else 'S')
        if i<n and d+1<D[i+1][j]: D[i+1][j]=d+1; B[i+1][j]=(i,j,'I')   # cipher byte w/o plain
        if j<m and d+1<D[i][j+1]: D[i][j+1]=d+1; B[i][j+1]=(i,j,'D')   # plain byte missing
print('cost',D[n][m])
ops=[]; i,j=n,m
while (i,j)!=(0,0):
    pi,pj,op=B[i][j]; ops.append((pi,pj,op)); i,j=pi,pj
ops.reverse()
for pi,pj,op in ops:
    if op!='M':
        ctx=pb[max(0,pj-12):pj+12].decode('utf-8','replace').replace('\r\n','|')
        print(op,'ct@%d=%s'%(pi,'%02x'%ct[pi] if pi<n else '-'),'pt@%d=%s'%(pj,'%02x'%pb[pj] if pj<m else '-'),repr(ctx))
