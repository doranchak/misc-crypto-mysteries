"""Step 6: parse word lists, merge the two page reads, search every list word in
8 directions (exact, then best approximate placement) and report problems."""
import pickle
import re
import sys
from extract import SCRATCH

DIRS = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)]
DNAME = {(0, 1): 'E', (0, -1): 'W', (1, 0): 'S', (-1, 0): 'N', (1, 1): 'SE', (-1, -1): 'NW',
         (1, -1): 'SW', (-1, 1): 'NE'}


def parse_list(txt):
    t = txt.replace('|', ' ').replace('}', ' ')
    t = re.sub(r'-\s*\n\s*', '-', t)
    out = []
    for tok in t.split(','):
        lines = [l.strip() for l in tok.split('\n') if l.strip()]
        if not lines:
            continue
        w = lines[0] if tok.strip() == lines[0] or not out else lines[0]
        w = w.upper().replace('1', 'I').replace('0', 'O')
        w = re.sub(r'[^A-Z\- ]', '', w).strip()
        if w:
            out.append(w)
    return out


def placements(rows, word):
    R, K = len(rows), len(rows[0])
    L = len(word)
    for r in range(R):
        for c in range(K):
            for dr, dc in DIRS:
                er, ec = r + dr * (L - 1), c + dc * (L - 1)
                if not (0 <= er < R and 0 <= ec < K):
                    continue
                cells = [(r + dr * i, c + dc * i) for i in range(L)]
                mism = [i for i, (a, b) in enumerate(cells) if rows[a][b] != word[i]]
                yield len(mism), (r, c, DNAME[(dr, dc)]), cells, mism


def find(rows, word):
    best = None
    exact = []
    for nm, start, cells, mism in placements(rows, word):
        if nm == 0:
            exact.append((start, cells))
        if best is None or nm < best[0]:
            best = (nm, start, cells, mism)
    return exact, best


def load_lists():
    wl = pickle.load(open(SCRATCH + '/wordlists.pkl', 'rb'))
    lists = {}
    for (k, pz), d in wl.items():
        lists.setdefault(pz, {})['A' if k <= 18 else 'B'] = parse_list(d['text'])
    return lists


if __name__ == '__main__':
    lists = load_lists()
    for pz in sorted(lists):
        a, b = lists[pz].get('A'), lists[pz].get('B')
        if a != b:
            print(pz, 'LIST DIFF\n  A', a, '\n  B', b)
