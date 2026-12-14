#!/opt/homebrew/bin/python3.11
"""Write psolve data files: real transcription or planted controls.
usage: prep.py real OUT P GROUPS(e.g. 0012) [restart=sent|none]
       prep.py plant OUT P GROUPS seed [restart]"""
import sys, random, re
sys.path.insert(0, '.')
import os
if os.environ.get("TR")=="firstpass": from tr_firstpass import toks
else: from tr import toks
def stream_from_toks(toks):
    out=[]; ws=1; r=0
    for t in toks:
        if t=='|': ws=1; continue
        if t=='||': ws=1; r=0; out.append(('#',0,0)); continue
        out.append((t,ws,r)); ws=0; r+=1
    return out
def write(out_path, items, P, groups, restart):
    # items: list of (sym, ws, rel) with '#' sentence markers
    syms={}; rows=[]; pos=0
    for sym,ws,rel in items:
        if sym=='#':
            if restart=='sent': pos=0
            continue
        k=pos%P; g=int(groups[k]); pos+=1
        if sym not in syms: syms[sym]=len(syms)
        rows.append((syms[sym],g,ws))
    G=max(int(c) for c in groups)+1
    with open(out_path,'w') as f:
        f.write(f"{len(rows)} {G}\n"); [f.write(f"{a} {b} {c}\n") for a,b,c in rows]
mode=sys.argv[1]; out=sys.argv[2]; P=int(sys.argv[3]); groups=sys.argv[4]
if mode=='real':
    restart=sys.argv[5] if len(sys.argv)>5 else 'sent'
    write(out, stream_from_toks(toks), P, groups, restart)
else:
    seed=int(sys.argv[5]); restart=sys.argv[6] if len(sys.argv)>6 else 'sent'
    rnd=random.Random(seed)
    sents=[l.strip() for l in open('plant_sents.txt') if l.strip()]
    # build a ~113-letter, 4-sentence text
    while True:
        pick=rnd.sample(sents,rnd.choice([2,3])); txt=' '.join(pick)
        n=len(re.sub('[^A-Z]','',txt.upper()))
        if 100<=n<=130: break
    items=[]; 
    G=max(int(c) for c in groups)+1
    alph=[rnd.sample(range(1000*g,1000*g+26),26) for g in range(G)]
    pos=0
    for s_ in pick:
        for w in re.sub('[^A-Z ]','',s_.upper()).split():
            for j,ch in enumerate(w):
                g=int(groups[pos%P]); pos+=1
                items.append((f"S{alph[g][ord(ch)-65]}", 1 if j==0 else 0, 0))
        items.append(('#',0,0))
        if restart=='sent': pos=0
    write(out, items, P, groups, restart)
    open(out+'.plain','w').write(' '.join(re.sub('[^A-Z ]','',s_.upper()) for s_ in pick)+'\n')
