def vig(text,key,mode='dec',skip_nonalpha=True):
    k=[ord(c)-97 for c in key.lower() if c.isalpha()]
    out=[];i=0
    for ch in text:
        if ch.isalpha():
            base=65 if ch.isupper() else 97
            s=k[i%len(k)]
            if mode=='dec': out.append(chr((ord(ch)-base-s)%26+base))
            elif mode=='enc': out.append(chr((ord(ch)-base+s)%26+base))
            elif mode=='beau': out.append(chr((s-(ord(ch)-base))%26+base))
            i+=1
        else:
            out.append(ch)
            if not skip_nonalpha: i+=1
    return ''.join(out)
