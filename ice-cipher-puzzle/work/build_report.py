import json
t=open('work/template.html').read()
d=open('results/report_data.json').read().strip()
assert '/*DATA*/' in t
open('index.html','w').write(t.replace('/*DATA*/',d))
print('ok')
