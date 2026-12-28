# Build ../index.html from report_template.html + ../results/report_data.json
import json, os
here = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(here, 'report_template.html')).read()
d = open(os.path.join(here, '..', 'results', 'report_data.json')).read()
json.loads(d)
assert '/*DATA*/null' in t
open(os.path.join(here, '..', 'index.html'), 'w').write(t.replace('/*DATA*/null', d.replace('</', '<\\/')))
print('ok')
