"""Decode the Utah Treasure Hunt 2022 'clue 2' numbers and record the tests that failed.
Key: the first paragraph of Kodiak Cakes' ESG page (Ceros embed, version 628260e14825c),
counted LETTER by letter starting with the 'O' of 'One' as 1."""
import json,re,sys,csv
sys.path.insert(0,'work'); from ct import CT; from score import qscore
text=open('results/kodiak_esg_text.txt').read()
para1=text.split('\n')[0]
L=[c for c in para1 if c.isalpha()]
plain=''.join(L[n-1] for n in CT).upper()
fixed=list(CT); fixed[13]=114
plain_fixed=''.join(L[n-1] for n in fixed).upper()
res={'key_paragraph':para1,'key_letters':len(L),'numbers':CT,'decoded_raw':plain,'decoded_fixed':plain_fixed,
     'reading':'THE BRIDGE BETWEEN WHERE NORTH AND SOUTH DEUEL','slip':{'index':14,'given':115,'letter_given':L[114],'intended':114,'letter_intended':L[113]},
     'quadgram_score_raw':round(qscore(plain),3),'quadgram_score_fixed':round(qscore(plain_fixed),3)}
with open('results/mapping.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['k','number','key_letter','context'])
    for i,n in enumerate(CT,1):
        w.writerow([i,n,L[n-1],''.join(L[max(0,n-4):n-1]).lower()+'['+L[n-1]+']'+''.join(L[n:n+3]).lower()])
# dead ends: other candidate key texts, word and letter counting, all start offsets
S='src/sponsor_pages_text/'  # text extracted from Wayback captures (see index.html for dates)
cands={'Declaration of Independence (Gutenberg)':'../(unresolved)/beale-ciphers/data/doi_standard_gutenberg.txt'}
for k,f in [('Kodiak Our Story page (2022-08-13)','story.txt'),('Kodiak Our Mission page (2022-08-17)','mission.txt'),('Kodiak Conservation page (2022-08-17)','conservation.txt'),('Kodiak home page (2022-08-13)','home.txt'),('Element United home (2022-08-23)','element.txt'),('Poly Platform home (2022-09-10)','poly.txt')]:
    cands[k]=S+f
cands['Kodiak ESG page, all text (this key)']='results/kodiak_esg_text.txt'
def words(t): return re.findall(r"[A-Za-z0-9][A-Za-z0-9’'\-]*",t)
dead=[]
for name,f in cands.items():
    try: t=open(f,encoding='utf-8',errors='replace').read()
    except FileNotFoundError: continue
    W=words(t); LL=[c for c in t if c.isalpha()]
    bw=max(((qscore(''.join(W[o+n-1][0] for n in CT)),o) for o in range(len(W)-max(CT)+1)),default=(None,None))
    bl=max(((qscore(''.join(LL[o+n-1] for n in CT)),o) for o in range(len(LL)-max(CT)+1)),default=(None,None))
    dead.append({'text':name,'words':len(W),'letters':len(LL),'best_word_mode':[round(bw[0],2),bw[1]],'best_letter_mode':[round(bl[0],2),bl[1]],
                 'letter_mode_at_One':round(qscore(''.join(LL[n-1] for n in CT)),2) if 'ESG' in name else None})
res['tests']=dead
json.dump(res,open('results/solution.json','w'),indent=1,ensure_ascii=False)
open('results/plaintext.txt','w').write(plain+'\n'+plain_fixed+'\nTHE BRIDGE BETWEEN WHERE NORTH AND SOUTH DEUEL\n')
print(plain,res['quadgram_score_raw']); print(plain_fixed,res['quadgram_score_fixed'])
for d in dead: print(d)
