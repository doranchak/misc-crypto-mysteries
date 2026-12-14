"""Match every token of the r/Decoders umg3a1 text against the word list used by
randomwordgenerator.com's Fake Word Generator (json/fake-words.json).

Run from the work/ folder:  python3 -I match_list.py
Writes ../results/matches.txt and ../results/matches.json
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')
OUT = os.path.join(HERE, '..', 'results')

# Transcription of the image (img/9y3n26eyqmy81.png), four centred lines.
IMAGE_LINES = [
    'PITHSTS ADLIARVERTIANG',
    'BOXTONY PATROTTENONDAL',
    'DIFFETRUCTION MOHANNELES',
    'ECH NESSESSEKIRUBAHEJELINK',
]
# OP's typed copy in the post body differs in one letter: MOHANNELED (image: MOHANNELES)
TYPED = 'PITHSTS ADLIARVERTIANG BOXTONY PATROTTENONDAL DIFFETRUCTION MOHANNELED ECH NESSESSEkIRUBAHEJELINK'

LISTS = {
    'wayback-2021-11-03': 'fake-words-wayback-20211103172154.json',
    'wayback-2022-05-27': 'fake-words-wayback-20220527001547.json',
    'current-2026-12': 'fake-words-current.json',
}


def load(fn):
    d = json.load(open(os.path.join(DATA, fn)))
    d = d.get('data', d) if isinstance(d, dict) else d
    return [x['word'] if isinstance(x, dict) else x for x in d]


def segmentations(s, index, limit=50):
    """All ways to write s as a concatenation of list entries (fewest pieces first)."""
    out = []

    def rec(i, acc):
        if len(out) >= limit:
            return
        if i == len(s):
            out.append(list(acc))
            return
        for j in range(len(s), i, -1):
            if s[i:j] in index:
                acc.append(s[i:j])
                rec(j, acc)
                acc.pop()
    rec(0, [])
    out.sort(key=len)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    lists = {k: load(v) for k, v in LISTS.items()}
    tokens = ' '.join(IMAGE_LINES).split()
    report = {'tokens': tokens, 'typed': TYPED, 'lists': {}}
    lines = []
    for name, words in lists.items():
        idx = {w.upper(): i for i, w in enumerate(words)}
        lines.append(f'== {name}: {len(words)} entries')
        res = []
        for t in tokens:
            if t in idx:
                res.append({'token': t, 'exact': True, 'index': idx[t], 'pieces': [t]})
                lines.append(f'  {t:24s} exact entry #{idx[t]}')
            else:
                segs = segmentations(t, idx)
                best = segs[0] if segs else None
                res.append({'token': t, 'exact': False, 'segmentations': segs,
                            'pieces': best,
                            'piece_index': [idx[p] for p in best] if best else None})
                lines.append(f'  {t:24s} not an entry; segmentations into entries: '
                             + ('; '.join('+'.join(s) for s in segs) if segs else 'none'))
        # the one typed difference
        lines.append(f'  typed MOHANNELED in list: {"MOHANNELED" in idx}')
        report['lists'][name] = res
        lines.append('')
    open(os.path.join(OUT, 'matches.txt'), 'w').write('\n'.join(lines) + '\n')
    json.dump(report, open(os.path.join(OUT, 'matches.json'), 'w'), indent=1)
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
