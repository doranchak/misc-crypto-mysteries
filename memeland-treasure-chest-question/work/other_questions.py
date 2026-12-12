# Q1-Q4 from r/Decoders v22gpg (u/ambrtalia), to characterise the setter's methods
import codecs
q1='jung vf gur gjvggre hfreanzr bs prb enl'
print('Q1 rot13:',codecs.decode(q1,'rot13'))
q2='8-15-23 13-1-14-25 2-9-18-4-19 1-18-5 19-5-5-14 6-12-25-9-14-7 9-14 13-5-13-5-12-1-14-4'
print('Q2 A1Z26:',' '.join(''.join(chr(96+int(n)) for n in w.split('-')) for w in q2.split()))
q3='msnr yqp sfbuapea pe umbraypea pd nrnrzsmf'
p3='name two advisors or investors of memeland'
q4='17-6-9-26 5-21 20-6-9 25-8-8-5-11-5-13-2 1-5-26-20 10-13-20-9 25-8 1-9-1-9-2-13-26-10'
q4l=' '.join(''.join(chr(96+int(n)) for n in w.split('-')) for w in q4.split())
p4='when is the official mint date of memeland'
print('Q4 A1Z26 letters:',q4l)
for name,c,p in [('Q3',q3,p3),('Q4',q4l,p4)]:
    m={}
    ok=True
    for a,b in zip(c.replace(' ',''),p.replace(' ','')):
        if m.setdefault(a,b)!=b: ok=False;print(name,'conflict',a,m[a],b)
    inv={}
    for a,b in m.items():
        if inv.setdefault(b,a)!=a: ok=False;print(name,'inverse conflict',b,inv[b],a)
    print(name,'consistent mono-sub:',ok)
    print('  cipher->plain:',' '.join(f'{a}={m[a]}' for a in sorted(m)))
    print('  plain->cipher:',' '.join(f'{b}={inv[b]}' for b in sorted(inv)))
    sh=[(ord(a)-ord(b))%26 for a,b in zip(c.replace(' ',''),p.replace(' ',''))]
    print('  shifts c-p:',sh)
    print('  plain halves vs cipher halves cross:',all((ord(a)<110)!=(ord(b)<110) for a,b in zip(c.replace(' ',''),p.replace(' ',''))))
