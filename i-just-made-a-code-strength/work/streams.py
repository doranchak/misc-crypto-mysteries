"""Turn results/transcription_v1.txt into symbol-word lists under several hypotheses."""
import re
def load(path):
    lines = []
    for ln in open(path):
        m = re.match(r'L(\d):(.*)', ln)
        if m: lines.append(m.group(2).split())
    return lines
def items_to_words(lines, mode):
    """mode: 'H1' dots are symbols, period splits words; 'H1b' period only ends words when
    followed by a gap (in-word '.p' fused with the preceding top dot as symbol 't.');
    'H2' dots dropped; 'H3' dots fused onto the preceding shape (word-initial dots stand alone)."""
    words = []; cur = []
    def flush():
        nonlocal cur
        if cur: words.append(cur)
        cur = []
    for toks in lines:
        toks = toks + ['|']
        i = 0
        while i < len(toks):
            t = toks[i]
            if t == '|': flush(); i += 1; continue
            name = t.split('@')[0]
            nxt = toks[i+1].split('@')[0] if i+1 < len(toks) else '|'
            if name == '.p':
                if mode == 'H1b' and cur and cur[-1] == '.t' and nxt != '|':
                    cur[-1] = '.t.'
                elif mode == 'H1b' and cur and cur[-1] == '.t' and nxt == '|' and len(cur) > 1 and cur[-2] != '.t.' and False:
                    pass
                else:
                    flush()
                i += 1; continue
            if name.startswith('.'):
                if mode == 'H2': i += 1; continue
                if mode == 'H3' and cur and not cur[-1].startswith('.'):
                    cur[-1] = cur[-1] + name; i += 1; continue
                cur.append(name); i += 1; continue
            cur.append(name); i += 1
        flush()
    return words
if __name__ == '__main__':
    import sys, collections
    L = load(sys.argv[1])
    for mode in ('H1', 'H1b', 'H2', 'H3'):
        W = items_to_words(L, mode)
        c = collections.Counter(s for w in W for s in w)
        print(mode, len(W), 'words', sum(c.values()), 'symbols', len(c), 'types; lengths', [len(w) for w in W])
        print('   top', c.most_common(12))
