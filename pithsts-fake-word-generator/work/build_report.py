"""Build ../index.html from report_template.html, inlining the May-2022 fake-word list
and the token/index table. Run from anywhere:  python3 -I build_report.py"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')


def words(fn):
    d = json.load(open(os.path.join(DATA, fn)))
    d = d.get('data', d) if isinstance(d, dict) else d
    return [x['word'] if isinstance(x, dict) else x for x in d]


w21 = words('fake-words-wayback-20211103172154.json')
w22 = words('fake-words-wayback-20220527001547.json')
wnow = words('fake-words-current.json')
i21 = {w: i for i, w in enumerate(w21)}
i22 = {w: i for i, w in enumerate(w22)}
inow = {w: i for i, w in enumerate(wnow)}

ENTRIES = ['pithsts', 'adliarvertiang', 'boxtony', 'patrottenondal', 'diffetruction',
           'mohanneles', 'ech', 'nessesse', 'ki', 'ru', 'ba', 'hejelink']
rows = []
for n, w in enumerate(ENTRIES, 1):
    def cell(ix):
        return f'#{ix}' if ix is not None else '<span class="no">absent</span>'
    rows.append(f'<tr><td>{n}</td><td class="mono b">{w.upper()}</td><td>{len(w)}</td>'
                f'<td>{cell(i21.get(w))}</td><td>{cell(i22.get(w))}</td><td>{cell(inow.get(w))}</td></tr>')

tpl = open(os.path.join(HERE, 'report_template.html')).read()
html = (tpl.replace('/*WORDLIST*/', json.dumps(w22, separators=(',', ':')))
           .replace('<!--ENTRY_ROWS-->', '\n'.join(rows))
           .replace('{{N22}}', str(len(w22))).replace('{{N21}}', str(len(w21)))
           .replace('{{NNOW}}', str(len(wnow))))
open(os.path.join(HERE, '..', 'index.html'), 'w').write(html)
print('wrote index.html', len(html), 'bytes')
