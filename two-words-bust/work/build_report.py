"""Fill work/index.template.html with results/report_data.json and the crib-search count -> index.html."""
import json, re
t = open('work/index.template.html').read()
data = json.load(open('results/report_data.json'))
t = t.replace('/*DATA*/null', json.dumps(data, separators=(',', ':')))
try:
    log = open('results/phrase_crib_search.txt').read()
    n = re.search(r'tested: (\d+)', log).group(1)
    t = t.replace('CRIB_N', format(int(n), ','))
except Exception:
    t = t.replace('CRIB_N', 'n/a')
open('index.html', 'w').write(t)
print('index.html', len(t), 'bytes')
