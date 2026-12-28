"""Build ../index.html from results/*.json (layers.json, period_ic.json, thread.json, solution.json if present)."""
import json, os, html, re
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(HERE)
L = json.load(open(R + '/results/layers.json'))
IC = json.load(open(R + '/results/period_ic.json'))
TH = json.load(open(R + '/results/thread.json'))
SOL = json.load(open(R + '/results/solution.json')) if os.path.exists(R + '/results/solution.json') else None
PROG = open(R + '/results/cipher_progress.md', encoding='utf-8').read() if os.path.exists(R + '/results/cipher_progress.md') else ''
SECTIONS = json.load(open(R + '/results/report_text.json')) if os.path.exists(R + '/results/report_text.json') else {}
cover = open(R + '/src/cover_text.txt', encoding='utf-8').read().strip()

def md_to_html(md):
    """tiny markdown renderer for the progress notes (headings, lists, tables, code blocks, bold, code)"""
    out = []; lines = md.split('\n'); i = 0
    def inl(s):
        s = html.escape(s)
        s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
        s = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', s)
        return s
    while i < len(lines):
        ln = lines[i]
        if ln.startswith('```'):
            j = i + 1; buf = []
            while j < len(lines) and not lines[j].startswith('```'): buf.append(lines[j]); j += 1
            out.append('<pre class="pt" style="white-space:pre-wrap">' + html.escape('\n'.join(buf)) + '</pre>'); i = j + 1; continue
        if ln.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                cells = [c.strip() for c in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r'-+', c) for c in cells if c): rows.append(cells)
                i += 1
            t = '<div class="scroll"><table>' + '<tr>' + ''.join('<th>' + inl(c) + '</th>' for c in rows[0]) + '</tr>'
            t += ''.join('<tr>' + ''.join('<td>' + inl(c) + '</td>' for c in r) + '</tr>' for r in rows[1:]) + '</table></div>'
            out.append(t); continue
        m = re.match(r'(#+) (.*)', ln)
        if m:
            lvl = min(len(m.group(1)) + 2, 5); out.append(f'<h{lvl}>{inl(m.group(2))}</h{lvl}>'); i += 1; continue
        if re.match(r'\s*[-*] ', ln) or re.match(r'\s*\d+\. ', ln):
            tag = 'ol' if re.match(r'\s*\d+\. ', ln) else 'ul'; buf = []
            while i < len(lines) and (re.match(r'\s*[-*] ', lines[i]) or re.match(r'\s*\d+\. ', lines[i])):
                buf.append('<li>' + inl(re.sub(r'^\s*([-*]|\d+\.) ', '', lines[i])) + '</li>'); i += 1
            out.append(f'<{tag}>' + ''.join(buf) + f'</{tag}>'); continue
        if ln.strip(): out.append('<p>' + inl(ln) + '</p>')
        i += 1
    return '\n'.join(out)

data = dict(cover=cover, codes=L['codes'], placeholder=L['placeholder'], null=L['null'], sep=L['sep'],
            words_t=L['words_transposed'], keys=L['keys'], words_u=L['words_untransposed'], grids=L['grids'],
            words_v=L['words_vigenere'], ic=IC, sol=SOL)
T = open(HERE + '/report_template.html', encoding='utf-8').read()
op_comment = next((c['text'] for c in TH['comments'] if c['author'] == 'Historical_Put_2183'), '')
rep = {
    '%%DATA%%': json.dumps(data, separators=(',', ':')),
    '%%PROGRESS%%': md_to_html(PROG),
    '%%OPCOMMENT%%': html.escape(op_comment).replace('\n', '<br>'),
    '%%VIGCT%%': ' '.join(L['words_vigenere']),
}
for k, v in SECTIONS.items(): rep['%%' + k + '%%'] = v
for k, v in rep.items(): T = T.replace(k, v)
missing = re.findall(r'%%[A-Z_]+%%', T)
if missing: print('WARNING unfilled placeholders:', sorted(set(missing)))
open(R + '/index.html', 'w', encoding='utf-8').write(T)
print('wrote index.html', len(T))
