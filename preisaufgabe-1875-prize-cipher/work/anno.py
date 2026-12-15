import json,subprocess,sys,urllib.parse
def get(url,params):
    q=urllib.parse.urlencode(params,doseq=True)
    out=subprocess.run(['curl','-s',url+'?'+q],capture_output=True).stdout
    try: return json.loads(out)
    except Exception: return {'raw':out[:300].decode('utf-8','replace')}
def search(query,frm=1,complex_=None):
    if complex_:
        p=dict(complex_); p['from']=frm; p['facets']='true'
        return get('https://anno.onb.ac.at/anno-suche/rest/search/complex',p)
    return get('https://anno.onb.ac.at/anno-suche/rest/search/simple',{'query':query,'from':frm,'facets':'true'})
def snip(doc,query):
    return get('https://anno.onb.ac.at/anno-suche/rest/search/snippet',{'documentId':doc,'query':query})
if __name__=='__main__':
    query=sys.argv[1]
    mode=sys.argv[2] if len(sys.argv)>2 else 'simple'
    if mode=='simple':
        d=search(query)
    else:
        y0,y1=mode.split('-')
        d=search(None,complex_={'text':query,'dateFrom':y0,'dateTo':y1})
    print('total',d.get('totalHits'), d.get('raw',''))
    for doc in d.get('documents',[])[:40]:
        print(doc['docId'],doc['displayTitle'],doc.get('totalHitsInDoc'))
        s=snip(doc['docId'],query)
        print('   ',json.dumps(s,ensure_ascii=False)[:700])
