import sys,re,html,json
s=open(sys.argv[1],encoding='utf-8',errors='replace').read()
out=[]
for m in re.finditer(r'<shreddit-comment ([^>]*)>',s):
    a=dict(re.findall(r'([\w-]+)="([^"]*)"',m.group(1)))
    i=m.end()
    j=s.find('slot="comment"',i)
    seg=s[j:j+8000]
    k=seg.find('</div>')
    # get until end of the comment div roughly
    body=re.search(r'slot="comment"[^>]*>(.*?)</div>\s*</div>',seg,re.S)
    t=body.group(1) if body else seg[:3000]
    t=re.sub(r'<br\s*/?>','\n',t); t=re.sub(r'</p>','\n',t)
    t=html.unescape(re.sub(r'<[^>]+>','',t)); t=re.sub(r'[ \t]+',' ',t); t=re.sub(r'\n\s*\n+','\n',t).strip()
    out.append(dict(author=a.get('author'),depth=a.get('depth'),thingid=a.get('thingid'),parentid=a.get('parentid'),score=a.get('score'),created=a.get('created'),body=t))
for c in out: print(json.dumps(c,ensure_ascii=False))
json.dump(out,open(sys.argv[2],'w'),indent=1,ensure_ascii=False)
