"""Build index.html from work/template.html and the results files."""
import json, re, glob, sys, html
sys.path.insert(0, 'work')
from chain import *
T = open('work/template.html').read()
tr = json.load(open('results/transcription.json'))
pages = tr['pages']
plain = open('results/plaintext.txt').read().rstrip('\n')
def load(cid):
    t = open(glob.glob('source/comment_%s_*' % cid)[0]).read()
    t = re.sub(r'^\D*(Page|Pages)[^:]*:', '', t)
    return [n for n in map(int, re.findall(r'\d+', t)) if 1 <= n <= 26]
opb = load('g6p3foh') + load('g6pcjvm') + load('g6pcnrg')
r = scheme_B_any(opb)
second = ('OP chunks g6p3foh + g6pcjvm + g6pcnrg = %d numbers, outer Base64 phase %d, invalid blocks %d\n'
          'decimal layer (start): %s …\n\nplaintext:\n%s' % (len(opb), r['ph'], len(r['bad']), r['L5'][:120].strip(), r['plain'].strip()))
pstats = ', '.join('%d/16: %d lines, %d numbers' % (i + 1, len(p), sum(map(len, p))) for i, p in enumerate(pages))
weird_prose = ('<span class="src">OP’s earlier r/Weird video (different chain, see below)</span>'
               '<span class="gap">[p]</span>ass the test to be the best. the task is simple yet very complex. '
               'this is only the beginning for more is to come.<br>this is fo<span class="gap">[r …]</span>')
weird = open('work/weird_section.html').read()
chainjs = open('work/chain.js').read().replace("if (typeof module !== 'undefined') module.exports = { encode, decode, caesar, b64enc };", '')
chainjs = re.sub(r"if \(typeof module !== 'undefined'\) Object\.assign[^\n]*", '', chainjs)
rep = {
    '__PAGES__': json.dumps(pages, separators=(',', ':')),
    '__PLAIN__': json.dumps(plain),
    '__OPB__': json.dumps(opb, separators=(',', ':')),
    '__PREVIEW__': json.dumps(dict(page=3, l0=13, l1=31)),
    '__CHAIN__': chainjs,
    '__SECOND_DECODE__': html.escape(second),
    '__PAGESTATS__': pstats,
    '__WEIRD_PROSE__': weird_prose,
    '__WEIRD_SECTION__': weird,
    '__WEIRD__': json.dumps([int(t) for t in json.load(open('results/weird_stream.json'))['toks'] if t != '?'], separators=(',', ':')),
}
for k, v in rep.items():
    assert k in T, k
    T = T.replace(k, v)
open('index.html', 'w').write(T)
print('index.html', len(T))
