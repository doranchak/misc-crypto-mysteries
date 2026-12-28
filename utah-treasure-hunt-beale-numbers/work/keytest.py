import re,sys,json
sys.path.insert(0,'work'); from ct import CT; from score import qscore
def words(text):
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9’'\-]*",text)
def test(name,text,maxoff=60,show=3):
    w=words(text); L=[c for c in text if c.isalpha()]
    res=[]
    for off in range(-5,maxoff):
        if max(CT)-1+off<len(w) and min(CT)-1+off>=0:
            p=''.join(w[n-1+off][0].upper() for n in CT); res.append((qscore(p),'word',off,p))
            p=''.join(w[n-1+off][-1].upper() for n in CT); res.append((qscore(p),'wordlast',off,p))
        if max(CT)-1+off<len(L) and min(CT)-1+off>=0:
            p=''.join(L[n-1+off].upper() for n in CT); res.append((qscore(p),'letter',off,p))
    res.sort(reverse=True)
    print(f'{name}: {len(w)} words; best', [(round(s,2),k,o) for s,k,o,p in res[:show]])
    return res
if __name__=='__main__':
    for f in sys.argv[1:]:
        test(f.split('/')[-1],open(f,encoding='utf-8',errors='replace').read())
