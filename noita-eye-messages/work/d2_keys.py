"""Per-key spread of distance-2 repeats: fraction of keys giving <=5 d2 repeats
in 1036 letters (the eyes have 5) for the models that pass the other tests."""
import sys, random, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scorecard as S
out = {}
for name, fn in [('CTAK, first char = separate header', lambda m, r: S.m_ctak(m, r, True)),
                 ('Deck, common base + 5 swaps, header', lambda m, r: S.m_deck_base(m, r, 5, True)),
                 ('Deck, random shuffle per letter (S83)', lambda m, r: S.m_deck(m, r, 400)),
                 ('Move-to-front deck', S.m_mtf)]:
    rng = random.Random(7); vals = []
    for _ in range(300):
        mm = S.make_plaintexts(rng)
        cts = fn([p for p, _ in mm], rng)
        vals.append(sum(c[t] == c[t-2] for c in cts for t in range(2, len(c))))
    vals.sort()
    frac = sum(v <= 5 for v in vals) / len(vals)
    out[name] = dict(median=vals[len(vals)//2], p10=vals[30], frac_le5=frac)
    print('%-40s median %3d  10th pct %3d  P(d2<=5) %.3f' % (name, vals[len(vals)//2], vals[30], frac))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'd2_keys.json'), 'w'), indent=1)
