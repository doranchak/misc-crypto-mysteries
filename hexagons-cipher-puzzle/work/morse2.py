# Morse variant: any-colour run 1/2 = dot/dash, longer run = letter/word gap
import json, itertools
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
vis={(c['r'],c['h']):c['vis'] for c in cells}
rows=sorted(set(r for r,h in col))
grid=[[ (r,h) for h in sorted(h for rr,h in col if rr==r)] for r in rows]
M={'A':'.-','B':'-...','C':'-.-.','D':'-..','E':'.','F':'..-.','G':'--.','H':'....','I':'..','J':'.---','K':'-.-','L':'.-..','M':'--','N':'-.','O':'---','P':'.--.','Q':'--.-','R':'.-.','S':'...','T':'-','U':'..-','V':'...-','W':'.--','X':'-..-','Y':'-.--','Z':'--..'}
R={v:k for k,v in M.items()}
lines={}
for cn,g in {'all':grid,'core':[row[1:] for row in grid[1:-1]],'full':[[c for c in row if vis[c]>=0.99] for row in grid[1:-1]]}.items():
    lines[cn+'row']=g
    mn=min(len(r) for r in g); gg=[r[:mn] for r in g]
    lines[cn+'col']=[[gg[i][j] for i in range(len(gg))] for j in range(mn)]
out=[]
for name,L in lines.items():
  for bous in (0,1):
    LL=[l[::-1] if bous and i%2 else l for i,l in enumerate(L)]
    for rev in (0,1):
      L2=[l[::-1] for l in LL[::-1]] if rev else LL
      for mode in ('s','p'):
        seqs=[[col[c] for l in L2 for c in l]] if mode=='s' else [[col[c] for c in l] for l in L2]
        for dd in (('.','-'),('-','.')):
          for tl in (3,4):
            for tw in (4,5,6,99):
              if tw<=tl: continue
              txt=''
              for s in seqs:
                cur=''
                for k,g in itertools.groupby(s):
                  n=len(list(g))
                  if n<tl: cur+=dd[0] if n==1 else dd[1]
                  else:
                    if cur: txt+=R.get(cur,'?'); cur=''
                    if n>=tw: txt+=' '
                if cur: txt+=R.get(cur,'?')
              t=txt.replace(' ','')
              out.append((t.count('?')/max(len(t),1),name,bous,rev,mode,dd,tl,tw,len(t)))
              if 'ENDL' in t or 'NDLESS' in t: print('HIT',name,bous,rev,mode,dd,tl,tw)
out.sort(); print(out[:5])
for name in ('fullrow','corerow','allrow'):
  L=lines[name]
  for bous in (0,1):
    LL=[l[::-1] if bous and i%2 else l for i,l in enumerate(L)]
    txt=''
    for l in LL:
        cur=''
        for k,g in itertools.groupby(col[c] for c in l):
            n=len(list(g))
            if n<3: cur+='.' if n==1 else '-'
            else:
                if cur: txt+=R.get(cur,'?'); cur=''
                txt+=' '
        if cur: txt+=R.get(cur,'?')
        txt+='|'
    print(name,bous,txt)
