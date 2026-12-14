ct = "QYHMFOWG IIA KCQ QRYIY CXH WS CSPFCWCI OG ZSVF OT MD KKHTO BRH PIXQWQU RNZDGDGSGVZSJISXKHCWVOYTRCIHSGKBSRQSNOSGRFQ"
def vig(ct,key,mode='vig'):
    out=[];i=0
    for ch in ct:
        if ch.isalpha():
            k=ord(key[i%len(key)])-65; c=ord(ch)-65
            if mode=='vig': p=(c-k)%26
            elif mode=='beau': p=(k-c)%26
            else: p=(c+k)%26
            out.append(chr(p+65)); i+=1
        else: out.append(ch)
    return ''.join(out)
for key in ['OKUGOOD','LHRDLLA','OKUGOD','OKAYGOOD']:
    for m in ['vig','beau','var']:
        print(key,m,vig(ct,key,m)[:40])
