"""Usage: python3 -I extract_passages.py <twine.html> <out.json>
Dump every passage (name, tags, created timestamp, map position, text) of a Twine 1 HTML file."""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import twine1
d = twine1.load(sys.argv[1])
json.dump(d, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
print(d['made_in'], '|', d['built_on'], '|', len(d['passages']), 'passages')
