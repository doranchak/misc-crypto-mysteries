import sys, re
from seq2 import SEQ2
def jacc(pr, seq=SEQ2):
    n=min(len(pr),len(seq)); P=H=C=0
    for i in range(n):
        for j in range(i+1,n):
            sc=pr[i]==pr[j]; sh=seq[i]==seq[j]; H+=sh; C+=sc; P+=(sc and sh)
    return round(P/(H+C-P),3) if H+C-P else 0, P, H, C, n
def variants(text):
    t=re.sub(r'\s+',' ',text.upper().strip())
    out={}
    # A: all chars incl punctuation, pairs from start
    out['all']=[t[i:i+2] for i in range(0,len(t),2)]
    # B: strip punctuation entirely
    u=re.sub(r"[^A-Z ]",'',t)
    out['nopunct']=[u[i:i+2] for i in range(0,len(u),2)]
    # C: punctuation as separate single glyphs
    toks=[];buf=''
    for ch in t:
        if ch.isalpha() or ch==' ': buf+=ch
        else:
            while buf: toks.append(buf[:2]); buf=buf[2:]
            toks.append(ch)
    while buf: toks.append(buf[:2]); buf=buf[2:]
    out['punct-single']=toks
    return out
if __name__=='__main__':
    for text in sys.stdin.read().strip().split('\n'):
        print(text[:60])
        for k,v in variants(text).items(): print('   ',k,jacc(v))
