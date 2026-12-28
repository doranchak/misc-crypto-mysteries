"""Parse the four season honor-roll pages into results/honor_roll.json {cipher#: {title, solvers}}."""
import json, re, html, os
B = os.path.join(os.path.dirname(__file__), '..')
seasons = [('435', 1), ('1952', 31), ('2856', 51), ('3517', 71)]
out = {}
for pid, start in seasons:
    d = json.load(open(f'{B}/src/cp4space/page_{pid}.json'))
    t = d['content']['rendered']
    t = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t)))
    t = t.split('cp4space.', 1)[1]
    t = ' ' + t.strip()
    ms = list(re.finditer(r'(?:^|[.)]\s*)\s*([^.:()]{2,70}?)\s*:\s*(?=Solved|Unsolved)', t))
    for i, m in enumerate(ms):
        end = ms[i + 1].start() + 1 if i + 1 < len(ms) else len(t)
        body = re.sub(r'\(\s*solvers.? area\s*\)', '', t[m.end():end]).strip().rstrip('.').strip()
        out[start + i] = {'title': m.group(1).strip(), 'solvers': body}
json.dump(out, open(f'{B}/results/honor_roll.json', 'w'), indent=1, ensure_ascii=False)
print(len(out), [ (k, v['title']) for k, v in out.items() if k in (1, 30, 31, 50, 51, 61, 62, 63, 70, 71)])
