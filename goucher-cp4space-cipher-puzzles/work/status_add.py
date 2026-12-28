"""usage: status_add.py N '<json object>'  -> merge an entry into results/status.json"""
import sys, json, os
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
p = B+'/results/status.json'; d = json.load(open(p))
d[sys.argv[1]] = {**d.get(sys.argv[1], {}), **json.loads(sys.argv[2])}
json.dump(dict(sorted(d.items(), key=lambda x: int(x[0]))), open(p, 'w'), indent=1, ensure_ascii=False)
print(len(d), 'entries')
