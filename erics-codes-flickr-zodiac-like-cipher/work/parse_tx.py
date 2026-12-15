"""Parse results/transcription.txt (comment lines start with '%') -> rows of cells
(glyph, dot_after, inserted, row, col)."""
def load(path):
    data = [l for l in open(path, encoding='utf8').read().split('\n') if l.strip() and not l.startswith('%')]
    out = []
    for r, line in enumerate(data, 1):
        c = 0; cells = []
        for t in line.split():
            ins = t.startswith('{')
            g = t.strip('{}·')
            if not ins: c += 1
            cells.append(dict(g=g, dot=t.endswith('·'), ins=ins, row=r, col=c if not ins else c + 0.5))
        out.append(cells)
    return out
if __name__ == '__main__':
    import sys
    from collections import Counter
    rows = load(sys.argv[1])
    print(len(rows), set(sum(1 for x in r if not x['ins']) for r in rows))
    cnt = Counter(x['g'] for r in rows for x in r)
    print(sum(cnt.values()), len(cnt), cnt.most_common())
    print('dots', sum(x['dot'] for r in rows for x in r))
