"""Build index.html from work/template.html + results (embeds the string and the co-occurrence table)."""
import os, json
here=os.path.dirname(os.path.abspath(__file__)); root=os.path.dirname(here)
data={
 'plain': open(os.path.join(root,'results','ciphertext.txt')).read().strip(),
 'markdown': open(os.path.join(root,'results','ciphertext_markdown.txt')).read().strip(),
 'cooc': json.load(open(os.path.join(root,'results','digit_pair_cooccurrence.json'))),
}
js=json.dumps(data,ensure_ascii=True).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
t=open(os.path.join(here,'template.html')).read().replace('/*DATA*/',js)
open(os.path.join(root,'index.html'),'w').write(t)
print('wrote index.html', len(t))
