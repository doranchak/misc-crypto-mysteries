"""usage: check.py N password  -> tests the derived password on the solvers' area page of cipher N; saves the unlocked page text."""
import sys, json, re, html, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import oracle
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
pages = json.load(open(B+'/results/solver_pages.json'))
n, pw = sys.argv[1], sys.argv[2]
ok, d = oracle(pages[n], pw)
LOG = os.environ.get('OLOG', B+'/results/oracle_log.json')  # per-agent log file when several run at once
log = json.load(open(LOG)) if os.path.exists(LOG) else {}
log.setdefault(n, []).append([pw, bool(ok)])
json.dump(log, open(LOG, 'w'), indent=0)
if ok:
    t = re.sub(r'<[^>]+>', ' ', d['content']['rendered']); t = re.sub(r'\s+', ' ', html.unescape(t)).strip()
    SA = os.environ.get('SA', '/private/tmp/claude-501/s/773829848773/scratchpad/solvers_area')  # protected text kept out of the repo
    os.makedirs(SA, exist_ok=True)
    open(SA+f'/{int(n):02d}.txt', 'w').write(f'{d["title"]["rendered"]}\npassword: {pw}\n\n{t}\n')
    print('OK', n, pw, '|', t[:160])
else:
    print('NO', n, pw, d)
