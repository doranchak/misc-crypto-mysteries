import sys; sys.path.insert(0,'/private/tmp/claude-501/s/845569979731/scratchpad/work')
exec(open('sections.py').read().split('out=[]')[0])
for (a,b) in [(0,13),(13,26)]:
    sub=G[:,a:b]; H,W=sub.shape
    t=to_int(sub.ravel()); P,names=perms_for(H,W)
    sc=scores(t[P]); o=np.argsort(-sc)
    for j in o[:5]: print(a,b,round(float(sc[j]),3),names[j],''.join(sub.ravel()[P[j]])[:70])
# also halves as consecutive 143-letter blocks
CTs=''.join(G.ravel())
for h in (0,1):
    s=CTs[h*143:(h+1)*143]
    for (H,W) in [(11,13),(13,11)]:
        t=to_int(list(s)); P,names=perms_for(H,W)
        sc=scores(t[P]); o=np.argsort(-sc)
        for j in o[:3]: print('lin',h,H,W,round(float(sc[j]),3),names[j],''.join(np.array(list(s))[P[j]])[:70])
