import sys,json,collections
E=json.load(open(sys.argv[1]))
def key(p): return (round(p[0]/4),round(p[1]/4))
for c in range(3):
    adj=collections.defaultdict(set); ed=[e for e in E if e['c']==c]
    for e in ed:
        u,v=key(e['p']),key(e['q']); adj[u].add(v); adj[v].add(u)
    seen=set(); comps=[]
    for s in adj:
        if s in seen: continue
        st=[s]; seen.add(s); vs=[]
        while st:
            u=st.pop(); vs.append(u)
            for w in adj[u]:
                if w not in seen: seen.add(w); st.append(w)
        ne=sum(len(adj[u]) for u in vs)//2
        comps.append(ne)
    print('layer',c,'edges',len(ed),'components',len(comps),sorted(collections.Counter(comps).items()))
