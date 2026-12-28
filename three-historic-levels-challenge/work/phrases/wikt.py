import json, urllib.request, urllib.parse, sys, time
out=set()
for cat in sys.argv[1:]:
    cont=None
    while True:
        q={'action':'query','list':'categorymembers','cmtitle':'Category:'+cat,'cmlimit':'500','format':'json','cmtype':'page'}
        if cont: q['cmcontinue']=cont
        url='https://en.wiktionary.org/w/api.php?'+urllib.parse.urlencode(q)
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (research script)'})
        d=json.load(urllib.request.urlopen(req))
        for m in d['query']['categorymembers']: out.add(m['title'])
        cont=d.get('continue',{}).get('cmcontinue')
        if not cont: break
        time.sleep(0.5)
    print(cat,len(out),file=sys.stderr)
for t in sorted(out): print(t)
