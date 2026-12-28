import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cipher, coverage
from common import ROWS, score
out = {}
for key in ('1', '2', '3'):
    rows = ROWS[key]
    res = []
    for k in range(26):
        s = cipher.undouble(cipher.decrypt_rows(rows, k))
        res.append((coverage.coverage(s)[0], score(s), k, s))
    res.sort(reverse=True)
    for cov, sc, k, s in res[:3]:
        print(key, 'k=%d cov=%.3f ng=%.1f len=%d' % (k, cov, sc, len(s)))
    out[key] = {'k': res[0][2], 'text': res[0][3]}
json.dump(out, open(os.path.join(os.path.dirname(__file__), '..', 'results', 'model_decrypt_check.json'), 'w'))
