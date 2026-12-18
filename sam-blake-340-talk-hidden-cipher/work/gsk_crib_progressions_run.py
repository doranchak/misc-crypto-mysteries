import subprocess,random,sys
from cribs import CT
CRIBS="zodiac thezodiac zodiaccase goldenstate goldenstatecill genealogy geneticgenealogy deangelo josephdeangelo sacramento evidence dnaevidence familytree genetic forensic discarded investigators detectives identified coldcase coldcases citrusheights gedmatch database justice envelope envelopes relatives descendants victims steppingstone eastarearapist dnaprofile perseverance intuition".split()
def readings(ct):
    R={'row':ct,'rev':ct[::-1]}
    for H,W in [(11,26),(13,22),(22,13),(26,11)]:
        R[f'col{H}x{W}']=''.join(ct[r*W+c] for c in range(W) for r in range(H))
    return R
random.seed(7)
texts=[('REAL',CT)]
for k in range(3):
    l=list(CT); random.shuffle(l); texts.append((f'null{k}',''.join(l)))
res={}
for tag,t in texts:
    for rn,s in readings(t).items():
        out=subprocess.run(['./prog',s,'2']+CRIBS,capture_output=True,text=True).stdout
        for line in out.splitlines():
            if line.startswith('  EXACT'): print(tag,rn,line.strip(),flush=True); continue
            import re; mm=re.match(r'(\S+)\s+L=\s*(\d+) best\s+(\d+)\s+hits>=\d+: (\d+)',line); w=mm.group(1); best=int(mm.group(3)); p=[0]*6; p[5]=mm.group(4)
            r=res.setdefault((w,tag),[0,0,'']);
            if best>r[0]: r[0]=best; r[2]=rn+' '+line[line.find('['):]
            r[1]+=int(p[5])
print(f"{'crib':18s} L  REAL best/hits>=L-2 | nulls best/hits")
for w in CRIBS:
    r=res[(w,'REAL')]; ns=[res[(w,f'null{k}')] for k in range(3)]
    print(f"{w:18s} {len(w):2d} {r[0]:2d} / {r[1]:5d}  | "+'  '.join(f'{n[0]:2d}/{n[1]:5d}' for n in ns), '  ', r[2] if r[0]>=len(w)-1 else '')
