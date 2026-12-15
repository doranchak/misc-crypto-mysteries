import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(HERE, 'template.html')).read()
d = json.load(open(os.path.join(HERE, '..', 'results', 'report_data.json')))
assert '/*DATA*/' in t
open(os.path.join(HERE, '..', 'index.html'), 'w').write(t.replace('/*DATA*/', json.dumps(d, separators=(',', ':'))))
print('index.html written', os.path.getsize(os.path.join(HERE, '..', 'index.html')))
