"""Generate route-transposition orders for an R x C grid. Each route = list of grid indices (row-major) in visiting order."""
def rows(R, C): return [r * C + c for r in range(R) for c in range(C)]
def cols(R, C): return [r * C + c for c in range(C) for r in range(R)]
def snake_rows(R, C): return [r * C + (c if r % 2 == 0 else C - 1 - c) for r in range(R) for c in range(C)]
def snake_cols(R, C): return [(r if c % 2 == 0 else R - 1 - r) * C + c for c in range(C) for r in range(R)]
def spiral(R, C, cw=True):
    out = []; top, bot, left, right = 0, R - 1, 0, C - 1
    while top <= bot and left <= right:
        if cw:
            for c in range(left, right + 1): out.append(top * C + c)
            for r in range(top + 1, bot + 1): out.append(r * C + right)
            if top < bot:
                for c in range(right - 1, left - 1, -1): out.append(bot * C + c)
            if left < right:
                for r in range(bot - 1, top, -1): out.append(r * C + left)
        else:
            for r in range(top, bot + 1): out.append(r * C + left)
            for c in range(left + 1, right + 1): out.append(bot * C + c)
            if left < right:
                for r in range(bot - 1, top - 1, -1): out.append(r * C + right)
            if top < bot:
                for c in range(right - 1, left, -1): out.append(top * C + c)
        top += 1; bot -= 1; left += 1; right -= 1
    return out
def diagonals(R, C, anti=False, snake=False):
    out = []
    for d in range(R + C - 1):
        cells = [(r, d - r) for r in range(R) if 0 <= d - r < C]
        if anti: cells = cells[::-1]
        if snake and d % 2: cells = cells[::-1]
        out += [r * C + c for r, c in cells]
    return out
def transforms(order, R, C):
    """apply the 8 grid symmetries (when shape allows) to a route"""
    res = {}
    def mapf(f):
        return [f(i // C, i % C) for i in order]
    res['id'] = order
    res['fliph'] = mapf(lambda r, c: r * C + (C - 1 - c))
    res['flipv'] = mapf(lambda r, c: (R - 1 - r) * C + c)
    res['rot180'] = mapf(lambda r, c: (R - 1 - r) * C + (C - 1 - c))
    return res
def all_routes(R, C):
    base = {'rows': rows(R, C), 'cols': cols(R, C), 'snake_rows': snake_rows(R, C), 'snake_cols': snake_cols(R, C),
            'spiral_cw': spiral(R, C, True), 'spiral_ccw': spiral(R, C, False),
            'diag': diagonals(R, C), 'diag_anti': diagonals(R, C, True), 'diag_snake': diagonals(R, C, False, True)}
    out = {}
    for name, o in base.items():
        for tn, t in transforms(o, R, C).items():
            out[f'{name}/{tn}'] = t
            out[f'{name}/{tn}/rev'] = t[::-1]
    return out
