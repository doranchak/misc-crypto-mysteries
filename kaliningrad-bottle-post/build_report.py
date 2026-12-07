"""Build index.html from template.html + the JSON results in work/.

Run the analysis scripts in work/ first (see the Files section of the report), then:
    python3 build_report.py
No lyrics are read or written here: the song-dependent results are counts and agree/disagree flags.
"""
import json, os, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, 'work')
sys.path.insert(0, W)
import ct, key13  # noqa: E402


def load(name):
    return json.load(open(os.path.join(W, name), encoding='utf-8'))


def pass_grid(slip):
    empty = key13.snake()
    grid = [[0] * 13 for _ in range(13)]
    adv = [[0] * 13 for _ in range(13)]
    p = 0
    seq = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 1]
    while empty:
        p += 1
        idx, k, visit = 0, 0, []
        while idx < len(empty):
            a = seq[k % 12] + (1 if (slip and p == 11 and k == 2) else 0)
            visit.append((empty[idx], a))
            idx += a
            k += 1
        for (r, c), a in visit:
            grid[r][c] = p
            adv[r][c] = a
        vs = set(x for x, _ in visit)
        empty = [x for x in empty if x not in vs]
    return grid, adv


def colossus_table():
    R = load('colossus_results.json')
    tab = collections.defaultdict(dict)
    for r in R:
        base = r['tag'].split('_')[0]
        kind = 'real' if '_' not in r['tag'] else 'null'
        tab[r['type']].setdefault(base, {}).setdefault(kind, []).append(r['score'])
    out = []
    for typ, d in sorted(tab.items()):
        row = {'type': typ, 'cells': {}}
        for b, v in d.items():
            row['cells'][b] = [v['real'][0], max(v['null'])]
        out.append(row)
    return out


def main():
    passes, adv = pass_grid(True)
    data = {
        'transcription': [[l, t] for l, t in ct.lines()],
        'keySlip': key13.key(True),
        'keyRegular': key13.key(False),
        'pass': passes,
        'advance': adv,
        'stats': load('stats.json'),
        'partition': load('verify_song.json'),
        'recon': {k.replace('|True', '|true').replace('|False', '|false'): v for k, v in load('reconstruct_check.json').items()},
        'lcs': load('lcs_check.json'),
        'marks': load('marks_key_check.json'),
        'colossus': colossus_table(),
        'cells': load('cells.json'),
    }
    tpl = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
    js = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    html = tpl.replace('/*DATA*/null', js)
    open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8').write(html)
    print('wrote index.html', len(html), 'bytes')


if __name__ == '__main__':
    main()
