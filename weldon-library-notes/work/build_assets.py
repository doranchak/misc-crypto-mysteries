#!/usr/bin/env python3
"""Build img/ (web photos, glyph sprite) and work/data.json for index.html.
Needs work/boxes.json (segment.py) and work/stats.json (analyze.py)."""
import json, os, re, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from analyze import NOTES, TEXT

LETTERS = [chr(i) for i in range(65, 91)] + [chr(i) for i in range(97, 123)]

# letter -> (my description, Pelling/Demwell 2014 name, doranchak 2014 name)
NAMES = {
    'A': ('circle with four dots', 'dotcircle', 'dotted circle'),
    'B': ('notched square', 'target', 'crosshairs'),
    'C': ('yin-yang', 'yinyang', 'yin yang'),
    'D': ('diamond outline', 'diamond', 'rhombus'),
    'E': ('hand', 'hand', 'hand'),
    'F': ('trefoil', 'trefoil', 'flower'),
    'G': ('crescent', 'pacman', 'pac man'),
    'H': ('UFO', 'threecircle', 'ufo'),
    'I': ('dotted square', 'dotsquare', 'dotted square'),
    'J': ('circle', 'circle', 'circle'),
    'K': ('triangle', 'triangle', 'triangle'),
    'L': ('tilted eye with dot', 'dotblob', 'golf green'),
    'M': ('three bars', 'three', '3 lines'),
    'N': ('square', 'square', 'square'),
    'O': ('hollow four-point star', 'bigstar', 'hollow star'),
    'P': ('circle with centre dot', 'bubble', 'olive'),
    'Q': ('double wave', 'waves', 'equals'),
    'R': ('disc with star cut-out', 'earth', 'earth'),
    'S': ('brush', 'brush', 'toothbrush'),
    'T': ('clover', 'clover', 'clover'),
    'U': ('Eye of Horus', 'ra', 'eye'),
    'V': ('banknote', 'remote', 'tag'),
    'W': ('radiation sign', 'atomic', 'radioactive'),
    'X': ('triangle with rays', 'flux', 'dashed triangle'),
    'Y': ('solid four-point star', 'star', 'filled star'),
    'Z': ('slashed circle', 'phi', 'slashed circle'),
    'a': ('thermometer', 'key', 'key'),
    'b': ('striped triangle', 'floyd', 'addidas'),
    'c': ('pushpin', 'tack', 'lamp'),
    'd': ('bird', 'bird', 'bird'),
    'e': ('fish head', 'sunfish', 'fish left'),
    'f': ('dog / fish tail', 'dog', 'fish right'),
    'g': ('apple', 'apple', 'apple'),
    'h': ('arrow', 'arrow', 'arrow'),
    'i': ('gem', 'gem', 'diamond'),
    'j': ('sun', 'sun', 'sun'),
    'k': ('grass', 'grass', 'grass'),
    'l': ('leaf', 'leaf', 'leaf'),
    'm': ('feather', 'feather', 'feather'),
    'n': ('tree', 'tree', 'broccoli'),
    'o': ('framed diagonal', 'frame', 'superman'),
    'p': ('jigsaw piece', 'puzzlepiece', 'puzzle'),
    'q': ('cube', 'cube', 'box'),
    'r': ('crossed arrows', 'bidirection', 'arrows diag'),
    's': ('square with diamond', 'desktop', 'triangled square'),
    't': ('overlapping squares', 'hatch', 'dee'),
    'u': ('hook', 'hook', 'hook'),
    'v': ('dagger', 'dagger', 'knife'),
    'w': ('campfire', 'fire', 'fire'),
    'x': ('wind swirl', 'foam', 'wind'),
    'y': ('barred circle', 'splitcircle', 'prohibited'),
    'z': ('Celtic knot', 'knot', 'links'),
}
PELLING_TYPOS = {'atomix': 'atomic', 'game': 'gem'}
COLOURED = {'note1': 'l', 'note2': 'i', 'note3': 'm'}
OBJECT = {'note1': 'leaf', 'note2': 'gem', 'note3': 'feather'}

WEB = {'note1': 720, 'note2': 1200, 'note3': 1200}
CELL_W, CELL_H, EM = 80, 64, 46

def load_names(path, sep):
    notes, cur = {}, None
    for ln in open(path):
        ln = ln.strip()
        if not ln or ln.startswith('#'):
            continue
        m = re.match(r'\[(note\d)\]', ln)
        if m:
            cur = m.group(1); notes[cur] = []; continue
        notes[cur].append([w.strip() for w in ln.split(sep) if w.strip()])
    return notes

def to_letters(lines, col):
    rev = {v[col]: k for k, v in NAMES.items()}
    out = []
    for ln in lines:
        out.append(''.join(rev.get(PELLING_TYPOS.get(w, w), '?') for w in ln))
    return out

def align(a, b):
    """Edit script turning reference a into b: list of ('=',x)|('-',x)|('+',y)|('~',x,y)."""
    n, m = len(a), len(b)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1): D[i][0] = i
    for j in range(m + 1): D[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i-1][j] + 1, D[i][j-1] + 1, D[i-1][j-1] + (a[i-1] != b[j-1]))
    i, j, ops = n, m, []
    while i or j:
        if i and j and D[i][j] == D[i-1][j-1] + (a[i-1] != b[j-1]):
            ops.append(('=', a[i-1]) if a[i-1] == b[j-1] else ('~', a[i-1], b[j-1])); i -= 1; j -= 1
        elif i and D[i][j] == D[i-1][j] + 1:
            ops.append(('-', a[i-1])); i -= 1
        else:
            ops.append(('+', b[j-1])); j -= 1
    return ops[::-1]

