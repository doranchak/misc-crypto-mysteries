"""Classic one-step decodings of the whole string; prints only scores."""
import os, base64, binascii, collections, string
here=os.path.dirname(os.path.abspath(__file__)); root=os.path.dirname(here)
s=open(os.path.join(root,'results','ciphertext.txt')).read().strip()
words=set(l.split('\t')[0].upper() for l in open(os.path.join(here,'count_1w_top50k.txt')) if len(l.split('\t')[0])>=4)
def eng(t):
    # share of chars that are letters/space and count of dictionary words (len>=4) found as substrings in the letter stream
    letters=''.join(c for c in t.upper() if c.isalpha())
    hits=sum(1 for i in range(len(letters)) for L in (4,5,6) if letters[i:i+L] in words)
    return round(sum(c.isalpha() or c==' ' for c in t)/len(t),2), hits
print('raw', eng(s))
# 94 shifts of printable ASCII (includes ROT47 = 47)
best=[]
for k in range(94):
    t=''.join(chr(33+(ord(c)-33+k)%94) for c in s)
    best.append((eng(t)[1],k,eng(t)[0]))
best.sort(reverse=True); print('ASCII shifts: top (word-hits, shift, letter-share):', best[:3], ' ROT47:', [b for b in best if b[1]==47])
# Caesar on letters only, 26 shifts
cs=[]
for k in range(26):
    t=''.join(chr((ord(c.upper())-65+k)%26+65) if c.isalpha() else c for c in s)
    cs.append((eng(t)[1],k))
cs.sort(reverse=True); print('Caesar on letters: top word-hits', cs[:3])
# random-control: word hits in random letter strings of same letter count
import random; random.seed(1)
nl=sum(c.isalpha() for c in s)
ctrl=[eng(''.join(random.choice(string.ascii_uppercase) for _ in range(nl)))[1] for _ in range(200)]
print('control word-hits in random letters: mean %.1f max %d'%(sum(ctrl)/len(ctrl),max(ctrl)))
# decoders
for name,fn in [('base64',lambda x: base64.b64decode(x+'='*(-len(x)%4), validate=False)),
                ('ascii85',lambda x: base64.a85decode(x)),('base85',lambda x: base64.b85decode(x))]:
    try:
        out=fn(s); pr=sum(32<=b<127 for b in out)/len(out); print(name,'decoded bytes',len(out),'printable share',round(pr,2))
    except Exception as e: print(name,'fails:',type(e).__name__, str(e)[:60])
# fair control for the ASCII-shift search: same procedure (best of 94 shifts) on shuffled copies of the string
ctrl=[]
for _ in range(60):
    l=list(s); random.shuffle(l); sh=''.join(l)
    ctrl.append(max(eng(''.join(chr(33+(ord(c)-33+k)%94) for c in sh))[1] for k in range(94)))
print('control: best-of-94-shifts word-hits on shuffled string: mean %.1f max %d (observed %d)'%(sum(ctrl)/len(ctrl),max(ctrl),best[0][0]))
# Atbash on letters (case kept)
at=''.join(chr(155-ord(c)) if c.isupper() else chr(219-ord(c)) if c.islower() else c for c in s)
print('Atbash on letters: word-hits', eng(at)[1])
