import re,sys
sys.path.insert(0,'work'); from ct import CT; from score import qscore
def words(text): return re.findall(r"[A-Za-z0-9][A-Za-z0-9’'\-]*",text)
def slide_letters(text,label='',top=3,alnum=False):
    L=[c for c in text if (c.isalnum() if alnum else c.isalpha())]
    res=[]
    for off in range(0,len(L)-max(CT)+1):
        p=''.join(L[off+n-1].upper() for n in CT); res.append((qscore(p),off,''.join(L[off:off+12]),p))
    res.sort(reverse=True)
    print(label,'letters',len(L),'best',[(round(s,2),o,ww) for s,o,ww,p in res[:top]])
    return res
if __name__=='__main__':
    for f in sys.argv[1:]: slide_letters(open(f,encoding='utf-8',errors='replace').read(),f.split('/')[-1])
