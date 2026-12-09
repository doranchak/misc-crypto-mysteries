"""Decode the PostSecret card as an RS-232 line trace (8 data bits, no parity, 1 stop bit).

Usage (from the report folder):  /opt/homebrew/bin/python3.11 work/decode.py

Card cell values: 1 = pen high, 0 = pen low (transcription.txt).
RS-232 line levels: a logical 1 (MARK, also the idle state) is the NEGATIVE voltage and a
logical 0 (SPACE) the POSITIVE voltage.  Drawn with positive voltage up, that gives:
idle low, start bit (SPACE) high, data 1 = low / 0 = high, stop bit (MARK) low; the UART sends
the least significant bit first.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
rows = [l.strip() for l in open(os.path.join(ROOT, 'transcription.txt'))
        if l.strip() and not l.startswith('#')]


def frames(row):
    """yield (start_cell, data_cells, stop_cell, cell_index) for the 5 frames in a row"""
    i = 3                                    # 3 idle cells
    for _ in range(5):
        yield row[i], row[i + 1:i + 9], row[i + 9], i
        i += 10
    assert set(row[i:]) == {'0'}, row       # trailing idle


def cells_to_byte(cells, unknown):
    bits = []
    for c in cells:                         # LSB first
        c = unknown if c == '?' else c
        bits.append(1 - int(c))             # high level = SPACE = logical 0
    return sum(b << k for k, b in enumerate(bits))


def decode(unknown):
    out, bad = [], []
    for r, row in enumerate(rows):
        assert len(row) == 56 and set(row[:3]) == {'0'}
        for s, d, p, i in frames(row):
            if s != '1' or p != '0':
                bad.append((r + 1, i))
            out.append(chr(cells_to_byte(d, unknown)))
    return ''.join(out), bad


if __name__ == '__main__':
    res = {}
    for u in '01':
        text, bad = decode(u)
        res[u] = text
        print(f'? = {u} ({"pen low" if u == "0" else "pen high"}): {text!r}   framing errors: {bad}')
    # frame table
    table = []
    for r, row in enumerate(rows):
        for k, (s, d, p, i) in enumerate(frames(row)):
            v0, v1 = cells_to_byte(d, '0'), cells_to_byte(d, '1')
            table.append({'row': r + 1, 'frame': k + 1, 'cells': d, 'lsb_first_bits': ''.join(
                '?' if c == '?' else str(1 - int(c)) for c in d),
                'byte': v0 if v0 == v1 else [v0, v1],
                'char': chr(v0) if v0 == v1 else [chr(v0), chr(v1)]})
    # alternative framings, for the record: other bit orders / polarities
    alts = {}
    for name, inv, rev in [('as specified (inverted, LSB first)', 1, 0), ('not inverted, LSB first', 0, 0),
                           ('inverted, MSB first', 1, 1), ('not inverted, MSB first', 0, 1)]:
        s = ''
        for row in rows:
            for _, d, _, _ in frames(row):
                d = d.replace('?', '1')
                bits = [int(c) ^ inv for c in d]
                if rev:
                    bits = bits[::-1]
                v = sum(b << k for k, b in enumerate(bits))
                s += chr(v) if 32 <= v < 127 else '·'
        alts[name] = s
        print(f'{name:38s} {s}')
    os.makedirs(os.path.join(ROOT, 'results'), exist_ok=True)
    json.dump({'plaintext_if_gap_high': res['1'], 'plaintext_if_gap_low': res['0'],
               'frames': table, 'alternative_readings': alts},
              open(os.path.join(ROOT, 'results', 'decode.json'), 'w'), indent=1, ensure_ascii=False)
