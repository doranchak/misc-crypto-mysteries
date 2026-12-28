# Morse hypothesis: runs of one colour = dot/dash, runs of the other = gaps
import json, itertools
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
vis={(c['r'],c['h']):c['vis'] for c in cells}
rows=sorted(set(r for r,h in col))
grid=[[ (r,h) for h in sorted(h for rr,h in col if rr==r)] for r in rows]
M={'A':'.-','B':'-...','C':'-.-.','D':'-..','E':'.','F':'..-.','G':'--.','H':'....','I':'..','J':'.---','K':'-.-','L':'.-..','M':'--','N':'-.','O':'---','P':'.--.','Q':'--.-','R':'.-.','S':'...','T':'-','U':'..-','V':'...-','W':'.--','X':'-..-','Y':'-.--','Z':'--..'}
R={v:k for k,v in M.items()}
paths={}
for cn,g in {'all':grid,'core':[row[1:] for row in grid[1:-1]],'full':[[c for c in row if vis[c]>=0.99] for row in grid[1:-1]]}.items():
    paths[cn+'row']=g
    mn=min(len(r) for r in g); gg=[r[:mn] for r in g]
    paths[cn+'col']=[[gg[i][j] for i in range(len(gg))] for j in range(mn)]
best=[]
for name,L in paths.items():
  for bous in (0,1):
    LL=[l[::-1] if bous and i%2 else l for i,l in enumerate(L)]
    for rev in (0,1):
      L2=[l[::-1] for l in LL[::-1]] if rev else LL
      for mode in ('stream','perline'):
        if mode=='stream': seqs=[[col[c] for l in L2 for c in l]]
        else: seqs=[[col[c] for c in l] for l in L2]
        for sig in 'GB':
          for t_dash in (2,3):
            for t_let in (2,3):
              for t_word in (3,4,5,6,7,99):
                if t_word<=t_let: continue
                out=''
                for s in seqs:
                    cur=''
                    for k,g in itertools.groupby(s):
                        n=len(list(g))
                        if k==sig: cur+='.' if n<t_dash else '-'
                        else:
                            if n>=t_let:
                                out+=R.get(cur,'?') if cur else ''; cur=''
                                if n>=t_word: out+=' '
                    if cur: out+=R.get(cur,'?')
                    if mode=='perline': out+='|'
                score=out.count('?')
                if 'ENDLESS' in out.replace(' ','').replace('|','') or 'ENDL' in out.replace(' ','').replace('|',''):
                    print('HIT',name,bous,rev,mode,sig,t_dash,t_let,t_word,out[:80])
                best.append((score/len(out) if out else 9,name,bous,rev,mode,sig,t_dash,t_let,t_word))
best.sort()
for b in best[:5]: print(b)
