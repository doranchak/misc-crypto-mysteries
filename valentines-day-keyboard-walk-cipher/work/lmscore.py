import numpy as np,sys,re
LM=np.fromfile('lm5.bin',dtype=np.float32)
def score(text):
    t=' '+re.sub('[^A-Z]+',' ',text.upper()).strip()+' '
    ids=[26 if ch==' ' else ord(ch)-65 for ch in t]
    a=b=c=d=26; s=0
    for e in ids:
        s+=LM[(((a*27+b)*27+c)*27+d)*27+e]; a,b,c,d=b,c,d,e
    return s, s/len(ids)
if __name__=='__main__':
    print(score(open(sys.argv[1]).read()))
