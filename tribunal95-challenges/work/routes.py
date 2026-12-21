from spiral import spiral_order
def routes(R, C):
    out = {}
    out['rows'] = [(r, c) for r in range(R) for c in range(C)]
    out['rows_rl'] = [(r, c) for r in range(R) for c in reversed(range(C))]
    out['cols'] = [(r, c) for c in range(C) for r in range(R)]
    out['cols_bu'] = [(r, c) for c in range(C) for r in reversed(range(R))]
    out['boustro_r'] = [(r, c if r % 2 == 0 else C-1-c) for r in range(R) for c in range(C)]
    out['boustro_c'] = [(r if c % 2 == 0 else R-1-r, c) for c in range(C) for r in range(R)]
    for st in ('tl', 'tr', 'br', 'bl'):
        for cw in (True, False):
            sp = spiral_order(R, C, st, cw)
            out[f'sp_{st}_{"cw" if cw else "ccw"}_in'] = sp
            out[f'sp_{st}_{"cw" if cw else "ccw"}_out'] = sp[::-1]
    base = list(out.items())
    for k, v in base:   # reversed versions of non-spiral routes
        if not k.startswith('sp_'): out[k + '_rev'] = v[::-1]
    return out
