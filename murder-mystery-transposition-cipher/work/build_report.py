"""Build ../index.html (static tables generated here; JS does the interactive parts)."""
import os, re, html, math
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
lines = [l.rstrip() for l in open(os.path.join(HERE, 'ciphertext.txt')) if l.strip()]
ct = ''.join(l.replace(' ', '') for l in lines)
W = 6; R = len(ct) // W
assert len(ct) == W * R == 438
pt = ''.join(ct[j * R + i] for i in range(R) for j in range(W))
PT_SPACED = ("This is a ransom note, and a dire warning. There is far too much unhealthy eating heRe, "
             "we need to be encouraging students, and indeed staff, to be eating healthily. I do not bElieve "
             "that holding information about my personal life is a healthy way to run the school. This will not "
             "only harm my prospects of promotion, but will also cause unHealthy problems for the school in the "
             "long run. A medicAl accident would be very unfortunate, especially so late in the term. Duncan, "
             "do not cross me or this eNd may well befall you. The killer.")
assert PT_SPACED.replace(' ', '') == pt

def where(p):
    return f"line {p // 25 + 1}, group {(p % 25) // 5 + 1}, letter {p % 5 + 1}"

# key table
rows = []
for j in range(W):
    a = j * R
    seg = ct[a:a + R]
    rows.append(f"<tr><td class='m big'><span class='sw c{j}'></span>{j + 1}</td><td class='m'>{j + 1}</td>"
                f"<td class='m'>{a + 1}&ndash;{a + R}</td><td>{where(a)}</td><td>{where(a + R - 1)}</td>"
                f"<td class='m seg'>{html.escape(seg)}</td></tr>")
KEYTABLE = '\n'.join(rows)

# transcription table
tr = []
for i, l in enumerate(lines):
    tr.append(f"<tr><td class='m'>{i + 1}</td><td class='m tl'>{html.escape(l)}</td></tr>")
TRANS = '\n'.join(tr)

# capitals table (words taken from the word-spaced plaintext)
spaced_idx = [i for i, c in enumerate(PT_SPACED) if c != ' ']
caps = []
for i, ch in enumerate(pt):
    if ch.isupper():
        q = spaced_idx[i]
        s0 = PT_SPACED.rfind(' ', 0, q) + 1
        e0 = PT_SPACED.find(' ', q); e0 = len(PT_SPACED) if e0 < 0 else e0
        word = PT_SPACED[s0:e0].strip('.,')
        if i == 0 or pt[i - 1] == '.': why = 'sentence start'
        elif word == 'I': why = 'pronoun I'
        elif word == 'Duncan': why = 'name'
        else: why = ''
        caps.append((i, ch, word, why))
CAPROWS = '\n'.join(
    f"<tr class='{'' if n else 'odd'}'><td class='m'>{i + 1}</td><td class='m' style='white-space:nowrap'>{(i // W) + 1} / {(i % W) + 1}</td>"
    f"<td class='m'>{(i % W) * R + i // W + 1}</td><td class='m big'>{ch}</td><td class='m'>{html.escape(w)}</td>"
    f"<td>{'normal (' + n + ')' if n else '<b>misplaced capital</b>'}</td></tr>"
    for i, ch, w, n in caps)
HIDDEN = ''.join(ch for i, ch, w, n in caps if not n)
assert HIDDEN == 'REHAN'

PT_HTML = html.escape(PT_SPACED)
for w in ('heRe', 'bElieve', 'unHealthy', 'medicAl', 'eNd'):
    k = next(i for i, c in enumerate(w) if c.isupper())
    PT_HTML = PT_HTML.replace(w, w[:k] + "<b class='odd'>" + w[k] + '</b>' + w[k + 1:], 1)
tpl = open(os.path.join(HERE, 'report_template.html')).read()
out = (tpl.replace('{{KEYTABLE}}', KEYTABLE).replace('{{TRANS}}', TRANS).replace('{{CAPROWS}}', CAPROWS)
          .replace('{{CTLINES_JSON}}', repr(lines).replace("'", '"'))
          .replace('{{PT_SPACED}}', PT_HTML).replace('{{PT_SPACED_JS}}', PT_SPACED.replace('"', '\\"')))
open(os.path.join(ROOT, 'index.html'), 'w').write(out)
print('wrote index.html', len(out), 'bytes; hidden =', HIDDEN)
