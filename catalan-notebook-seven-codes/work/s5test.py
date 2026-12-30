import pickle,itertools
S=pickle.load(open('ca_stats.pkl','rb'));wc=S['wc']
A='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
en=set(w.strip().upper() for w in open('/usr/share/dict/words') if w.strip().isalpha())
rows=[[5,3,2,1,5,7,7],[8,9,8,8,10,7,5],[11,7,3],[13,9,13,1,2,8,6]]
flat=sum(rows,[])
def show(name,f):
    out=[''.join(f(r,i,j) for j in range(len(r))) for i,r in enumerate(rows)]
    print(name,' '.join(out))
show('A1Z26',lambda r,i,j:A[(r[j]-1)%26])
show('Z1',lambda r,i,j:A[26-r[j]])
show('A0',lambda r,i,j:A[r[j]%26])
# cumulative
for start in range(26):
    out=[]
    for r in rows:
        x=start;w=''
        for c in r:
            x=(x+c)%26; w+=A[x]
        out.append(w)
    print('cum+',start,' '.join(out))
