"""Parse data/transcription.txt into lines of tokens.

Token kinds: ('c', num, uncertain, gloss)  cipher group
             ('w', text)                     clear text
             ('gap',)                        lost groups
             ('p',)                          punctuation
"""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
TX = os.path.join(HERE, '..', 'data', 'transcription.txt')


def parse(path=TX):
    lines = []
    for raw in open(path, encoding='utf-8'):
        raw = raw.rstrip('\n')
        if not raw or raw.startswith('#'):
            continue
        lab, rest = raw.split(' ', 1)
        toks = []
        for m in re.finditer(r'\{[^}]*\}|\S+', rest):
            t = m.group(0)
            if t.startswith('{'):
                toks.append(('w', t[1:-1]))
            elif t == '#':
                toks.append(('gap',))
            elif t == '/':
                toks.append(('p',))
            else:
                if '_' in t:  # "1_" style: second digit lost
                    toks.append(('u', t))
                    continue
                g = re.match(r'^(\?)?(\d+)(\?)?(?:<([^>]*)>)?$', t)
                if not g:
                    raise ValueError(f'{lab}: bad token {t!r}')
                if g.group(1):  # "?0" style: unreadable digit -> treat as gap-like unknown
                    toks.append(('u', t))
                    continue
                toks.append(('c', int(g.group(2)), bool(g.group(3)), g.group(4)))
        lines.append((lab, toks))
    return lines


def cipher_numbers(lines, include_uncertain=True):
    out = []
    for lab, toks in lines:
        for t in toks:
            if t[0] == 'c' and (include_uncertain or not t[2]):
                out.append(t[1])
    return out


if __name__ == '__main__':
    from collections import Counter
    L = parse()
    nums = cipher_numbers(L)
    c = Counter(nums)
    print('lines', len(L), 'cipher groups', len(nums), 'distinct', len(c))
    print('max', max(nums))
    print(sorted(c.items(), key=lambda x: -x[1]))
    gl = {}
    for lab, toks in L:
        for t in toks:
            if t[0] == 'c' and t[3]:
                gl.setdefault(t[1], set()).add(t[3])
    print('pencil glosses', sorted(gl.items()))
