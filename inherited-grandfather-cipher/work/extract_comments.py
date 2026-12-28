import re,sys,html,json
from html.parser import HTMLParser
p=sys.argv[1]
s=open(p,encoding='utf-8',errors='replace').read()
out=[]
for m in re.finditer(r'<shreddit-comment\s([^>]*)>',s):
    attrs=dict(re.findall(r'([\w-]+)="([^"]*)"',m.group(1)))
    st=m.end()
    # find comment slot div
    j=s.find('slot="comment"',st)
    k=s.find('<shreddit-comment ',st)
    body=''
    if j!=-1 and (k==-1 or j<k):
        ds=s.rfind('<div',0,j)
        # find end: the div with slot comment; take until next '</div>' balanced
        depth=0;pos=ds
        for t in re.finditer(r'<(/?)div\b[^>]*>',s[ds:]):
            if t.group(1)=='': depth+=1
            else:
                depth-=1
                if depth==0:
                    body=s[ds:ds+t.end()];break
    txt=re.sub(r'<br\s*/?>','\n',body)
    txt=re.sub(r'</p>','\n',txt)
    txt=re.sub(r'<[^>]+>','',txt)
    txt=html.unescape(txt)
    txt='\n'.join(l.strip() for l in txt.split('\n') if l.strip())
    ts=re.search(r'<faceplate-timeago ts="([^"]+)"',s[st:k if k!=-1 else st+20000])
    out.append(dict(author=attrs.get('author'),id=attrs.get('thingid'),parent=attrs.get('parentid'),depth=attrs.get('depth'),score=attrs.get('score'),created=ts.group(1) if ts else None,body=txt))
json.dump(out,open(sys.argv[2],'w'),indent=1,ensure_ascii=False)
for c in out:
    print('---',c['depth'],c['author'],c['id'],'parent',c['parent'],c['score'],c['created'])
    print(c['body'])
