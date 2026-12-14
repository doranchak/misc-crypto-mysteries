# Decode the token transcription to plaintext, then re-encode the plaintext with a greedy left-to-right
# ligature rule (longest match first) and confirm it reproduces every glyph token exactly.
base='/Users/doranchak/projects/github/misc-crypto-mysteries/friend-journal-ligature-script/'
DIG=['ing','th','er','or','ee','ar','ch','sh','oi']
def encode(word):
    w=word.lower(); out=[]; i=0
    while i<len(w):
        for d in sorted(DIG,key=len,reverse=True):
            if w.startswith(d,i): out.append(d); i+=len(d); break
        else:
            out.append(w[i].upper()); i+=1
    return out
tr={}; cur=None
for l in open(base+'results/transcription.txt'):
    l=l.strip()
    if not l or l.startswith('#'): continue
    if l.startswith('['): cur=l[1:-1]; tr[cur]=[]; continue
    tr[cur].append(l.split())
ok=bad=0; plain={}
for n in ['kvc6qjwd157i1','8attcdwd157i1']:
    plain[n]=[]
    for toks in tr[n]:
        words=[]; cw=[]
        for t in toks+['_']:
            if t=='_':
                if cw: words.append(cw); cw=[]
            else: cw.append(t)
        line=[]
        for w in words:
            pw=''.join(t.upper() for t in w)
            enc=encode(pw)
            if enc==w: ok+=len(w)
            else: bad+=len(w); print('MISMATCH',pw,w,enc)
            line.append(pw)
        plain[n].append(' '.join(line))
print('glyphs reproduced by greedy ligature rule:',ok,'mismatched:',bad)
open(base+'results/plaintext.txt','w').write(
 'Entry one = gallery image 2 (kvc6qjwd157i1.jpeg)\n'+'\n'.join(plain['kvc6qjwd157i1'])+
 '\n\nEntry two = gallery image 1 (8attcdwd157i1.jpeg)\n'+'\n'.join(plain['8attcdwd157i1'])+'\n')
print(open(base+'results/plaintext.txt').read())
