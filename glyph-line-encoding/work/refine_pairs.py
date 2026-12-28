"""Second stage of the image-only reader: escape the local minima of abs_reader.py.

Moves tried (each accepted only if the re-drawing matches the image better):
  * pair move: two consecutive glyphs of one colour, each cell drawn from its 10 best single values
  * type swap: exchange the line types of two colours inside one glyph
  * level swap: exchange the (mid, end) levels of two colours inside one glyph
Still no plaintext guess involved.
Usage: python3.11 -I refine_pairs.py <image> <abs_state.json> <out_state.json>
"""
import sys, json, itertools
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import abs_reader as A    # noqa: E402
import render as R        # noqa: E402


def get(st, c, g):
    return (st['mid'][c][g], st['end'][c][g], st['typ'][c][g])


def put(st, c, g, v):
    st['mid'][c][g], st['end'][c][g], st['typ'][c][g] = v


def local_cost(st, gs, ng):
    return sum(A.cost(st, g, ng) for g in sorted(set(gs)) if 0 <= g < ng)


def top_values(st, c, g, ng, k=10):
    cur = get(st, c, g)
    sc = []
    for v in itertools.product(range(4), range(4), range(4)):
        put(st, c, g, v)
        sc.append((A.cost(st, g, ng), v))
    put(st, c, g, cur)
    sc.sort()
    return [v for _, v in sc[:k]]


def main(img_path, in_path, out):
    A.init(img_path)
    st = json.load(open(in_path))['state']
    ng = len(st['mid'][0])
    log = []
    for it in range(3):
        improved = 0
        # within-glyph swaps
        for g in range(ng):
            for c1, c2 in itertools.combinations(range(4), 2):
                for kind in ('typ', 'lev'):
                    a, b = get(st, c1, g), get(st, c2, g)
                    if kind == 'typ':
                        na, nb = (a[0], a[1], b[2]), (b[0], b[1], a[2])
                    else:
                        na, nb = (b[0], b[1], a[2]), (a[0], a[1], b[2])
                    if na == a and nb == b:
                        continue
                    base = local_cost(st, [g - 1, g, g + 1], ng)
                    put(st, c1, g, na); put(st, c2, g, nb)
                    new = local_cost(st, [g - 1, g, g + 1], ng)
                    if new < base - 1:
                        improved += 1
                        log.append(('swap-' + kind, g, R.COLS[c1], R.COLS[c2], base - new))
                    else:
                        put(st, c1, g, a); put(st, c2, g, b)
        # pair moves
        for c in range(4):
            for g in range(ng - 1):
                a, b = get(st, c, g), get(st, c, g + 1)
                ta, tb = top_values(st, c, g, ng), top_values(st, c, g + 1, ng)
                if a not in ta:
                    ta.append(a)
                if b not in tb:
                    tb.append(b)
                gs = [g - 1, g, g + 1, g + 2]
                base = local_cost(st, gs, ng)
                best = (base, a, b)
                for va in ta:
                    for vb in tb:
                        put(st, c, g, va); put(st, c, g + 1, vb)
                        v = local_cost(st, gs, ng)
                        if v < best[0]:
                            best = (v, va, vb)
                put(st, c, g, best[1]); put(st, c, g + 1, best[2])
                if best[0] < base - 1 and (best[1], best[2]) != (a, b):
                    improved += 1
                    log.append(('pair', g, R.COLS[c], a, b, best[1], best[2], base - best[0]))
        print('iteration', it, 'improvements', improved, flush=True)
        if not improved:
            break
    json.dump({'state': st, 'log': log}, open(out, 'w'))
    txt = R.decode(st)
    open(out.replace('.json', '_text.txt'), 'w').write(txt)
    for l in log:
        print(l)
    print(txt)


if __name__ == '__main__':
    main(*sys.argv[1:4])
