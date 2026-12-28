import sys; sys.path.insert(0,'.'); import lm
C=open('../src/ciphertext.txt').read().split('II.')[1].strip()
P1C='MVSFBMGYFBUGTZLSRMBSCBTPOGICVFFOCPPGSEVCTYBTUBMVATGLP'
P1P='HEISTHRUSTFROMLIGHTINTODARKNESSANDDRIVENOUTOFTHEWORLD'
def num(s): return [ord(x)-65 for x in s]
def txt(a): return ''.join(chr(x%26+65) for x in a)
def dec(c,k,mode):
    c=num(c);k=num(k);out=[]
    for i,x in enumerate(c):
        y=k[i%len(k)]
        out.append((x-y) if mode=='vig' else (y-x) if mode=='beau' else (x+y))
    return txt(out)
def autokey(c,primer,mode):
    c=num(c);k=num(primer);out=[]
    for i,x in enumerate(c):
        y=k[i]
        p=(x-y)%26 if mode=='vig' else (y-x)%26 if mode=='beau' else (x+y)%26
        out.append(p); k.append(p)
    return txt(out)
def autokeyc(c,primer,mode):  # ciphertext autokey
    cn=num(c);k=num(primer)+cn;out=[]
    for i,x in enumerate(cn):
        y=k[i]
        out.append((x-y)%26 if mode=='vig' else (y-x)%26 if mode=='beau' else (x+y)%26)
    return txt(out)
keys=['JOB','LIGHT','DARKNESS','LIGHTDARKNESS','DARKNESSLIGHT','THRUST','WORLD','DRIVEN','JOBEIGHTEENEIGHTEEN','EIGHTEEN','JOBEIGHTEEN',
'LIGHTINTODARKNESS','THRUSTFROMLIGHT','DRIVENOUTOFTHEWORLD','HEISTHRUST',P1P,P1C,P1P[::-1],P1C[::-1],'JOBXVIIIXVIII','R','S','ESV','BIBLE','GOD','SATAN','UZ','DARK','NIGHT','TENEBRAE']
if __name__=='__main__':
  res=[]
  for k in keys:
      for m in ('vig','beau','var'):
          for f,name in ((dec,'rep'),(autokey,'autoP'),(autokeyc,'autoC')):
              p=f(C,k,m); res.append((lm.score(p),k[:25],m,name,p[:40]))
  res.sort(reverse=True)
  for r in res[:15]: print(round(r[0],3),r[1:4])
