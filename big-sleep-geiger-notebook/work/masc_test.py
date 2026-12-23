"""Simple-substitution test of the parts that are NOT copied from the table,
with planted English controls of the same lengths and shuffled-letter nulls."""
import sys,os,random,subprocess,re,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from pages import *
S,EN=(sys.argv+["",""])[1:3]; random.seed(3)
sal=" ".join(SALTER_TEXT); sal=" ".join(letters(w) for w in sal.split() if letters(w)); b1=" ".join(STERNWOOD[0])
tg={"salter":sal,"stern1":b1,"both":sal+" "+b1}
txt=re.sub(r"[^A-Z ]+","",open(EN,errors="ignore").read(8000000).upper().replace("\n"," ")); txt=re.sub(" +"," ",txt)
FW={"THE","OF","AND","TO","IN","A","IS","THAT","HE","WAS","IT","FOR","WITH","AS","HIS"}
def ctrl(n):
    while True:
        i=random.randrange(len(txt)-3*n); i=txt.index(" ",i)+1; w=[];m=0
        for x in txt[i:i+3*n].split():
            w.append(x);m+=len(x)
            if m>=n:break
        if sum(x in FW for x in w)/len(w)>=.3 and abs(m-n)<=3: break
    k=list("ABCDEFGHIJKLMNOPQRSTUVWXYZ");random.shuffle(k)
    return " ".join("".join(k[ord(c)-65] for c in x) for x in w)," ".join(w)
def shuf(s):
    l=[c for c in s if c!=" "];random.shuffle(l);it=iter(l);return "".join(c if c==" " else next(it) for c in s)
def run(lines,table,A,mode="masc",R=12,I=40000):
    from concurrent.futures import ThreadPoolExecutor
    inp=[f"{i} {t.replace(' ','_') if A==27 else t.replace(' ','')}" for i,t in lines]; ch=[inp[i::8] for i in range(8)]
    def go(c): return subprocess.run([S+"/masc",S+"/"+table,str(A),mode,str(R),str(I)],input="\n".join(c)+"\n",text=True,capture_output=True).stdout.splitlines()
    out={}
    with ThreadPoolExecutor(8) as ex:
        for ls in ex.map(go,ch):
            for l in ls: i,s,p=l.split(" ",2); out[i]=(float(s),p)
    return out
if __name__=="__main__":
    res={};full=open(H+"/../results/masc_candidates.txt","w")
    for table,A in (("en26.bin",26),("english27.bin",27),("german27.bin",27),("french27.bin",27),("spanish27.bin",27),("italian27.bin",27)):
        for k,t in tg.items():
            n=len(letters(t)); lines=[("real",t),("rev",t[::-1])]+[(f"n{i}",shuf(t)) for i in range(40)]
            truth={}
            if table.startswith("en"):
                for i in range(20):
                    c,p=ctrl(n); lines.append((f"c{i}",c)); truth[f"c{i}"]=p
            o=run(lines,table,A); nul=[v[0] for i,v in o.items() if i[0]=="n"]
            r=dict(table=table,text=k,letters=n,real=o["real"][0],reversed=o["rev"][0],null_mean=round(sum(nul)/40,2),null_max=max(nul))
            if truth:
                acc=[sum(a==b for a,b in zip(o[i][1].replace("_",""),p.replace(" ","")))/len(p.replace(" ","")) for i,p in truth.items()]
                r.update(control_mean=round(sum(o[i][0] for i in truth)/20,2),control_min=min(o[i][0] for i in truth),controls_solved=sum(a>.8 for a in acc))
            full.write(f"{table} {k} real {o['real']} rev {o['rev']}\n"); print(r,flush=True); res[f"{table}:{k}"]=r
    json.dump(res,open(H+"/../results/masc_test.json","w"),indent=1)
