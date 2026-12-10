import json,sys
d=json.load(open('cipher.json')); full=d['full']
X=set(".¿ç¡,µ˛qyϕ"); Y=set("•*-ˇ'∆˚˘¥ºπΩÔ∞#?^")
def bit(c): return '0' if c in X else '1' if c in Y else '?'
bs=''.join(bit(c) for c in full)
print('unknown symbols:',set(c for c in full if bit(c)=='?'))
def dec(bs):
    out=[]
    for i in range(0,len(bs)-7,8):
        v=int(bs[i:i+8],2); out.append(v)
    return out
def show(vals):
    return ''.join(chr(v) if 32<=v<127 else ('\\r' if v==13 else '\\n' if v==10 else f'<{v:02x}>') for v in vals)
v=dec(bs)
good=lambda x: 32<=x<127 or x in (10,13)
first_bad=next(i for i,x in enumerate(v) if not good(x))
print('first bad byte',first_bad,show(v[first_bad-10:first_bad+5]))
# try delete each bit in [8*(first_bad-3), 8*(first_bad+1)) and measure run of good bytes after
best=[]
for dp in range(8*(first_bad-4),8*(first_bad+2)):
    v2=dec(bs[:dp]+bs[dp+1:]); run=0
    for x in v2[first_bad-4:]:
        if good(x): run+=1
        else: break
    best.append((run,dp,full[dp]))
best.sort(reverse=True); print(best[:10])
print()
for dp in range(700,724):
    v2=dec(bs[:dp]+bs[dp+1:]); print(dp,repr(full[dp]),show(v2[84:100]))
