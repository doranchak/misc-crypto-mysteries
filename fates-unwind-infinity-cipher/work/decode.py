import json,sys
d=json.load(open('cipher.json')); full=d['full']
X=set(".¿ç¡,µ˛qyϕ"); Y=set("•*-ˇ'∆˚˘¥ºπΩÔ∞#?^")
DEL=int(sys.argv[1]) if len(sys.argv)>1 else 712
s=full[:DEL]+full[DEL+1:]
bs=''.join('0' if c in X else '1' for c in s)
print('len',len(s),'bits',len(bs),'bytes',len(bs)/8)
vals=[int(bs[i:i+8],2) for i in range(0,len(bs)-7,8)]
txt=''.join(chr(v) if 32<=v<127 or v in (10,13) else f'<{v:02x}>' for v in vals)
print(txt.replace('\r','\\r').replace('\n','\\n\n'))
print('leftover bits',bs[len(vals)*8:])
open('plaintext_raw.txt','w').write(txt)
