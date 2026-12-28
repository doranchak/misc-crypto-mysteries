# Dump posts + SSR comments of the r/utahtreasurehunt threads fetched from the Wayback Machine.
import sys,json,re,glob,os
S=sys.argv[1]; sys.path.insert(0,S)
from nrcomments import parse
out=[]
for f in sorted(glob.glob(S+'/uthr/*.html')):
    tid=os.path.basename(f).split('.')[0].split('_')[0]
    s=open(f,encoding='utf-8',errors='replace').read()
    m=re.search(r'window\.___r = (\{.*?\});\s*</script>',s,re.S)
    post=None
    if m:
        d=json.loads(m.group(1)); p=d.get('posts',{}).get('models',{}).get('t3_'+tid)
        if p:
            med=p.get('media') or {}
            txt=''
            if med.get('type')=='rtjson':
                txt=' '.join(x.get('t','') for par in med['richtextContent']['document'] for x in par.get('c',[]) if isinstance(x,dict))
            elif med.get('type')=='image': txt='[image] '+med.get('content','')
            post={'id':tid,'author':p.get('author'),'created_ms':p.get('created'),'title':p.get('title'),'text':txt,'url':p.get('permalink')}
    if not post: continue
    cs=[c for c in parse(f)]
    out.append({'post':post,'comments':cs,'wayback_capture':True})
json.dump(out,open('src/r_utahtreasurehunt/threads_2022-08.json','w'),indent=1,ensure_ascii=False)
print(len(out),sum(len(t['comments']) for t in out))
