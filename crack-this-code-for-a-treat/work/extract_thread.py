"""Extract the post and comments from the browser-saved Reddit page into src/reddit/*.json.
Usage: python3.11 -I extract_thread.py <saved.html> <outdir>"""
import re,sys,html,json
p,out=sys.argv[1],sys.argv[2]
s=open(p,encoding='utf-8',errors='replace').read()
m=re.search(r'<shreddit-post\s([^>]*)>',s)
a=dict(re.findall(r'([\w-]+)="([^"]*)"',m.group(1)))
b=re.search(r'id="t3_10sokn-post-rtjson-content"[^>]*>(.*?)</div>',s,re.S)
paras=[html.unescape(re.sub(r'<[^>]+>','',x)).strip() for x in re.findall(r'<p>(.*?)</p>',b.group(1),re.S)]
post=dict(id=a['id'],title=html.unescape(a['post-title']),author=a['author'],created=a['created-timestamp'],
          score=a['score'],comment_count=a['comment-count'],permalink='https://www.reddit.com'+a['permalink'],body_paragraphs=paras)
coms=[]
for m in re.finditer(r'<shreddit-comment\s([^>]*)>',s):
    at=dict(re.findall(r'([\w-]+)="([^"]*)"',m.group(1)))
    tid=at.get('thingid')
    bb=re.search(r'id="'+re.escape(tid)+r'-comment-rtjson-content"[^>]*>(.*?)</div>',s,re.S)
    body=html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',bb.group(1)))).strip() if bb else None
    coms.append(dict(id=tid,author=at.get('author'),parent=at.get('parentid') or 't3_10sokn',depth=at.get('depth'),
                     score=at.get('score'),created=at.get('created'),body=body if body else '[deleted / not in saved page]'))
json.dump(post,open(out+'/post.json','w'),indent=1,ensure_ascii=False)
json.dump(coms,open(out+'/comments.json','w'),indent=1,ensure_ascii=False)
print(json.dumps(post,indent=1)); print(len(coms),'comments')
