import re,sys
sys.path.insert(0,'work'); from ct import CT; from score import qscore
def words(text): return re.findall(r"[A-Za-z0-9][A-Za-z0-9’'\-]*",text)
def slide(text,label='',top=3):
    w=words(text); res=[]
    for off in range(0,len(w)-max(CT)+1):
        p=''.join(w[off+n-1][0].upper() for n in CT); res.append((qscore(p),off,w[off],p))
    res.sort(reverse=True)
    print(label,len(w),'words; offsets',len(res),'best',[(round(s,2),o,ww) for s,o,ww,p in res[:top]])
    return res
if __name__=='__main__':
    for f in sys.argv[1:]: slide(open(f,encoding='utf-8',errors='replace').read(),f.split('/')[-1])
