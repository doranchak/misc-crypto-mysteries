"""Assemble ../index.html from template.html, randomgen.js and ../data.json."""
import os, json
here = os.path.dirname(os.path.abspath(__file__))
tpl = open(os.path.join(here, 'template.html')).read()
js = open(os.path.join(here, 'randomgen.js')).read().replace("if (typeof module !== 'undefined') module.exports = RG;\n", '')
data = json.load(open(os.path.join(here, '..', 'data.json')))
html = tpl.replace('/*RANDOMGEN*/', js).replace('/*DATA*/', json.dumps(data, separators=(',', ':')))
open(os.path.join(here, '..', 'index.html'), 'w').write(html)
print(len(html))
