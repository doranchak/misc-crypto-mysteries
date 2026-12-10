import re, json, collections
src=open('source/chapter-2-8.xhtml',encoding='utf-8').read()
p=re.search(r'<p class="p70">(.*?)</p>',src,re.S).group(1)
# tokens: track bold and font span
out=[]
pos=0
for m in re.finditer(r'<span class="(s\d)">(.*?)</span>',p,re.S):
    cls=m.group(1); inner=m.group(2)
    for part in re.split(r'(<b>.*?</b>)',inner):
        if not part: continue
        bold=part.startswith('<b>')
        t=re.sub(r'</?b>','',part)
        for ch in t:
            out.append({'c':ch,'bold':bold,'font':cls})
s=''.join(o['c'] for o in out)
print(len(s)); print(s)
qs=[i for i,o in enumerate(out) if o['font']=='s6']
print('century positions',qs)
body=s[qs[0]+1:qs[1]]
pre=s[:qs[0]]; suf=s[qs[1]+1:]
print('prefix',pre,'suffix',suf,'body len',len(body))
bold=[i-qs[0]-1 for i,o in enumerate(out) if o['bold']]
print('nbold',len(bold), ''.join(s[qs[0]+1+i] for i in bold))
c=collections.Counter(s); print(len(c), c.most_common())
cb=collections.Counter(body); print(len(cb))
json.dump({'full':s,'prefix':pre,'suffix':suf,'body':body,'bold_body_idx':bold,'century_idx':qs},open('work/cipher.json','w'),ensure_ascii=False,indent=1)