def glyph_alpha(img, box, coloured):
    x, y, w, h = box
    pad = 3
    crop = img[max(0, y-pad):y+h+pad, max(0, x-pad):x+w+pad].astype(np.float32)
    g = cv2.cvtColor(crop.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    bgv = np.percentile(g, 92)
    a = np.clip((bgv - g - 18) / 70.0, 0, 1)
    if coloured:
        hsv = cv2.cvtColor(crop.astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
        a = np.maximum(a, np.clip((hsv[..., 1] - 60) / 80.0, 0, 1))
    return a

def main():
    boxes = json.load(open(os.path.join(HERE, 'boxes.json')))
    os.makedirs(os.path.join(ROOT, 'img'), exist_ok=True)
    data = {'notes': {}, 'names': {k: list(v) for k, v in NAMES.items()}}
    imgs = {}
    for note, info in boxes.items():
        img = cv2.imread(os.path.join(ROOT, info['image']))
        imgs[note] = img
        H, W = img.shape[:2]
        f = WEB[note] / W
        web = cv2.resize(img, (WEB[note], round(H * f)), interpolation=cv2.INTER_AREA)
        cv2.imwrite(os.path.join(ROOT, 'img', f'{note}.jpg'), web, [cv2.IMWRITE_JPEG_QUALITY, 82])
        data['notes'][note] = {
            'img': f'img/{note}.jpg', 'size': [web.shape[1], web.shape[0]],
            'object': OBJECT[note], 'coloured': COLOURED[note],
            'lines': NOTES[note],
            'glyphs': [{'line': g['line'], 'ch': g['ch'], 'box': [round(v * f, 1) for v in g['box']]}
                       for g in info['glyphs']],
        }
    # --- glyph sprite: best (largest, black) instance of each letter, prefer notes 2/3
    pick = {}
    for note in ('note2', 'note3', 'note1'):
        img = imgs[note]
        hts = sorted(g['box'][3] for g in boxes[note]['glyphs'])
        em = hts[len(hts) // 2]
        for g in boxes[note]['glyphs']:
            ch = g['ch']
            if ch == COLOURED[note]:
                continue
            if ch in pick and note == 'note1':
                continue
            if ch not in pick or (note == pick[ch][0] and g['box'][3] > pick[ch][1]['box'][3]):
                pick[ch] = (note, g, em)
    coloured_pick = {}
    for note, ch in COLOURED.items():
        cands = [g for g in boxes[note]['glyphs'] if g['ch'] == ch]
        hts = sorted(g['box'][3] for g in boxes[note]['glyphs'])
        coloured_pick[ch] = (note, max(cands, key=lambda g: g['box'][2] * g['box'][3]), hts[len(hts) // 2])
    cells = LETTERS + ['l*', 'i*', 'm*']
    sprite = np.zeros((CELL_H, CELL_W * len(cells), 4), np.uint8)
    for k, key in enumerate(cells):
        col = key.endswith('*')
        ch = key[0]
        note, g, em = coloured_pick[ch] if col else pick[ch]
        img = imgs[note]
        a = glyph_alpha(img, g['box'], col)
        s = EM / em
        h, w = a.shape
        nh, nw = max(1, round(h * s)), max(1, round(w * s))
        if nw > CELL_W - 4 or nh > CELL_H - 4:
            t = min((CELL_W - 4) / nw, (CELL_H - 4) / nh); nh, nw = max(1, round(nh * t)), max(1, round(nw * t))
        a = cv2.resize(a, (nw, nh), interpolation=cv2.INTER_AREA)
        x0 = k * CELL_W + (CELL_W - nw) // 2; y0 = (CELL_H - nh) // 2
        rgb = (0x2f, 0x9e, 0x44) if ch in 'li' and col else ((0xf0, 0x80, 0x30) if col else (0x14, 0x14, 0x14))
        for c in range(3):
            sprite[y0:y0+nh, x0:x0+nw, c] = rgb[2 - c]
        sprite[y0:y0+nh, x0:x0+nw, 3] = (a * 255).astype(np.uint8)
    cv2.imwrite(os.path.join(ROOT, 'img', 'glyphs.png'), sprite)
    data['sprite'] = {'cells': cells, 'w': CELL_W, 'h': CELL_H}
    # --- three-way transcription comparison
    pel = to_letters_all(load_names(os.path.join(ROOT, 'source', 'pelling_2014_transcription.txt'), ' '), 1)
    dor = to_letters_all(load_names(os.path.join(ROOT, 'source', 'doranchak_2014_transcription.txt'), '|'), 2)
    comp = {}
    for note in NOTES:
        rows = []
        for li, mine in enumerate(NOTES[note]):
            rows.append({'line': li + 1, 'mine': mine,
                         'pelling': pel[note][li], 'doranchak2014': dor[note][li],
                         'pelling_ops': [o for o in align(mine, pel[note][li]) if o[0] != '='],
                         'doranchak_ops': [o for o in align(mine, dor[note][li]) if o[0] != '=']})
        comp[note] = rows
    data['comparison'] = comp
    data['stats'] = json.load(open(os.path.join(HERE, 'stats.json')))
    json.dump(data, open(os.path.join(HERE, 'data.json'), 'w'), separators=(',', ':'))
    for note in comp:
        for r in comp[note]:
            if r['pelling_ops'] or r['doranchak_ops']:
                print(note, r['line'], 'Pelling', r['pelling_ops'], '2014', r['doranchak_ops'])
    print('sprite', sprite.shape, 'data.json written')

def to_letters_all(d, col):
    return {k: to_letters(v, col) for k, v in d.items()}

if __name__ == '__main__':
    main()
