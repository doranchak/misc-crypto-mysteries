"""megascan.py: per line, try  substitution (caesar k / atbash+caesar k)  x  rail fence (1..12 rails, all offsets,
spaces kept, optional pad)  x  post-step (none / reverse each word / reverse whole line), scored by exact dictionary-word
share (+ small quadgram term).  Reports per-line best and the parameter sets that work for most lines.
usage: megascan.py LANG '["l1",...]' [top]"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
lang = sys.argv[1]
fn = os.path.join(D, '%s_50k.txt' % lang) if lang != 'en' else os.path.join(D, 'count_1w_top50k.txt')
WL = [l.split()[0].upper() for l in open(fn, encoding='utf-8')][:25000]
SINGLE = {'en': {'A', 'I', 'O'}, 'es': {'A', 'Y', 'O', 'E', 'U'}, 'fr': {'A', 'À', 'Y'}}.get(lang, {'A', 'E', 'O', 'I'})
EX = set(w for w in WL if len(w) > 1 or w in SINGLE)
ANA = set(''.join(sorted(w)) for w in EX)
def sc(d):
    ws = [w for w in re.split(r'[^\w]+', d.upper()) if w]
    tot = sum(len(w) for w in ws) or 1
    return sum(len(w) for w in ws if w in EX) / tot, sum(len(w) for w in ws if ''.join(sorted(w)) in ANA) / tot
def subst(l, n):
    k = int(n[1:]); return caesar(l, k) if n[0] == 'c' else caesar(atbash(l), k)
POST = {'none': lambda d: d, 'wrev': lambda d: ' '.join(w[::-1] for w in d.split(' ')), 'rev': lambda d: d[::-1]}
def scan(l, subs):
    res = []
    for pad in ('', ' ', '  ', 'L'):
        v0 = l + pad if pad != 'L' else ' ' + l
        for n in subs:
            v = subst(v0, n)
            for r in range(1, 13):
                offs = range(2 * (r - 1)) if r > 1 else [0]
                for off in offs:
                    d0 = rail_decrypt(v, r, off) if r > 1 else v
                    for pn, pf in POST.items():
                        d = pf(d0); e, a = sc(d)
                        res.append((e + 0.3 * a + 0.05 * (qscore(d) + 12), e, a, n, r, off, pn, repr(pad), d))
    return res
if __name__ == '__main__':
    lines = json.loads(sys.argv[2]); top = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    subs = ['c%d' % k for k in range(26)] + ['a%d' % k for k in range(26)]
    if len(sys.argv) > 4: subs = sys.argv[4].split(',')
    joint = {}
    for l in lines:
        res = scan(l, subs)
        best = {}
        for x in res:
            key = (x[3], x[4], x[6])
            if key not in best or x[0] > best[key][0]: best[key] = x
        for k, x in best.items(): joint.setdefault(k, []).append(x[1])
        res.sort(key=lambda x: -x[0]); seen = set(); n = 0
        print('line', repr(l))
        for x in res:
            if x[8] in seen: continue
            seen.add(x[8]); n += 1
            print('   %.2f exact=%.2f ana=%.2f %s r=%d off=%d %s pad=%s %r' % x)
            if n >= top: break
    j = sorted(((sum(v) / len(lines), k) for k, v in joint.items() if len(v) == len(lines)), reverse=True)[:5]
    print('joint (subst, rails, post) by mean exact share:', [(round(s, 2), k) for s, k in j])
