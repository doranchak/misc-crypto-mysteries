import json,collections
d=json.load(open('work/data.json'))
U=d['units']
# decipher-order stream
ri={id(u):i for i,u in enumerate(U)}
# page order: per page, columns L->R, top->bottom (reverse of decipher order within each column)
bycol=collections.defaultdict(list)
for i,u in enumerate(U): bycol[(u[0],u[1])].append(i)
L=[]
L.append('# Vick Industries "Vir code" (2013) - transcription in PAGE ORDER')
L.append('# One line per column, as printed: columns left->right, glyphs top->bottom; side-by-side glyphs listed right then left.')
L.append('# Labels: A1..Z1 = letter homophones (letter + rank), p1..p12 = small "pin" nulls, m1..m7 = maze nulls.')
L.append('# To decipher: reverse the whole list (start at the end of page 14), drop p*/m*, read the letters.')
for p in range(1,15):
    L.append(f'\n== Page {p}')
    for c in range(1,9):
        if (p,c) not in bycol: continue
        idx=sorted(bycol[(p,c)],reverse=True)   # decipher order is bottom->top, so reverse it
        L.append(f'col {c}: '+' '.join(U[i][6] for i in idx))
open('transcription_page_order.txt','w').write('\n'.join(L)+'\n')
# decipher order with letters
D=['# Reading (decipherment) order: page 14 -> 1, columns right->left, glyphs bottom->top, left glyph first.',
   '# label=letter ; nulls shown as label=. ; "!" marks the two glyphs that differ from the Declaration (E for F in "train of abuses", stray N at the very end).']
for p in range(14,0,-1):
    D.append(f'\n== Page {p}')
    for c in range(8,0,-1):
        if (p,c) not in bycol: continue
        def show(u):
            if not u[7]: return f'{u[6]}=.'
            L=d['glyphs'][u[6]]['L']
            return f'{u[6]}={L}'+('' if u[9]=='M' else '!')
        D.append(f'col {c}: '+' '.join(show(U[i]) for i in sorted(bycol[(p,c)])))
open('transcription_reading_order.txt','w').write('\n'.join(D)+'\n')
key=collections.defaultdict(list)
for l,g in d['glyphs'].items(): key[g['L'] or ('pin nulls' if g['kind']=='pin' else 'maze nulls')].append((l,g['n']))
K=['# Key: letter -> homophone labels (x count)']
for k in sorted(key,key=lambda k:(len(k)>1,k)):
    K.append(f'{k}: '+' '.join(f'{l}x{n}' for l,n in sorted(key[k],key=lambda x:int(''.join(ch for ch in x[0] if ch.isdigit())))))
open('key.txt','w').write('\n'.join(K)+'\n')
letters=''.join(u[8] if u[8] else '' for u in U if u[7])
print(len(letters))
