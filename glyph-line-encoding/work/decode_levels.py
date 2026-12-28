"""Turn node levels (and optionally line types) into the character stream.

Encoding (from the generator): char code c = constrain(ord(upper(ch)), 32, 96) - 32 = 16*t + 4*a + b
  mid level  = (prev_mid  + a + 1) % 4
  end level  = (prev_end  + b + 1) % 4
  line type  = (prev_type + t + 1) % 4         (0 solid, 1 double, 2 dashed, 3 dotted)
  start values for colour i are (i, i, i).  Character n is drawn by colour n % 4 in glyph n // 4.
Usage: python3.11 -I decode_levels.py paths.json [types.json]
"""
import sys, json
from collections import Counter

COLS = ['R', 'B', 'Y', 'G']


def glyph_levels(d):
    rows = d['rows']
    out = {c: [] for c in COLS}
    for c in COLS:
        lv = d['paths'][c]['levels']
        i = 0
        for r, (y0, nmax) in enumerate(rows):
            row = lv[i:i + nmax + 1]
            i += nmax + 1
            for g in range(nmax // 2):
                out[c].append((row[2 * g + 1], row[2 * g + 2]))
    return out


def deltas(gl, types=None):
    """return list of (a, b, t or None) per character in text order"""
    ng = len(gl['R'])
    chars = []
    prev = {c: [i, i, i] for i, c in enumerate(COLS)}
    for g in range(ng):
        for i, c in enumerate(COLS):
            m, e = gl[c][g]
            a = (m - prev[c][0] - 1) % 4
            b = (e - prev[c][1] - 1) % 4
            t = None
            if types is not None:
                ty = types[c][g]
                t = (ty - prev[c][2] - 1) % 4
                prev[c][2] = ty
            prev[c][0], prev[c][1] = m, e
            chars.append((a, b, t))
    return chars


def to_text(chars):
    s = []
    for a, b, t in chars:
        v = 4 * a + b
        if t is None:
            s.append(' ' if v == 0 else chr(64 + v))   # assume A..O / space (t=2 or 0)
        else:
            s.append(chr(32 + 16 * t + v))
    return ''.join(s)


if __name__ == '__main__':
    d = json.load(open(sys.argv[1]))
    gl = glyph_levels(d)
    types = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else None
    ch = deltas(gl, types)
    txt = to_text(ch)
    cnt = Counter(4 * a + b for a, b, t in ch)
    print('n chars', len(ch))
    print('mod-16 value counts', sorted(cnt.items(), key=lambda x: -x[1]))
    print(txt[:200])
