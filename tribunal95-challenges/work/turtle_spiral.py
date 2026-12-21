"""Spiral ("turtle") walk over an arbitrary set of grid cells: go straight while the next
cell is in the shape and unvisited, otherwise turn (cw or ccw)."""
def turtle(shape, start, d0, cw=True):
    dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)]          # E S W N (clockwise order)
    seen = {start}; out = [start]; r, c = start; d = d0
    while len(out) < len(shape):
        for t in range(4):
            dd = (d + (t if cw else -t)) % 4
            nr, nc = r + dirs[dd][0], c + dirs[dd][1]
            if (nr, nc) in shape and (nr, nc) not in seen:
                d = dd; r, c = nr, nc; seen.add((r, c)); out.append((r, c)); break
        else:
            return out          # stuck
    return out
