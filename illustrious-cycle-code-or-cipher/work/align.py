import sys
src=[l for l in open(sys.argv[1]).read().splitlines() if l and not l.startswith('#')]
pairs='+=_ -=a A=a V=a D=b L=c B=d C=d Q=d I=e t=e E=e J=e Y=e 7=f 4=g b=h K=h O=i ==i #=i /=i .=i Z=k |=l v=m x=m P=m W=n *=o q=o 9=p R=r S=s H=t T=u X=v U=w y=y'.split()
key={p[0]:p[2] for p in pairs}; key['\\']='g'
for i,l in enumerate(src):
    ws=l.split()
    print('L%d  %s'%(i+1,'  '.join(ws)))
    print('    %s'%'  '.join(''.join(key.get(c,'?') for c in w).ljust(len(w)) for w in ws))
