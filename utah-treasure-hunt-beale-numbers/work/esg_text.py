import re,json,sys
s=open('src/kodiak_esg/ceros_experience-version-628260e14825c.js').read()
j=json.loads(s[s.index('(')+1:s.rindex(')')])
ld=j['pages']['page-628260e14827a']['layerDictionary']
order=['624dd54ca40d4','624dd6f0a40da','624e1eb96e92b','624dfd4fad277','624e1e8c6e92a','624e1f176e92c','624e22bd8ccb8','624e278f6e93b','624e28916e948','624e294d6e952']
text='\n'.join(ld[k]['textContent'].strip() for k in order)
open('results/kodiak_esg_text.txt','w').write(text+'\n')
print(text)
