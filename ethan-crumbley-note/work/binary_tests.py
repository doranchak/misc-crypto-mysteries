"""Try the standard readings of the 0/1 trail. Prints a compact table only."""
import json, string, sys

READINGS = {
    'mine (top->ear)': '00101011010000010',
    'Evernote 2021 clear part': '01010101101000001',
}
A = string.ascii_uppercase
BACON24 = 'ABCDEFGHIKLMNOPQRSTUWXYZ'   # I=J, U=V

def chunks(s, n, off):
    s = s[off:]
    return [s[i:i+n] for i in range(0, len(s) - n + 1, n)]

def show(v, n):
    if n >= 7:
        return ''.join(chr(int(c, 2)) if 32 <= int(c, 2) < 127 else '·' for c in v)
    if n == 5:
        return ''.join(A[int(c, 2) - 1] if 1 <= int(c, 2) <= 26 else '·' for c in v)
    return ' '.join(str(int(c, 2)) for c in v)

out = []
for name, bits in READINGS.items():
    variants = {'as read': bits, 'reversed': bits[::-1],
                'inverted': bits.translate(str.maketrans('01', '10')),
                'inv+rev': bits[::-1].translate(str.maketrans('01', '10'))}
    for vname, b in variants.items():
        row = {'reading': name, 'variant': vname, 'bits': b, 'int': int(b, 2)}
        for n in (8, 7, 5):
            row[f'{n}-bit'] = {off: show(chunks(b, n, off), n) for off in range(n)}
        row['bacon'] = {off: ''.join(BACON24[int(c, 2)] if int(c, 2) < 24 else '·'
                                     for c in chunks(b.translate(str.maketrans('01', '01')), 5, off))
                        for off in range(5)}
        row['4-bit'] = {off: show(chunks(b, 4, off), 4) for off in range(4)}
        out.append(row)

json.dump(out, open(sys.argv[1], 'w'), indent=1)
for r in out:
    print(f"{r['reading']:26s} {r['variant']:9s} {r['bits']}  int={r['int']}")
    for k in ('8-bit', '7-bit', '5-bit', 'bacon'):
        print(f"   {k:6s}", '  '.join(f'{o}:{v!r}' for o, v in r[k].items()))
