# self-test of qrlib against segno-generated version-2 codes
import sys; sys.path.insert(0, sys.argv[1])
import numpy as np, segno, reedsolo
from qrlib import *
for text, ecl, mask in [('https://example.com/abc', 'M', 3), ('HELLO WORLD 123', 'H', 5), ('bit.ly/xyz', 'L', 0)]:
    q = segno.make_qr(text, version=2, error=ecl.lower(), mask=mask, boost_error=False)
    g = np.array([[int(b) for b in row] for row in q.matrix])
    known, val, f1, f2 = function_map(2)
    assert (g[known] == val[known]).all(), 'function pattern mismatch'
    b1 = int(''.join(str(g[r, c]) for r, c in f1), 2); b2 = int(''.join(str(g[r, c]) for r, c in f2), 2)
    e, m, d, _ = decode_format(b1)
    cws, pos = read_codewords(g, 2, m)
    tot, nec, nb = EC[2][e]
    rs = reedsolo.RSCodec(nec)
    dec = rs.decode(bytes(cws))[0]
    print(text, ecl, mask, '->', e, m, d, b1 == b2, len(pos), parse_data(dec, 2))
